"""Correctifs de robustesse : listes sans photos, cadeaux, suppression de compte, quêtes, extraction."""
import threading
import time

import pytest
from sqlalchemy import event


def credit(app, email, amount):
    app.x("UPDATE users SET credits=:c WHERE email=:e", c=amount, e=email)


def credits(app, email):
    return int(app.q1("SELECT credits FROM users WHERE email=:e", e=email).credits or 0)


@pytest.fixture
def two(app, make_client, signup):
    a, b = make_client(), make_client()
    signup(a, "a@example.com", "alice"); signup(b, "b@example.com", "bob")
    return a, b


def capture(app):
    sqls = []
    event.listen(app.engine, "before_cursor_execute", lambda c, cur, st, *a: sqls.append(st))
    return sqls


# ── 1 + 2 : les listes ne chargent jamais les photos, pas de requête par cadeau ──
def test_lists_never_load_pictures_but_keep_pic_flag(app, two):
    a, b = two
    app.x("UPDATE users SET avatar_img='data:image/png;base64,AAAA', imgv='7' WHERE username='bob'")
    a.post("/api/social/follow/bob")
    credit(app, "a@example.com", 500)
    assert a.post("/api/gifts/send", json={"to": "bob", "kind": "credits", "amount": 50}).status_code == 200
    sqls = capture(app)
    f = a.get("/api/social/alice/following").get_json()
    assert f["users"][0]["pic"] == "7"
    assert a.get("/api/social/friends").status_code == 200
    assert b.get("/api/notifications").status_code == 200
    g = a.get("/api/gifts").get_json()
    assert g["sent"][0]["user"]["pic"] == "7"
    assert not [s for s in sqls if "u.*" in s]
    assert not any("avatar_img," in s and "CASE" not in s for s in sqls)


def test_gift_list_loads_other_users_in_one_query(app, two):
    a, b = two
    credit(app, "a@example.com", 2000)
    for _ in range(4):
        assert a.post("/api/gifts/send", json={"to": "bob", "kind": "credits", "amount": 50}).status_code == 200
    sqls = capture(app)
    assert len(a.get("/api/gifts").get_json()["sent"]) == 4
    assert len([s for s in sqls if "FROM users" in s and "IN (" in s]) == 1
    assert len([s for s in sqls if "FROM users" in s]) <= 3          # me() + wave_tick + un seul lot


# ── 6 : supprimer son compte rembourse les cadeaux en attente et nettoie le social ──
def test_delete_account_refunds_pending_gifts_and_cleans_social(app, two):
    a, b = two
    credit(app, "a@example.com", 500)
    assert a.post("/api/gifts/send", json={"to": "bob", "kind": "credits", "amount": 300}).status_code == 200
    assert credits(app, "a@example.com") == 200
    a.post("/api/social/follow/bob"); b.post("/api/social/follow/alice")
    b.post("/api/social/friends/alice")
    uid = app.q1("SELECT id FROM users WHERE username='bob'").id
    assert b.delete("/api/auth/me", json={"password": "motdepasse1"}).status_code == 200
    assert credits(app, "a@example.com") == 500
    assert app.q1("SELECT status FROM gifts").status == "refused"
    for sql in ("SELECT 1 FROM follows WHERE follower=:u OR followee=:u",
                "SELECT 1 FROM friendships WHERE requester=:u OR addressee=:u",
                "SELECT 1 FROM blocks WHERE blocker=:u OR blocked=:u",
                "SELECT 1 FROM notifications WHERE user_id=:u OR actor=:u"):
        assert app.q1(sql, u=uid) is None, sql


# ── 3 : la publication ne attend pas les notifications des abonnés ──
def test_post_returns_before_followers_are_notified(app, two):
    a, b = two
    a.post("/api/social/follow/bob")
    gate = threading.Event()
    import social
    orig_q = social.threading.Thread

    class Slow(orig_q):
        def run(self):
            gate.wait(5)
            super().run()
    social.threading.Thread = Slow
    try:
        t0 = time.time()
        r = b.post("/api/posts", json={"url": "https://www.tiktok.com/@b/video/1", "title": "Son de Bob"})
        assert r.status_code == 200 and time.time() - t0 < 2
        assert not a.get("/api/notifications").get_json()["items"]      # pas encore
        gate.set()
        app.SOCIAL["notify_post"].thread.join(5)
    finally:
        social.threading.Thread = orig_q
    assert "post" in [i["kind"] for i in a.get("/api/notifications").get_json()["items"]]


# ── 4 : battement d'écoute atomique ──
def test_beat_first_insert_race_does_not_crash_and_counts_once(app, two):
    import quests
    uid = app.q1("SELECT id FROM users WHERE username='alice'").id
    t0 = time.time()
    out, errs = [], []

    def go():
        try:
            out.append(quests.beat(app.engine, uid, "", False, now=t0))
        except Exception as ex:           # un 500 sur doublon
            errs.append(ex)
    ts = [threading.Thread(target=go) for _ in range(6)]
    [t.start() for t in ts]; [t.join() for t in ts]
    assert not errs and out.count(True) == 1
    assert quests.beat(app.engine, uid, "", False, now=t0 + 10) is False
    assert quests.beat(app.engine, uid, "", False, now=t0 + 60) is True


# ── 5 : plafond du jour des cadeaux de crédits : les cadeaux annulés ne comptent pas ──
def test_daily_credit_cap_ignores_void_and_refused(app, two):
    a, b = two
    credit(app, "a@example.com", 10000)
    assert a.post("/api/gifts/send", json={"to": "bob", "kind": "credits", "amount": 2000}).status_code == 200
    app.x("UPDATE gifts SET status='void'")
    assert a.post("/api/gifts/send", json={"to": "bob", "kind": "credits", "amount": 2000}).status_code == 200
    assert a.post("/api/gifts/send", json={"to": "bob", "kind": "credits", "amount": 2000}).status_code == 429


# ── 7 : un achat qui échoue pour une autre raison n'est pas déguisé en « déjà possédé » ──
def test_buy_unexpected_failure_is_500_not_owned(app, two, monkeypatch):
    import christmas_shop
    a, _ = two
    def boom(*x):
        raise RuntimeError("base en panne")
    monkeypatch.setattr(christmas_shop, "buy", boom)
    item = next(iter(christmas_shop.ITEMS))
    r = a.post("/api/shop/christmas/buy", json={"item": item})
    assert r.status_code == 500


# ── 8 : /api/extract refuse tout de suite quand trop de demandes attendent leur tour ──
def test_extract_answers_503_at_once_when_queue_is_full(app, make_client, monkeypatch):
    from test_extract_enforcement import FakeS3, FakeYDL, URL
    monkeypatch.setenv("R2_BUCKET", "bucket"); monkeypatch.setenv("R2_PUBLIC_URL", "https://cdn.example")
    app.R2_OK = True
    monkeypatch.setattr(app, "s3", lambda: FakeS3())
    monkeypatch.setattr(app.yt_dlp, "YoutubeDL", FakeYDL)
    c = make_client()
    assert app._CONVERSIONS.acquire(blocking=False)
    app._WAITING[0] = app.WAITING_MAX
    try:
        t0 = time.time()
        r = c.post("/api/extract", json={"url": URL, "store": True})
        assert r.status_code == 503 and time.time() - t0 < 2
        assert "occupé" in r.get_json()["error"] and app._WAITING[0] == app.WAITING_MAX
    finally:
        app._WAITING[0] = 0
        app._CONVERSIONS.release()
