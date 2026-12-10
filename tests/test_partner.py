"""Partenariat RL Drop : un code par nouvel abonné Wave, au premier paiement, tiré d'un lot créé par l'admin."""
from test_gifts import S, two  # noqa: F401  (fixtures)
from test_stripe import event, post_event, set_user


def admin(app, monkeypatch, c):
    monkeypatch.setattr(app, "ADMIN_EMAILS", {"a@example.com"})
    return c


def test_only_admin_creates_codes_and_sees_them(app, two, monkeypatch):
    a, b = two
    assert b.post("/api/admin/partner", json={"count": 3}).status_code == 403
    assert b.get("/api/admin/partner").status_code == 403
    admin(app, monkeypatch, a)
    made = a.post("/api/admin/partner", json={"count": 3}).get_json()
    assert len(made["codes"]) == 3 and len(set(made["codes"])) == 3
    assert all(c.startswith("TWRL-") and len(c) == 14 for c in made["codes"])
    st = a.get("/api/admin/partner").get_json()
    assert st["free"] == 3 and st["given"] == 0 and sorted(st["codes"]) == sorted(made["codes"])
    assert a.post("/api/admin/partner", json={"count": 5001}).status_code == 400


def test_first_subscription_payment_gives_one_code_once(app, S, two, make_client, monkeypatch):
    a, b = two
    admin(app, monkeypatch, a)
    codes = a.post("/api/admin/partner", json={"count": 2}).get_json()["codes"]
    set_user(app, "b@example.com", stripe_customer_id="cus_1")
    inv = {"id": "in_1", "customer": "cus_1", "subscription": "sub_1", "amount_paid": 299,
           "billing_reason": "subscription_create"}
    post_event(make_client(), event("evt_1", "invoice.paid", inv))
    got = b.get("/api/auth/me").get_json()["partner_code"]
    assert got in codes
    post_event(make_client(), event("evt_2", "invoice.paid", dict(inv, id="in_2", billing_reason="subscription_cycle")))
    post_event(make_client(), event("evt_3", "invoice.paid", dict(inv, id="in_3")))   # réabonnement : toujours un seul
    assert b.get("/api/auth/me").get_json()["partner_code"] == got
    st = a.get("/api/admin/partner").get_json()
    assert st["free"] == 1 and st["given"] == 1
    assert "partner_code" not in make_client().get("/api/users/bob").get_json()      # jamais visible par les autres
    assert a.get("/api/auth/me").get_json().get("partner_code") is None


def test_renewal_of_an_old_subscriber_gives_nothing_and_empty_stock_is_harmless(app, S, two, make_client, monkeypatch):
    a, b = two
    set_user(app, "b@example.com", stripe_customer_id="cus_1")
    inv = {"id": "in_1", "customer": "cus_1", "subscription": "sub_1", "amount_paid": 299,
           "billing_reason": "subscription_cycle"}                                   # abonné d'avant le partenariat
    assert post_event(make_client(), event("evt_1", "invoice.paid", inv)).status_code == 200   # aucun code en stock
    assert b.get("/api/auth/me").get_json().get("partner_code") is None
    admin(app, monkeypatch, a)
    a.post("/api/admin/partner", json={"count": 1})
    post_event(make_client(), event("evt_2", "invoice.paid", dict(inv, id="in_2", billing_reason="subscription_cycle")))
    assert b.get("/api/auth/me").get_json().get("partner_code") is None
