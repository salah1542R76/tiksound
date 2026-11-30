import json

import pytest

from test_stripe import sign


@pytest.fixture
def shop(app, monkeypatch):
    monkeypatch.setenv("STRIPE_THEME_TEST_KEY", "sk_test_checkout")
    monkeypatch.setenv("STRIPE_THEME_TEST_WEBHOOK_SECRET", "whsec_themes")
    monkeypatch.setenv("PUBLIC_URL", "https://test.tikwave.fr")
    monkeypatch.setattr(app, "ADMIN_EMAILS", {"theme@example.com", "alice@example.com", "refund@example.com",
                                               "expiry@example.com", "winter@example.com"})
    orders = []

    def create_session(order, base, key):
        assert base == "https://test.tikwave.fr"
        assert key == "sk_test_checkout"
        orders.append(order)
        return {"id": f"cs_test_{order.id}", "url": f"https://checkout.stripe.com/c/pay/{order.id}"}

    monkeypatch.setattr("theme_shop.stripe_session", create_session)
    return orders


def event(client, event_type, obj, *, secret="whsec_themes", live=False):
    raw = json.dumps({"type": event_type, "livemode": live, "data": {"object": obj}}).encode()
    return client.post("/api/themes/webhook", data=raw,
                       headers={"Stripe-Signature": sign(raw, secret)},
                       content_type="application/json")


def session(order):
    return {"id": f"cs_test_{order.id}", "client_reference_id": order.id,
            "mode": "payment", "currency": "eur", "amount_total": 99,
            "payment_intent": f"pi_{order.id}", "payment_status": "paid",
            "metadata": {"tikwave_theme_order": order.id, "tikwave_theme": order.theme}}


def start(client, theme="christmas-wave"):
    return client.post("/api/themes/checkout", json={"theme": theme})


def equip(client, theme="christmas-wave"):
    return client.patch("/api/themes/active", json={"theme": theme})


def test_test_mode_only_and_requires_login(shop, make_client, monkeypatch, signup):
    client = make_client()
    assert client.get("/api/themes").json == {"checkout_enabled": False, "price_cents": 99, "currency": "EUR"}
    assert start(client).status_code == 401
    signup(client, "theme@example.com", "themelover")
    catalog = client.get("/api/themes")
    assert catalog.json["checkout_enabled"] is True and "no-store" in catalog.headers["Cache-Control"]
    assert start(client, "invented").status_code == 404
    assert equip(client).status_code == 403
    monkeypatch.setenv("STRIPE_THEME_TEST_KEY", "sk_live_checkout")
    assert not client.get("/api/themes").json["checkout_enabled"]
    assert start(client).status_code == 503
    assert not shop



def test_shop_test_checkout_and_equip_are_denied_for_regular_accounts(shop, app, make_client, signup):
    client = make_client()
    account = signup(client, "listener@example.com", "listener")
    assert not client.get("/api/themes").json["checkout_enabled"]
    assert start(client).status_code == 403
    assert not shop
    app.x("""INSERT INTO theme_orders (id,user_id,theme,state,created)
             VALUES ('past-test',:u,'christmas-wave','paid',0)""", u=account["id"])
    assert equip(client).status_code == 403
    assert client.get("/api/auth/me").json["theme_owned"] == []

def test_payment_is_idempotent_and_account_scoped(shop, make_client, signup):
    alice, other, alice_phone = (make_client() for _ in range(3))
    signup(alice, "alice@example.com", "alice")
    signup(other, "other@example.com", "other")
    assert start(alice).json == start(alice).json
    assert shop[0].id == shop[1].id
    assert equip(alice).status_code == 403
    paid = session(shop[0])
    assert event(alice, "checkout.session.completed", paid, secret="wrong").status_code == 400
    for invalid in ({**paid, "amount_total": 100}, {**paid, "currency": "usd"},
                    {**paid, "payment_status": "unpaid"}, {**paid, "id": "cs_test_forged"}):
        assert event(alice, "checkout.session.completed", invalid).status_code == 200
        assert equip(alice).status_code == 403
    assert event(alice, "checkout.session.completed", paid, live=True).status_code == 200
    assert equip(alice).status_code == 403

    assert event(alice, "checkout.session.completed", paid).status_code == 200
    assert event(alice, "checkout.session.completed", paid).status_code == 200
    assert start(alice).status_code == 409
    assert equip(alice).json == {"theme_owned": ["christmas-wave"], "theme_active": "christmas-wave"}
    assert equip(other).status_code == 403
    phone = alice_phone.post("/api/auth/login", json={"email": "alice@example.com", "password": "motdepasse1"}).json
    assert phone["theme_owned"] == ["christmas-wave"]
    assert phone["theme_active"] == "christmas-wave"
    assert equip(alice_phone, "").json["theme_active"] == ""
    assert alice.get("/api/auth/me").json["theme_active"] == ""


@pytest.mark.parametrize("refund_first", [True, False])
def test_full_refund_revokes_and_late_event_does_not_restore(shop, make_client, signup, refund_first):
    client = make_client()
    signup(client, "refund@example.com", "refundtest")
    assert start(client).status_code == 200
    paid = session(shop[0])
    refund = {"id": "ch_refunded", "payment_intent": paid["payment_intent"],
              "metadata": paid["metadata"], "currency": "eur", "amount": 99, "refunded": True}
    if not refund_first:
        assert event(client, "checkout.session.completed", paid).status_code == 200
        assert equip(client).status_code == 200
        assert event(client, "charge.refunded", {**refund, "refunded": False}).status_code == 200
        assert client.get("/api/auth/me").json["theme_active"] == "christmas-wave"
    assert event(client, "charge.refunded", refund).status_code == 200
    assert event(client, "checkout.session.completed", paid).status_code == 200
    assert client.get("/api/auth/me").json["theme_owned"] == []
    assert client.get("/api/auth/me").json["theme_active"] == ""
    assert start(client).status_code == 200
    assert shop[-1].id != shop[0].id


def test_expired_checkout_can_be_reopened(shop, make_client, signup):
    client = make_client()
    signup(client, "expiry@example.com", "expirytest")
    assert start(client).status_code == 200
    expired = {**session(shop[0]), "payment_status": "unpaid", "payment_intent": None}
    assert event(client, "checkout.session.expired", expired).status_code == 200
    assert start(client).status_code == 200
    assert shop[-1].id != shop[0].id
