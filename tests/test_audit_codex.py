"""Corrections de l'audit Codex (déc. 2026) : synchro, Stripe, cadeaux Wave, clés, partenariat, sessions."""
import re
import threading
import time
from types import SimpleNamespace

import pytest

import gifts
from test_gifts import S, credits, two  # noqa: F401  (fixtures)
from test_stripe import event, post_event, set_user, subscription

SONG = "https://soundcloud.com/artist/song"


def uid(app, email):
    return app.q1("SELECT id FROM users WHERE email=:e", e=email).id


def row(app, email):
    return app.q1("SELECT * FROM users WHERE email=:e", e=email)


# ── #9 synchro : data null / mal formée ne vide jamais la bibliothèque ──────
def test_sync_with_missing_or_malformed_data_never_wipes_the_library(app, two):
    a, _ = two
    r = a.put("/api/me/library", json={"data": {"tracks": [{"url": SONG}], "pls": []}, "base": None})
    ver = r.get_json()["updated"]
    for bad in (None, "x", [], {"pls": []}, {"tracks": None}, {"tracks": [], "pls": "x"}):
        assert a.put("/api/me/library", json={"data": bad, "base": ver}).status_code == 400, bad
    assert a.put("/api/me/library", json={"base": ver}).status_code == 400
    assert len(a.get("/api/me/library").get_json()["data"]["tracks"]) == 1
    assert a.put("/api/me/library", json={"data": {"tracks": [], "pls": []}, "base": ver}).status_code == 200   # vider exprès


# ── #2 suppression du compte sans Stripe joignable ──────────────────────────
def test_delete_account_refused_while_subscription_may_live_and_stripe_is_off(app, two):
    a, _ = two
    set_user(app, "a@example.com", stripe_sub_id="sub_1", plan_status="active")
    app.STRIPE_KEY = ""
    r = a.delete("/api/auth/me", json={"password": "motdepasse1"})
    assert r.status_code == 503 and row(app, "a@example.com") is not None


# ── #3 pas de paiement sans secret de webhook ───────────────────────────────
def test_checkout_and_wave_gift_refused_without_webhook_secret(app, S, two, monkeypatch):
    a, _ = two
    monkeypatch.setattr(app, "stripe_create_customer", lambda *x: "cus_new")
    monkeypatch.setattr(app, "stripe_create_checkout", lambda *x: "cs_secret")
    monkeypatch.setattr(app, "stripe_create_wave_checkout", lambda *x: "cs_secret")
    app.STRIPE_WH = ""
    assert a.post("/api/stripe/checkout").status_code == 503
    assert a.post("/api/gifts/wave", json={"to": "bob", "months": 1}).status_code == 503


# ── #4 paiement différé d'un cadeau Wave ────────────────────────────────────
def test_delayed_wave_gift_payment_creates_the_gift_once_when_money_clears(app, S, two, make_client):
    _, b = two
    sess = {"id": "cs_late", "mode": "payment", "payment_status": "unpaid",
            "metadata": {"kind": "wave_gift", "sender": uid(app, "a@example.com"),
                         "recipient": uid(app, "b@example.com"), "months": "1"}}
    post_event(make_client(), event("evt_c", "checkout.session.completed", sess))
    assert b.get("/api/gifts").get_json()["received"] == []
    paid = dict(sess, payment_status="paid")
    assert post_event(make_client(), event("evt_a", "checkout.session.async_payment_succeeded", paid)).status_code == 200
    post_event(make_client(), event("evt_a2", "checkout.session.async_payment_succeeded", paid))
    assert len(b.get("/api/gifts").get_json()["received"]) == 1


# ── #6 deux cadeaux Wave ouverts en même temps : aucune période perdue ──────
def test_wave_extension_starts_from_the_stored_expiry_not_a_stale_read(app, two):
    t0 = int(time.time())
    set_user(app, "b@example.com", gift_until=t0 + 30 * 86400, wave_anchor=t0)
    stale = SimpleNamespace(id=uid(app, "b@example.com"), gift_until=0, wave_anchor=0)   # lu avant l'autre ouverture
    with app.engine.begin() as c:
        gifts.add_wave_months(c, stale, 1, now=t0)
    r = row(app, "b@example.com")
    assert r.gift_until == t0 + 60 * 86400 and r.wave_anchor == t0


# ── #12 facture ponctuelle : pas de crédits Wave ────────────────────────────
def test_one_off_invoice_gives_no_wave_credits(app, S, two, make_client):
    set_user(app, "a@example.com", stripe_customer_id="cus_1", stripe_sub_id="sub_1")
    post_event(make_client(), event("evt_1", "invoice.paid", {"id": "in_x", "customer": "cus_1", "amount_paid": 500,
                                                              "billing_reason": "manual"}))
    post_event(make_client(), event("evt_2", "invoice.paid", {"id": "in_y", "customer": "cus_1", "subscription": "sub_1",
                                                              "amount_paid": 500, "billing_reason": "manual"}))
    assert credits(app, "a@example.com") == 0
    post_event(make_client(), event("evt_3", "invoice.paid", {"id": "in_z", "customer": "cus_1", "subscription": "sub_1",
                                                              "amount_paid": 299, "billing_reason": "subscription_cycle"}))
    assert credits(app, "a@example.com") == 1000


# ── #13 #14 #15 crédits des mois offerts ────────────────────────────────────
def test_expired_three_month_gift_still_pays_months_two_and_three(app, two):
    t0 = int(time.time())
    set_user(app, "a@example.com", gift_until=t0 + 90 * 86400, wave_anchor=t0)
    app.GIFTS["wave_tick"](row(app, "a@example.com"), t0)
    assert credits(app, "a@example.com") == 1000
    app.GIFTS["wave_tick"](row(app, "a@example.com"), t0 + 120 * 86400)
    assert credits(app, "a@example.com") == 3000


def test_gift_end_is_not_the_start_of_another_month(app, two):
    t0 = int(time.time())
    set_user(app, "a@example.com", gift_until=t0 + 30 * 86400, wave_anchor=t0,
             plan_status="canceled", premium_until=t0 + 30 * 86400)                 # encore Wave grâce à la marge Stripe
    app.GIFTS["wave_tick"](row(app, "a@example.com"), t0)
    app.GIFTS["wave_tick"](row(app, "a@example.com"), t0 + 30 * 86400)
    assert credits(app, "a@example.com") == 1000


def test_failed_credit_write_does_not_leave_the_month_marked_as_paid(app, two, monkeypatch):
    t0 = int(time.time())
    set_user(app, "a@example.com", gift_until=t0 + 30 * 86400, wave_anchor=t0)
    real = gifts.shop.grant

    def boom(*a, **k):
        raise RuntimeError("base indisponible")
    monkeypatch.setattr(gifts.shop, "grant", boom)
    with pytest.raises(RuntimeError):
        app.GIFTS["wave_tick"](row(app, "a@example.com"), t0)
    monkeypatch.setattr(gifts.shop, "grant", real)
    app.GIFTS["wave_tick"](row(app, "a@example.com"), t0)
    assert credits(app, "a@example.com") == 1000


# ── #16 clé à plusieurs usages : deux appareils du même compte ──────────────
def test_same_account_redeeming_twice_consumes_one_use(app, two, monkeypatch):
    a, _ = two
    monkeypatch.setattr(app, "ADMIN_EMAILS", {"b@example.com"})
    key = two[1].post("/api/admin/keys", json={"uses": 5}).get_json()["key"]
    assert a.post("/api/premium/redeem", json={"key": key}).status_code == 200
    real_q1 = app.q1

    def stale_q1(sql, **p):                              # l'autre appareil a lu le compte avant le premier échange
        r = real_q1(sql, **p)
        if sql == "SELECT * FROM users WHERE id=:id" and r is not None:
            return SimpleNamespace(**{**r._asdict(), "gift_until": 0, "gift_key_id": ""})
        return r
    monkeypatch.setattr(app, "q1", stale_q1)
    a.post("/api/premium/redeem", json={"key": key})
    monkeypatch.setattr(app, "q1", real_q1)
    assert app.q1("SELECT uses FROM access_keys").uses == 1


# ── #17 code partenaire promis quand le stock est vide ──────────────────────
def test_partner_code_waits_for_new_stock(app, S, two, make_client, monkeypatch):
    a, b = two
    set_user(app, "b@example.com", stripe_customer_id="cus_1")
    inv = {"id": "in_1", "customer": "cus_1", "subscription": "sub_1", "amount_paid": 299,
           "billing_reason": "subscription_create"}
    post_event(make_client(), event("evt_1", "invoice.paid", inv))
    assert b.get("/api/auth/me").get_json().get("partner_code") is None
    monkeypatch.setattr(app, "ADMIN_EMAILS", {"a@example.com"})
    made = a.post("/api/admin/partner", json={"count": 2}).get_json()
    got = b.get("/api/auth/me").get_json()["partner_code"]
    assert got in made["codes"] and made["free"] == 1 and made["given"] == 1
    a.post("/api/admin/partner", json={"count": 1})
    assert b.get("/api/auth/me").get_json()["partner_code"] == got                  # un seul code par compte


# ── #18 boîte de cadeaux : un ancien cadeau en attente reste visible ────────
def test_old_pending_gift_is_counted_and_listed(app, two):
    _, b = two
    sa, rb = uid(app, "a@example.com"), uid(app, "b@example.com")
    ins = ("INSERT INTO gifts (id,sender,recipient,kind,ref,amount,months,cost,message,status,thanked,created) "
           "VALUES (:i,:s,:r,'credits','',50,0,50,'',:st,0,:c)")
    app.x(ins, i="g_old", s=sa, r=rb, st="pending", c="2026-01-01 00:00:00")
    for n in range(60):
        app.x(ins, i=f"g_{n}", s=sa, r=rb, st="opened", c=f"2026-06-01 00:00:{n:02d}")
    inbox = b.get("/api/gifts").get_json()
    assert inbox["pending"] == 1 and "g_old" in [g["id"] for g in inbox["received"]]


# ── #10 nouveau mot de passe : les autres sessions sont fermées ─────────────
def test_password_reset_signs_out_other_devices_but_old_tokens_stay_valid(app, two, make_client):
    a, _ = two
    old = app.jwt_encode({"sub": uid(app, "a@example.com"), "usr": "alice", "exp": time.time() + 3600})   # jeton d'avant (sans version)
    legacy = make_client()
    legacy.set_cookie("tk_sess", old)
    assert legacy.get("/api/auth/me").status_code == 200
    other = make_client()
    other.post("/api/auth/login", json={"email": "a@example.com", "password": "motdepasse1"})
    assert other.get("/api/auth/me").status_code == 200
    fresh = make_client()
    fresh.post("/api/auth/forgot", json={"email": "a@example.com"})
    code = re.match(r"(\d{6})", app.OUTBOX[-1]["subject"]).group(1)
    assert fresh.post("/api/auth/reset", json={"email": "a@example.com", "code": code,
                                              "password": "nouveaumdp1"}).status_code == 200
    assert fresh.get("/api/auth/me").status_code == 200
    assert other.get("/api/auth/me").status_code == 401 and a.get("/api/auth/me").status_code == 401
    assert legacy.get("/api/auth/me").status_code == 401


# ── #1 deux premiers paiements lancés en même temps ─────────────────────────
def test_concurrent_first_checkouts_create_one_customer(app, S, two, make_client, monkeypatch):
    a, _ = two
    b2 = make_client()
    b2.post("/api/auth/login", json={"email": "a@example.com", "password": "motdepasse1"})
    made = []

    def slow_customer(email, user_id):
        made.append(user_id)
        time.sleep(0.3)
        return f"cus_{len(made)}"
    monkeypatch.setattr(app, "stripe_create_customer", slow_customer)
    monkeypatch.setattr(app, "stripe_create_checkout", lambda *x: "cs_secret")
    out = []
    ts = [threading.Thread(target=lambda c=c: out.append(c.post("/api/stripe/checkout").status_code)) for c in (a, b2)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    assert out == [200, 200] and len(made) == 1
