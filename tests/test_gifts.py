"""Wave : 1 000 crédits par mois payé ou offert ; cadeaux entre utilisateurs ; bandeaux remplacés par des cartes."""
import time

import pytest

import christmas_shop
from test_stripe import SECRET, event, post_event, subscription, set_user


def credit(app, email, amount):
    app.x("UPDATE users SET credits=:c WHERE email=:e", c=amount, e=email)


def credits(app, email):
    return int(app.q1("SELECT credits FROM users WHERE email=:e", e=email).credits or 0)


@pytest.fixture
def two(app, make_client, signup):
    a, b = make_client(), make_client()
    signup(a, "a@example.com", "alice"); signup(b, "b@example.com", "bob")
    return a, b


# ── Bandeaux retirés ────────────────────────────────────────────────────────
def test_banners_are_no_longer_sold_and_cards_replace_them(app, make_client, signup):
    c = make_client(); signup(c, "a@example.com", "alice")
    shop = c.get("/api/shop/christmas").get_json()
    assert not [i for i in shop["items"] if i.startswith("banner:")]
    assert "pcard:dj-montagnes" in shop["items"] and "pcard:dj-montagnes" in shop["packs"]["jade-dragon"]["items"]
    assert sum(len(p["items"]) for p in shop["packs"].values()) == sum(len(v) for k, v in christmas_shop.PACKS.items() if k not in (set(christmas_shop.RETIRED) | {p for p, d in christmas_shop.RELEASES.items() if christmas_shop.monday_ts(d) > christmas_shop.NOW()}))
    credit(app, "a@example.com", 1000)
    assert c.post("/api/shop/christmas/buy", json={"item": "banner:dj-montagnes"}).status_code == 404


def test_old_banner_owners_keep_the_card_and_banners_are_gone_everywhere(app, make_client, signup):
    c = make_client(); signup(c, "a@example.com", "alice")
    uid = app.q1("SELECT id FROM users WHERE email='a@example.com'").id
    app.x("INSERT INTO user_items (user_id,item,created) VALUES (:u,'banner:lu-ciel','x'),(:u,'jade-dragon','x')", u=uid)
    owned = set(c.get("/api/shop/christmas").get_json()["owned"])
    assert {"banner:lu-ciel", "pcard:lu-ciel", "banner:dj-montagnes", "pcard:dj-montagnes"} <= owned
    assert c.patch("/api/auth/me", json={"cos": {"banner": "dj-montagnes", "pcard": "lu-ciel"}}).status_code == 200
    assert c.get("/api/auth/me").get_json()["cos"] == {"pcard": "lu-ciel"}       # bandeaux retirés partout (3 déc. 2026)
    app.x("UPDATE users SET cosm=:c WHERE id=:u", c='{"banner": "lu-ciel"}', u=uid)  # bandeau déjà équipé avant : plus affiché
    assert "banner" not in c.get("/api/auth/me").get_json()["cos"]


def test_card_needs_to_be_owned(two):
    a, _ = two
    a.patch("/api/auth/me", json={"cos": {"pcard": "lu-ciel"}})
    assert "pcard" not in a.get("/api/auth/me").get_json()["cos"]


# ── Cadeaux d'objets et de crédits ──────────────────────────────────────────
def test_item_gift_debits_sender_once_and_recipient_opens_it(app, two):
    a, b = two
    credit(app, "a@example.com", 700)
    r = a.post("/api/gifts/send", json={"to": "bob", "kind": "pack", "ref": "jade-dragon", "message": "Joyeux anniv 🎉"})
    assert r.status_code == 200 and r.get_json()["credits"] == 200
    assert a.post("/api/gifts/send", json={"to": "bob", "kind": "pack", "ref": "jade-dragon"}).status_code == 409
    inbox = b.get("/api/gifts").get_json()
    assert inbox["pending"] == 1 and inbox["received"][0]["message"] == "Joyeux anniv 🎉"
    assert inbox["received"][0]["user"]["username"] == "alice" and "email" not in inbox["received"][0]["user"]
    gid = inbox["received"][0]["id"]
    assert "frame:dj-dragon" not in b.get("/api/shop/christmas").get_json()["owned"]
    assert b.post(f"/api/gifts/{gid}/open").get_json()["gift"]["status"] == "opened"
    assert "frame:dj-dragon" in b.get("/api/shop/christmas").get_json()["owned"]
    assert b.post(f"/api/gifts/{gid}/open").get_json()["already"] is True          # pas deux fois
    assert a.post(f"/api/gifts/{gid}/open").status_code == 404                      # seulement le destinataire
    assert b.post(f"/api/gifts/{gid}/thank").status_code == 200
    kinds = [n["kind"] for n in a.get("/api/notifications").get_json()["items"]]
    assert "gift_thanks" in kinds and "gift" in [n["kind"] for n in b.get("/api/notifications").get_json()["items"]]


def test_gift_refused_refunds_sender(app, two):
    a, b = two
    credit(app, "a@example.com", 300)
    a.post("/api/gifts/send", json={"to": "bob", "kind": "item", "ref": "frame:dj-dragon"})
    assert credits(app, "a@example.com") == 0
    gid = b.get("/api/gifts").get_json()["received"][0]["id"]
    assert b.post(f"/api/gifts/{gid}/refuse").status_code == 200
    assert credits(app, "a@example.com") == 300
    assert b.post(f"/api/gifts/{gid}/open").get_json()["gift"]["status"] == "refused"


def test_gift_bought_meanwhile_is_refunded_on_open(app, two):
    a, b = two
    credit(app, "a@example.com", 300); credit(app, "b@example.com", 300)
    a.post("/api/gifts/send", json={"to": "bob", "kind": "item", "ref": "frame:dj-dragon"})
    b.post("/api/shop/christmas/buy", json={"item": "frame:dj-dragon"})
    gid = b.get("/api/gifts").get_json()["received"][0]["id"]
    assert b.post(f"/api/gifts/{gid}/open").get_json()["gift"]["status"] == "void"
    assert credits(app, "a@example.com") == 300


def test_gift_rules(app, two, make_client):
    a, b = two
    credit(app, "a@example.com", 100)
    assert a.post("/api/gifts/send", json={"to": "bob", "kind": "pack", "ref": "jade-dragon"}).status_code == 402
    assert a.post("/api/gifts/send", json={"to": "alice", "kind": "credits", "amount": 50}).status_code == 400
    assert a.post("/api/gifts/send", json={"to": "nobody", "kind": "credits", "amount": 50}).status_code == 404
    assert a.post("/api/gifts/send", json={"to": "bob", "kind": "credits", "amount": 10}).status_code == 400
    assert a.post("/api/gifts/send", json={"to": "bob", "kind": "item", "ref": "banner:dj-montagnes"}).status_code == 404
    b.post("/api/social/block/alice")
    assert a.post("/api/gifts/send", json={"to": "bob", "kind": "credits", "amount": 50}).status_code == 403
    assert credits(app, "a@example.com") == 100
    assert make_client().post("/api/gifts/send", json={"to": "bob", "kind": "credits", "amount": 50}).status_code == 401


def test_credit_gift_and_daily_cap(app, two):
    a, b = two
    credit(app, "a@example.com", 10000)
    assert a.post("/api/gifts/send", json={"to": "bob", "kind": "credits", "amount": 2000}).status_code == 200
    assert a.post("/api/gifts/send", json={"to": "bob", "kind": "credits", "amount": 1001}).status_code == 429
    gid = b.get("/api/gifts").get_json()["received"][0]["id"]
    b.post(f"/api/gifts/{gid}/open")
    assert credits(app, "b@example.com") == 2000 and credits(app, "a@example.com") == 8000
    assert app.q1("SELECT SUM(delta) AS s FROM credit_tx").s == 0                       # rien créé, rien perdu


def test_owned_item_cannot_be_gifted(app, two):
    a, b = two
    credit(app, "a@example.com", 300); credit(app, "b@example.com", 600)
    b.post("/api/shop/christmas/buy", json={"item": "jade-dragon"})
    assert a.post("/api/gifts/send", json={"to": "bob", "kind": "item", "ref": "frame:dj-dragon"}).status_code == 409


# ── Crédits Wave ────────────────────────────────────────────────────────────
@pytest.fixture
def S(app, monkeypatch):
    app.STRIPE_KEY, app.STRIPE_PRICE, app.STRIPE_PUB, app.STRIPE_WH, app.R2_OK = "sk_test", "price_1", "pk_test", SECRET, True
    st = {"sub": subscription()}
    monkeypatch.setattr(app, "stripe_get_subscription", lambda sid: st["sub"])
    monkeypatch.setattr(app, "premium_price", lambda: {"amount": 299, "currency": "eur", "interval": "month"})
    return st


def test_each_paid_invoice_gives_1000_credits_once(app, S, two, make_client):
    set_user(app, "a@example.com", stripe_customer_id="cus_1")
    inv = {"id": "in_1", "customer": "cus_1", "subscription": "sub_1", "amount_paid": 299, "billing_reason": "subscription_cycle"}
    assert post_event(make_client(), event("evt_1", "invoice.paid", inv)).status_code == 200
    post_event(make_client(), event("evt_1b", "invoice.paid", inv))                  # même facture renvoyée
    assert credits(app, "a@example.com") == 1000
    post_event(make_client(), event("evt_2", "invoice.paid", dict(inv, id="in_2")))  # renouvellement
    assert credits(app, "a@example.com") == 2000
    post_event(make_client(), event("evt_3", "invoice.paid", dict(inv, id="in_3", amount_paid=0)))
    assert credits(app, "a@example.com") == 2000
    assert "wave_credits" in [n["kind"] for n in two[0].get("/api/notifications").get_json()["items"]]


def test_gifted_wave_gives_monthly_credits_without_double(app, two):
    a, _ = two
    t0 = int(time.time())
    set_user(app, "a@example.com", gift_until=t0 + 90 * 86400, wave_anchor=t0)
    a.get("/api/auth/me"); a.get("/api/auth/me")
    assert credits(app, "a@example.com") == 1000
    w = a.get("/api/wave").get_json()
    assert w["active"] and w["monthly"] == 1000 and t0 + 29 * 86400 < w["next_grant"] <= t0 + 30 * 86400 + 5
    row = lambda: app.q1("SELECT * FROM users WHERE email='a@example.com'")
    app.GIFTS["wave_tick"](row(), t0 + 61 * 86400)                                       # deux mois plus tard
    assert credits(app, "a@example.com") == 3000                                        # mois 2 et 3, une fois chacun
    app.GIFTS["wave_tick"](row(), t0 + 61 * 86400)
    assert app.GIFTS["wave_tick"](row(), t0 + 95 * 86400) is None                        # cadeau fini : plus rien
    assert credits(app, "a@example.com") == 3000


def test_stripe_subscriber_gets_no_extra_monthly_credits_from_tick(app, two):
    set_user(app, "a@example.com", plan_status="active", premium_until=int(time.time()) + 20 * 86400)
    two[0].get("/api/auth/me")
    assert credits(app, "a@example.com") == 0


def test_wave_gift_is_paid_once_then_opened_without_card(app, S, two, make_client, monkeypatch):
    a, b = two
    seen = {}
    def fake_checkout(sender, recipient, months, amount, currency, message, base):
        seen.update(sender=sender.id, recipient=recipient.id, months=months, amount=amount)
        return "cs_secret"
    monkeypatch.setattr(app, "stripe_create_wave_checkout", fake_checkout)
    assert a.post("/api/gifts/wave", json={"to": "bob", "months": 2}).status_code == 400
    r = a.post("/api/gifts/wave", json={"to": "bob", "months": 3, "message": "Pour toi"})
    assert r.get_json()["client_secret"] == "cs_secret" and seen["months"] == 3 and seen["amount"] == 897
    sess = {"id": "cs_1", "mode": "payment", "payment_status": "paid",
            "metadata": {"kind": "wave_gift", "sender": seen["sender"], "recipient": seen["recipient"], "months": "3",
                         "message": "Pour toi"}}
    assert post_event(make_client(), event("evt_g", "checkout.session.completed", sess)).status_code == 200
    post_event(make_client(), event("evt_g2", "checkout.session.completed", sess))     # renvoi : pas de second cadeau
    inbox = b.get("/api/gifts").get_json()
    assert len(inbox["received"]) == 1 and inbox["received"][0]["kind"] == "wave"
    gid = inbox["received"][0]["id"]
    assert b.post(f"/api/gifts/{gid}/refuse").status_code == 409
    b.post(f"/api/gifts/{gid}/open")
    me = b.get("/api/auth/me").get_json()
    assert me["premium"] and me["premium_src"] == "key" and "wave" in me["badges"]
    assert 89 * 86400 < me["premium_exp"] - time.time() <= 90 * 86400 + 5
    assert credits(app, "b@example.com") == 1000                                        # crédits du premier mois offert
    assert app.q1("SELECT plan_status FROM users WHERE email='b@example.com'").plan_status in ("", None)


def test_pack_images_are_served_only_for_a_live_pack_and_a_safe_name(app, make_client):
    c = make_client()
    r = c.get("/packs/crystal-cavern/pcd-cr-grotte.webp")
    assert r.status_code == 200 and r.headers["Content-Type"] == "image/webp" and len(r.data) > 1000
    assert c.get("/packs/crystal-cavern/x.js").status_code == 404
    assert c.get("/packs/crystal-cavern/..%2Fserver.py").status_code == 404
    assert c.get("/packs/pas-un-pack/ballon.webp").status_code == 404


def test_wave_badge_colour_follows_months_of_wave(app, two, make_client):
    a, _ = two
    app.x("UPDATE users SET gift_until=:g WHERE email='a@example.com'", g=app.FOREVER)
    uid = app.q1("SELECT id FROM users WHERE email='a@example.com'").id
    app.x("UPDATE users SET wave_anchor=:n WHERE id=:u", n=int(time.time()), u=uid)     # pas de versement automatique ici
    seen = []
    for months in (0, 1, 2, 3, 4, 6, 11, 12, 30):
        app.x("DELETE FROM wave_grants WHERE user_id=:u", u=uid)
        for i in range(months):
            app.x("INSERT INTO wave_grants (user_id,k,created) VALUES (:u,:k,'x')", u=uid, k=f"inv:{i}")
        seen.append(make_client().get("/api/users/alice").get_json()["wave_tier"])
    assert seen == [0, 1, 2, 2, 3, 4, 4, 5, 5]
    app.x("UPDATE users SET gift_until=0 WHERE id=:u", u=uid)
    assert make_client().get("/api/users/alice").get_json()["wave_tier"] == 0           # plus abonné : pas de badge
