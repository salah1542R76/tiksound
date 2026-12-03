"""Collection de Noël : crédits côté serveur, achat atomique, objets utilisables sans Premium."""
import christmas_shop


def credit(app, email, amount):
    app.x("UPDATE users SET credits=:c WHERE email=:e", c=amount, e=email)


def open_window(monkeypatch, value=True):
    monkeypatch.setattr(christmas_shop, "is_open", lambda now=None: value)


def test_pack_purchase_debits_once_and_unlocks_its_pieces(app, make_client, signup, monkeypatch):
    open_window(monkeypatch)
    c = make_client(); signup(c, "a@example.com", "alice"); credit(app, "a@example.com", 600)
    data = c.post("/api/shop/christmas/buy", json={"item": "christmas-magic"}).get_json()
    assert data["credits"] == 100 and "frame:xm-bonnet" in data["owned"]
    assert c.post("/api/shop/christmas/buy", json={"item": "christmas-magic"}).status_code == 409
    assert c.post("/api/shop/christmas/buy", json={"item": "frame:xm-bonnet"}).status_code == 409
    assert c.get("/api/auth/me").get_json()["credits"] == 100
    assert app.q1("SELECT SUM(delta) AS s FROM credit_tx").s == -500


def test_not_enough_credits_changes_nothing(app, make_client, signup, monkeypatch):
    open_window(monkeypatch)
    c = make_client(); signup(c, "a@example.com", "alice"); credit(app, "a@example.com", 499)
    assert c.post("/api/shop/christmas/buy", json={"item": "frozen-aurora"}).status_code == 402
    state = c.get("/api/shop/christmas").get_json()
    assert state["credits"] == 499 and state["owned"] == []
    assert c.post("/api/shop/christmas/buy", json={"item": "banner:nope"}).status_code == 404


def test_sales_stop_after_the_collection_but_items_stay(app, make_client, signup, monkeypatch):
    open_window(monkeypatch)
    c = make_client(); signup(c, "a@example.com", "alice"); credit(app, "a@example.com", 300)
    c.post("/api/shop/christmas/buy", json={"item": "frame:xm-givre"})
    open_window(monkeypatch, False)
    assert c.post("/api/shop/christmas/buy", json={"item": "name:xm-sucre"}).status_code == 410
    assert c.get("/api/shop/christmas").get_json()["owned"] == ["frame:xm-givre"]


def test_window_follows_paris_dates():
    assert christmas_shop.is_open(1796079600)          # 2026-12-01 00:00 Paris
    assert not christmas_shop.is_open(1796079599)      # 2026-11-30 23:59:59 Paris
    assert not christmas_shop.is_open(1799362800)      # 2027-01-08 00:00 Paris


def test_free_account_wears_only_what_it_bought(app, make_client, signup, monkeypatch):
    open_window(monkeypatch)
    c = make_client(); signup(c, "a@example.com", "alice")
    c.patch("/api/auth/me", json={"cos": {"frame": "xm-houx"}})          # pas acheté : ignoré
    assert c.get("/api/auth/me").get_json()["cos"] == {}
    credit(app, "a@example.com", 250)
    c.post("/api/shop/christmas/buy", json={"item": "frame:xm-houx"})
    assert c.patch("/api/auth/me", json={"cos": {"frame": "xm-houx"}}).status_code == 200
    assert make_client().get("/api/users/alice").get_json()["cos"] == {"frame": "xm-houx"}
    assert c.patch("/api/auth/me", json={"cos": {"frame": "xm-houx", "effect": "wave-chill"}}).status_code == 403


def test_premium_does_not_get_christmas_items_for_free(app, make_client, signup):
    c = make_client(); signup(c, "a@example.com", "alice")
    app.x("UPDATE users SET gift_until=:g WHERE email='a@example.com'", g=app.FOREVER)
    c.patch("/api/auth/me", json={"cos": {"banner": "xm-magic", "frame": "wave-crete"}})
    assert c.get("/api/auth/me").get_json()["cos"] == {"frame": "wave-crete"}


def test_only_admin_grants_credits(app, make_client, signup):
    c = make_client(); signup(c, "a@example.com", "alice")
    assert c.post("/api/admin/credits", json={"user": "alice", "amount": 500}).status_code == 403


def test_admin_gives_credits_and_it_is_logged(app, make_client, signup, monkeypatch):
    c = make_client(); signup(c, "a@example.com", "alice")
    monkeypatch.setattr(app, "ADMIN_EMAILS", {"a@example.com"})
    assert c.post("/api/admin/credits", json={"user": "ALICE", "amount": 500}).get_json()["credits"] == 500
    assert c.post("/api/admin/credits", json={"user": "nobody", "amount": 5}).status_code == 400
    assert app.q1("SELECT reason FROM credit_tx").reason == "admin"


def test_weekly_quests_pay_once_and_reset_on_monday_paris(app, make_client, signup, monkeypatch):
    import quests
    c = make_client(); signup(c, "a@example.com", "alice")
    uid = app.q1("SELECT id FROM users WHERE email='a@example.com'").id
    assert c.post("/api/quests/claim", json={"quest": "listen30"}).status_code == 400
    t0 = 1796382000                                          # vendredi 4 déc. 2026, 12:00 Paris
    for i in range(40):                                      # un battement par minute : 30 min comptées
        quests.beat(app.engine, uid, f"https://www.tiktok.com/@a/video/{i % 12}", fx=i < 10, now=t0 + i * 60)
    assert not quests.beat(app.engine, uid, "", False, now=t0 + 39 * 60 + 10)      # trop rapproché : refusé
    monkeypatch.setattr(quests.time, "time", lambda: t0 + 3600)
    state = {q["id"]: q for q in c.get("/api/quests").get_json()["quests"]}
    assert len(state) == 10 and state["listen60"]["value"] == 40 and state["listen30"]["value"] == 30 and state["tracks10"]["value"] == 10
    assert state["fx10"]["value"] == 10 and state["days3"]["value"] == 1
    assert c.post("/api/quests/claim", json={"quest": "listen30"}).get_json()["credits"] == 100
    assert c.post("/api/quests/claim", json={"quest": "listen30"}).status_code == 409
    week, _, reset = quests.week_bounds(t0)
    assert week == "2026-11-30" and reset == 1796598000    # lundi 7 déc. 00:00 Paris = dim. 6 déc. 23:00 UTC
    monkeypatch.setattr(quests.time, "time", lambda: reset + 1)
    assert {q["id"]: q for q in c.get("/api/quests").get_json()["quests"]}["listen30"] == dict(
        state["listen30"], value=0, claimed=False)


def test_daily_listening_cap(app, make_client, signup):
    import quests
    c = make_client(); signup(c, "a@example.com", "alice")
    uid = app.q1("SELECT id FROM users WHERE email='a@example.com'").id
    t0 = 1796382000
    counted = sum(quests.beat(app.engine, uid, "", False, now=t0 + i * 60) for i in range(200))
    assert counted == quests.DAY_CAP


def test_christmas_cursor_and_trail_only_once_bought(app, make_client, signup, monkeypatch):
    open_window(monkeypatch)
    c = make_client(); signup(c, "a@example.com", "alice")
    c.patch("/api/auth/me", json={"ui": {"cur": "xm-sapin", "trail": "xm-flocons"}})
    assert c.get("/api/auth/me").get_json()["ui"] == {}
    credit(app, "a@example.com", 500)
    assert "trail:xm-ampoules" in c.post("/api/shop/christmas/buy", json={"item": "christmas-magic"}).get_json()["owned"]
    c.patch("/api/auth/me", json={"ui": {"cur": "xm-sapin", "trail": "xm-ampoules"}})
    assert c.get("/api/auth/me").get_json()["ui"] == {"cur": "xm-sapin", "trail": "xm-ampoules"}
