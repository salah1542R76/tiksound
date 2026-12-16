"""Calendrier des sorties : un pack apparaît le lundi 00:00 heure de Paris, jamais avant (horloge simulée)."""
import calendar

import pytest

import christmas_shop

MON_DEC7 = calendar.timegm((2026, 12, 6, 23, 0, 0))        # lundi 7 déc. 2026 00:00 Paris (hiver, UTC+1)
MON_JUN7 = calendar.timegm((2027, 6, 6, 22, 0, 0))         # lundi 7 juin 2027 00:00 Paris (été, UTC+2)


@pytest.fixture
def future_pack(monkeypatch, tmp_path):
    """Un pack « Lunar Dream » prévu le lundi 7 décembre, avec son fichier de dessins."""
    items = dict(christmas_shop.ITEMS, **{"frame:lu-lune": 300, "banner:lu-ciel": 200, "name:lu-etoile": 100})
    packs = dict(christmas_shop.PACKS, **{"lunar-dream": ("frame:lu-lune", "banner:lu-ciel")})
    monkeypatch.setattr(christmas_shop, "ITEMS", items)
    monkeypatch.setattr(christmas_shop, "PACKS", packs)
    monkeypatch.setattr(christmas_shop, "PACK_PRICES", dict(christmas_shop.PACK_PRICES, **{"lunar-dream": 350}))
    monkeypatch.setattr(christmas_shop, "RELEASES", dict(christmas_shop.RELEASES, **{"lunar-dream": "2026-12-07"}))
    monkeypatch.setattr(christmas_shop, "COLLECTIONS", christmas_shop.COLLECTIONS + (("celeste", "Céleste", False, "lu-"),))
    (tmp_path / "lunar-dream.js").write_text("xmAdd({})", encoding="utf-8")
    monkeypatch.setattr(christmas_shop, "ASSETS", str(tmp_path))
    clock = {"now": MON_DEC7 - 1}
    monkeypatch.setattr(christmas_shop, "NOW", lambda: clock["now"])
    return clock


def admin(app, make_client, signup, monkeypatch):
    c = make_client(); signup(c, "a@example.com", "alice")
    monkeypatch.setattr(app, "ADMIN_EMAILS", {"a@example.com"})
    app.x("UPDATE users SET credits=5000 WHERE email='a@example.com'")
    return c


def test_monday_midnight_paris_in_winter_and_summer():
    assert christmas_shop.monday_ts("2026-12-07") == MON_DEC7
    assert christmas_shop.monday_ts("2027-06-07") == MON_JUN7
    assert christmas_shop.valid_monday("2026-12-07")
    assert not christmas_shop.valid_monday("2026-12-08") and not christmas_shop.valid_monday("2026-13-07")
    assert not christmas_shop.valid_monday("") and not christmas_shop.valid_monday(None)


def test_future_pack_is_invisible_unbuyable_and_never_downloaded(app, make_client, signup, monkeypatch, future_pack):
    c = admin(app, make_client, signup, monkeypatch)
    shop = c.get("/api/shop/christmas").get_json()
    assert "lunar-dream" not in shop["packs"] and "frame:lu-lune" not in shop["items"]
    assert "name:lu-etoile" not in shop["items"]                      # objet seul d'une collection pas encore sortie
    assert "celeste" not in [col["id"] for col in shop["collections"]] and shop["assets"] == []
    assert "sakura-garden" in shop["packs"]                           # les packs déjà sortis restent là
    assert c.get("/packs/lunar-dream.js").status_code == 404
    assert c.post("/api/shop/christmas/buy", json={"item": "lunar-dream"}).status_code == 404
    assert c.post("/api/shop/christmas/buy", json={"item": "frame:lu-lune"}).status_code == 404
    assert app.q1("SELECT credits FROM users").credits == 5000


def test_pack_appears_exactly_on_monday_midnight(app, make_client, signup, monkeypatch, future_pack):
    c = admin(app, make_client, signup, monkeypatch)
    future_pack["now"] = MON_DEC7
    shop = make_client().get("/api/shop/christmas").get_json()          # visible aussi sans compte
    assert "lunar-dream" in shop["packs"] and shop["assets"] == ["lunar-dream"]
    assert "celeste" in [col["id"] for col in shop["collections"]] and "name:lu-etoile" in shop["items"]
    r = c.get("/packs/lunar-dream.js")
    assert r.status_code == 200 and b"xmAdd" in r.data
    assert c.post("/api/shop/christmas/buy", json={"item": "lunar-dream"}).get_json()["credits"] == 4650


def test_admin_moves_disables_and_schedules_packs(app, make_client, signup, monkeypatch, future_pack):
    c = admin(app, make_client, signup, monkeypatch)
    future_pack["now"] = MON_DEC7
    assert c.post("/api/admin/packs", json={"pack": "lunar-dream", "day": "2026-12-15"}).status_code == 400  # un mardi
    rows = {p["id"]: p for p in c.post("/api/admin/packs", json={"pack": "lunar-dream", "day": "2026-12-14"}).get_json()["packs"]}
    assert rows["lunar-dream"] == dict(rows["lunar-dream"], day="2026-12-14", live=False, disabled=False)
    assert "lunar-dream" not in c.get("/api/shop/christmas").get_json()["packs"]
    c.post("/api/admin/packs", json={"pack": "lunar-dream", "day": "2026-12-07"})
    assert "lunar-dream" in c.get("/api/shop/christmas").get_json()["packs"]
    c.post("/api/shop/christmas/buy", json={"item": "frame:lu-lune"})
    c.post("/api/admin/packs", json={"pack": "lunar-dream", "disabled": True})
    shop = c.get("/api/shop/christmas").get_json()
    assert "lunar-dream" not in shop["packs"] and "banner:lu-ciel" not in shop["items"]
    assert "frame:lu-lune" in shop["items"] and "frame:lu-lune" in shop["owned"]     # déjà acheté : gardé
    assert c.get("/packs/lunar-dream.js").status_code == 404
    c.post("/api/admin/packs", json={"pack": "lunar-dream", "disabled": False})
    assert next(p for p in c.get("/api/admin/packs").get_json()["packs"] if p["id"] == "lunar-dream") == dict(
        id="lunar-dream", day="2026-12-07", disabled=False, live=True, items=2, price=350)
    assert c.post("/api/admin/packs", json={"pack": "nope", "day": "2026-12-07"}).status_code == 404


def test_pack_admin_is_reserved_to_the_admin(app, make_client, signup, future_pack):
    c = make_client(); signup(c, "b@example.com", "bob")
    assert c.get("/api/admin/packs").status_code == 403
    assert c.post("/api/admin/packs", json={"pack": "lunar-dream", "day": "2026-11-30"}).status_code == 403
    assert make_client().get("/api/admin/packs").status_code == 401


def test_real_lunar_dream_pack_waits_for_its_monday(app, make_client, monkeypatch):
    monkeypatch.setattr(christmas_shop, "RELEASES", dict(christmas_shop.RELEASES, **{"lunar-dream": "2026-12-07"}))
    c = make_client()
    monkeypatch.setattr(christmas_shop, "NOW", lambda: MON_DEC7 - 1)
    assert c.get("/packs/lunar-dream.js").status_code == 404
    assert "lunar-dream" not in c.get("/api/shop/christmas").get_json()["packs"]
    monkeypatch.setattr(christmas_shop, "NOW", lambda: MON_DEC7)
    r = c.get("/packs/lunar-dream.js")
    assert r.status_code == 200 and b"fr-lu-croissant" in r.data and b"xmAdd(" in r.data
    shop = c.get("/api/shop/christmas").get_json()
    assert shop["packs"]["lunar-dream"]["items"] == list(christmas_shop.PACKS["lunar-dream"]) and "lunar-dream" in shop["assets"]


def test_a_pack_ships_its_cursor_and_trail_on_its_monday(app, make_client, monkeypatch):
    monkeypatch.setattr(christmas_shop, "RELEASES", dict(christmas_shop.RELEASES, **{"jade-dragon": "2026-12-14"}))
    c = make_client()
    monkeypatch.setattr(christmas_shop, "NOW", lambda: calendar.timegm((2026, 12, 13, 22, 59, 59)))
    assert c.get("/packs/jade-dragon.js").status_code == 404
    monkeypatch.setattr(christmas_shop, "NOW", lambda: calendar.timegm((2026, 12, 13, 23, 0, 0)))
    r = c.get("/packs/jade-dragon.js")
    assert r.status_code == 200 and b'"dj-perle"' in r.data and b'"trails"' in r.data
    assert c.get("/api/shop/christmas").get_json()["packs"]["jade-dragon"]["price"] == 500


def test_miami_nights_is_removed_and_refunded(app, make_client, signup):
    c = make_client(); signup(c, "m@example.com", "milo")
    uid = app.q1("SELECT id FROM users WHERE email='m@example.com'").id
    app.x("INSERT INTO user_items (user_id,item,created) VALUES (:u,'miami-nights','x'),(:u,'banner:mn-skyline','x')", u=uid)
    assert dict(christmas_shop.refund_removed(app.engine)) == {uid: 500}
    shop = c.get("/api/shop/christmas").get_json()
    assert "miami-nights" not in shop["packs"] and not [i for i in list(shop["items"]) + shop["owned"] if ":mn-" in i]
    assert all(col["id"] != "miami" for col in shop["collections"])
    assert c.patch("/api/auth/me", json={"cos": {"frame": "mn-palmier"}}).get_json()["cos"].get("frame") != "mn-palmier"
    assert c.get("/packs/miami-nights.js").status_code == 404


def test_every_pack_is_on_sale_and_has_its_drawings(app, make_client):
    shop = make_client().get("/api/shop/christmas").get_json()
    soon = (set(christmas_shop.RETIRED) | {p for p, d in christmas_shop.RELEASES.items() if christmas_shop.monday_ts(d) > christmas_shop.NOW()})   # packs de saison programmés plus tard : pas encore visibles
    assert set(shop["packs"]) == set(christmas_shop.PACKS) - soon
    weekly = {p for p in christmas_shop.PACKS if p not in soon and (christmas_shop.os.path.isfile(christmas_shop.os.path.join(christmas_shop.ASSETS, p + ".js")))}
    assert len(weekly) >= 17 and set(shop["assets"]) == weekly     # les packs de base peuvent aussi avoir leur fichier (v4)


def test_removed_packs_are_gone_and_buyers_get_their_credits_back_once(app, make_client, signup):
    c = make_client(); signup(c, "r@example.com", "rita")
    signup(make_client(), "s@example.com", "sami")
    uid = app.q1("SELECT id FROM users WHERE email='r@example.com'").id
    sid = app.q1("SELECT id FROM users WHERE email='s@example.com'").id
    app.x("UPDATE users SET credits=10 WHERE id=:u", u=uid)
    app.x("INSERT INTO user_items (user_id,item,created) VALUES (:u,'retro-future','x')", u=uid)       # pack entier : 500
    app.x("INSERT INTO user_items (user_id,item,created) VALUES (:u,'frame:po-damier','x')", u=uid)   # objet seul : 300
    app.x("INSERT INTO user_items (user_id,item,created) VALUES (:u,'frame:sk-branche','x')", u=uid)    # objet gardé
    app.x("INSERT INTO gifts (id,sender,recipient,kind,ref,cost,status,created) VALUES ('g1',:s,:u,'item','frame:uq-casque',300,'pending','x')", s=sid, u=uid)
    assert dict(christmas_shop.refund_removed(app.engine)) == {uid: 800}
    assert christmas_shop.refund_removed(app.engine) == []                                     # une seule fois
    assert app.q1("SELECT credits FROM users WHERE id=:u", u=uid).credits == 810
    assert app.q1("SELECT credits FROM users WHERE id=:u", u=sid).credits == 300               # cadeau pas ouvert : rendu à l'expéditeur
    assert [r.item for r in app.q("SELECT item FROM user_items WHERE user_id=:u", u=uid)] == ["frame:sk-branche"]
    shop = c.get("/api/shop/christmas").get_json()
    assert not any(i.split(":", 1)[1][:3] in ("uq-", "po-", "rl-", "nc-", "rf-") for i in list(shop["items"]) + list(shop["owned"]))
    assert c.patch("/api/auth/me", json={"cos": {"frame": "rf-casque"}}).get_json()["cos"].get("frame") != "rf-casque"
    assert make_client().get("/packs/retro-future.js").status_code == 404
