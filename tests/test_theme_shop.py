"""Boutique de thèmes : tous les thèmes sont inclus avec Premium, rien n'est vendu à l'unité."""
import pytest


@pytest.fixture
def paywall(app, monkeypatch):
    monkeypatch.setattr(app, "paywall_on", lambda: True)


def equip(client, theme="christmas-wave"):
    return client.patch("/api/themes/active", json={"theme": theme})


def test_free_account_sees_no_theme_and_cannot_equip(paywall, make_client, signup):
    client = make_client()
    assert equip(client).status_code == 401
    signup(client, "free@example.com", "freeuser")
    assert equip(client).status_code == 403
    me = client.get("/api/auth/me").json
    assert (me["theme_owned"], me["theme_active"]) == ([], "")


def test_premium_gets_every_theme_and_it_follows_the_account(paywall, app, make_client, signup):
    desktop, phone = make_client(), make_client()
    signup(desktop, "prem@example.com", "premuser")
    app.x("UPDATE users SET gift_until=:g WHERE email='prem@example.com'", g=app.FOREVER)
    assert equip(desktop, "invented").status_code == 404
    data = equip(desktop, "frozen-night").json
    assert data["theme_active"] == "frozen-night" and len(data["theme_owned"]) == 6
    me = phone.post("/api/auth/login", json={"email": "prem@example.com", "password": "motdepasse1"}).json
    assert me["theme_active"] == "frozen-night"
    assert equip(phone, "").json["theme_active"] == ""
    app.x("UPDATE users SET gift_until=0, shop_theme='aurora-winter' WHERE email='prem@example.com'")
    assert desktop.get("/api/auth/me").json["theme_active"] == ""      # abonnement fini : thème retiré


def test_purchase_routes_are_gone(make_client):
    client = make_client()
    assert client.post("/api/themes/checkout", json={"theme": "christmas-wave"}).status_code in (404, 405)
    assert client.post("/api/themes/webhook", data=b"{}").status_code in (404, 405)
