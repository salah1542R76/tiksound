"""Commentaires, réactions, mentions, messages privés, statut, salons, classement, bonus du jour, parrainage."""
import time

import pytest


@pytest.fixture
def duo(app, make_client, signup):
    a, b = make_client(), make_client()
    signup(a, "a@example.com", "alice"); signup(b, "b@example.com", "bruno")
    return a, b


def befriend(a, b):
    assert a.post("/api/social/friends/bruno").status_code == 200
    assert b.post("/api/social/friends/alice").status_code == 200


def post(c, n=1):
    r = c.post("/api/posts", json={"url": f"https://www.tiktok.com/@a/video/{n}", "title": "Vague", "author": "A"})
    assert r.status_code in (200, 201), r.get_json()
    return r.get_json().get("id") or r.get_json()["post"]["id"]


def notifs(c):
    return [n["kind"] for n in c.get("/api/notifications").get_json()["items"]]


def test_comments_reactions_and_mentions(app, duo, make_client, signup):
    a, b = duo
    signup(make_client(), "c@example.com", "chloe")
    pid = post(a)
    r = b.post(f"/api/posts/{pid}/comments", json={"body": "Trop bien @chloe et @alice <b>"})
    assert r.status_code == 201 and r.get_json()["comment"]["body"].endswith("<b>")
    assert "comment" in notifs(a)
    cid = app.q1("SELECT id FROM users WHERE username='chloe'").id
    assert app.q1("SELECT kind FROM notifications WHERE user_id=:u", u=cid).kind == "mention"
    assert a.post(f"/api/posts/{pid}/comments", json={"body": "   "}).status_code == 400
    lst = make_client().get(f"/api/posts/{pid}/comments").get_json()["comments"]
    assert len(lst) == 1 and "email" not in lst[0]["user"]
    assert b.post(f"/api/posts/{pid}/react", json={"e": "🔥"}).get_json() == {"comments": 1, "reactions": {"🔥": 1}, "reacted": ["🔥"]}
    assert b.post(f"/api/posts/{pid}/react", json={"e": "💩"}).status_code == 400
    feed = b.get("/api/posts").get_json()["posts"][0]
    assert feed["comments"] == 1 and feed["reactions"] == {"🔥": 1} and feed["reacted"] == ["🔥"]
    assert b.post(f"/api/posts/{pid}/react", json={"e": "🔥"}).get_json()["reactions"] == {}
    assert make_client().delete(f"/api/comments/{lst[0]['id']}").status_code == 401
    assert a.delete(f"/api/comments/{lst[0]['id']}").status_code == 200          # le propriétaire du son peut retirer un commentaire


def test_profile_shows_published_sounds_and_live_status(duo):
    a, b = duo
    post(a, 1); post(a, 2)
    a.post("/api/presence", json={"playing": True, "track": {"url": "https://www.tiktok.com/@a/video/1", "title": "Vague", "author": "A", "cover": "javascript:x"}})
    u = b.get("/api/users/alice").get_json()
    assert len(u["posts"]) == 2 and u["np"]["title"] == "Vague" and "cover" not in u["np"]
    a.patch("/api/auth/me", json={"np_off": True})
    assert b.get("/api/users/alice").get_json()["np"] is None


def test_private_messages_are_gone(duo):
    a, b = duo
    befriend(a, b)
    assert a.post("/api/dm/bruno", json={"body": "salut"}).status_code in (404, 405)
    assert a.get("/api/dm/unread").status_code == 404


def test_listen_together_room(duo):
    a, b = duo
    room = a.post("/api/rooms").get_json()
    code = room["code"]
    assert room["host"] and len(code) == 6
    assert b.post(f"/api/rooms/{code}", json={"pos": 3}).status_code == 403          # seul l'hôte choisit
    a.post(f"/api/rooms/{code}", json={"track": {"url": "https://www.tiktok.com/@a/video/1", "title": "Vague"}, "pos": 10, "playing": True})
    st = b.get(f"/api/rooms/{code.lower()}").get_json()
    assert not st["host"] and st["track"]["title"] == "Vague" and st["playing"] and st["pos"] >= 10 and len(st["members"]) == 2
    a.delete(f"/api/rooms/{code}")
    assert b.get(f"/api/rooms/{code}").status_code == 404


def test_leaderboard_and_daily_bonus_and_referral(app, make_client, signup):
    import quests
    a = make_client(); signup(a, "a@example.com", "alice")
    aid = app.q1("SELECT id FROM users WHERE username='alice'").id
    week = quests.week_bounds()[0]
    app.x("INSERT INTO quest_progress (user_id,week,quest,value) VALUES (:u,:w,'listen30',42)", u=aid, w=week)
    lb = a.get("/api/leaderboard").get_json()
    assert lb["top"][0]["username"] == "alice" and lb["top"][0]["minutes"] == 42 and lb["me"]["rank"] == 1
    a.patch("/api/auth/me", json={"lb_off": True})
    assert make_client().get("/api/leaderboard").get_json()["top"] == []
    d = a.post("/api/daily").get_json()
    assert d["granted"] == 15 and d["streak"] == 1
    assert a.post("/api/daily").get_json()["granted"] == 0                                  # une fois par jour
    app.x("UPDATE users SET daily_last=:d, daily_streak=6 WHERE id=:u", d=quests.paris_day(time.time() - 86400), u=aid)
    d = a.post("/api/daily").get_json()
    assert (d["granted"], d["streak"], d["bonus"]) == (145, 7, True)
    # parrainage : payé quand le filleul a écouté 30 minutes
    b = make_client()
    r = b.post("/api/auth/register", json={"email": "b@example.com", "username": "bruno", "password": "motdepasse1", "ref": "alice"})
    import re
    code = re.match(r"(\d{6})", app.OUTBOX[-1]["subject"]).group(1)
    assert b.post("/api/auth/verify", json={"email": "b@example.com", "code": code}).status_code == 201
    bid = app.q1("SELECT id FROM users WHERE username='bruno'").id
    before = app.q1("SELECT credits FROM users WHERE id=:u", u=aid).credits
    assert b.post("/api/daily").get_json()["referral"] is None
    app.x("INSERT INTO quest_progress (user_id,week,quest,value) VALUES (:u,:w,'listen30',31)", u=bid, w=week)
    app.x("UPDATE users SET daily_last='' WHERE id=:u", u=bid)
    assert b.post("/api/daily").get_json()["referral"] == 200
    assert b.post("/api/daily").get_json()["referral"] is None
    assert app.q1("SELECT credits FROM users WHERE id=:u", u=aid).credits == before + 200
    assert a.get("/api/referral").get_json()["done"] == 1


def test_mystery_pack_event_and_secret_badges(app, make_client, signup):
    import christmas_shop
    a = make_client(); signup(a, "a@example.com", "alice")
    aid = app.q1("SELECT id FROM users WHERE username='alice'").id
    assert a.post("/api/shop/christmas/mystery").status_code == 402
    app.x("UPDATE users SET credits=450 WHERE id=:u", u=aid)
    d = a.post("/api/shop/christmas/mystery").get_json()
    assert d["credits"] == 250 and d["won"] in d["owned"] and d["won"] in christmas_shop.ITEMS
    assert not d["won"].startswith(("theme:", "name:ev-"))
    # objet d'événement : jamais vendu, offert pendant la période seulement
    assert a.post("/api/shop/christmas/buy", json={"item": "name:ev-minuit"}).status_code == 404
    christmas_shop.EVENTS["nouvel-an-2027"].update(start="2000-01-01", end="2999-01-01")
    try:
        assert a.get("/api/shop/christmas").get_json()["events"][0]["claimed"] is False
        st = a.post("/api/events/claim", json={"event": "nouvel-an-2027"}).get_json()
        assert "name:ev-minuit" in st["owned"] and st["events"][0]["claimed"]
        assert a.post("/api/events/claim", json={"event": "nouvel-an-2027"}).status_code == 409
        me = a.patch("/api/auth/me", json={"cos": {"name": "ev-minuit"}}).get_json()
        assert me["cos"].get("name") == "ev-minuit" and "ny2027" in me["badges"]
    finally:
        christmas_shop.EVENTS["nouvel-an-2027"].update(start="2026-12-29", end="2027-01-05")
    assert a.post("/api/events/claim", json={"event": "nouvel-an-2027"}).status_code in (409, 410)
    app.x("UPDATE users SET daily_streak=30 WHERE id=:u", u=aid)
    assert "fidele" in a.get("/api/auth/me").get_json()["badges"]


def test_collaborative_playlist_friends_propose_sounds(duo):
    a, b = duo
    pid = a.post("/api/playlists", json={"name": "Soirée", "tracks": [{"url": "https://www.tiktok.com/@a/video/1", "title": "Un"}]}).get_json()["id"]
    tr = {"url": "https://www.tiktok.com/@b/video/2", "title": "Deux", "author": "B"}
    assert b.post(f"/api/playlists/{pid}/add", json={"track": tr}).status_code == 404       # pas collaborative
    assert b.post(f"/api/playlists/{pid}/collab", json={"on": True}).status_code == 403     # seul le propriétaire décide
    assert a.post(f"/api/playlists/{pid}/collab", json={"on": True}).get_json()["collab"]
    assert b.post(f"/api/playlists/{pid}/add", json={"track": tr}).status_code == 403       # pas encore amis
    befriend(a, b)
    assert b.get(f"/api/playlists/{pid}").get_json()["can_add"]
    assert b.post(f"/api/playlists/{pid}/add", json={"track": {"url": "javascript:x"}}).status_code == 400
    assert b.post(f"/api/playlists/{pid}/add", json={"track": tr}).status_code == 201
    adds = a.get("/api/me/playlist-adds").get_json()["adds"]
    assert [(x["playlist"], x["track"]["title"], x["by"]) for x in adds] == [(pid, "Deux", "bruno")]
    assert b.get("/api/me/playlist-adds").get_json()["adds"] == []                           # rien chez l'ami
    a.post("/api/me/playlist-adds/ack", json={"ids": [adds[0]["id"]]})
    assert a.get("/api/me/playlist-adds").get_json()["adds"] == []


def test_guestbook_wishlist_and_pinned_sound(duo):
    a, b = duo
    assert b.post("/api/users/alice/guestbook", json={"body": "Trop bien ton profil"}).status_code == 201
    gb = a.get("/api/users/alice/guestbook").get_json()
    assert [e["body"] for e in gb["entries"]] == ["Trop bien ton profil"] and gb["entries"][0]["can_delete"]
    assert b.post("/api/users/alice/guestbook", json={"body": ""}).status_code == 400
    a.patch("/api/auth/me", json={"gb_off": True})
    assert b.post("/api/users/alice/guestbook", json={"body": "re"}).status_code == 403
    a.delete("/api/guestbook/" + gb["entries"][0]["id"])
    assert a.get("/api/users/alice/guestbook").get_json()["entries"] == []
    import christmas_shop
    item, pack = next(iter(set(christmas_shop.ITEMS) - set(christmas_shop.EVENT_ITEMS))), next(iter(christmas_shop.PACKS))
    a.patch("/api/auth/me", json={"wish": [item, pack, "faux:objet", item]})
    assert b.get("/api/users/alice").get_json()["wish"] == [item, pack]
    p1, p2 = post(a, 1), post(a, 2)
    a.patch("/api/auth/me", json={"pmusic": p1})
    assert b.get("/api/users/alice").get_json()["posts"][0]["id"] == p1


def test_season_rewards_follow_listening_and_quests(duo, app, monkeypatch):
    import community
    a, b = duo
    monkeypatch.setitem(community.SEASON, "start", "2000-01-03")
    monkeypatch.setitem(community.SEASON, "end", "2999-01-04")
    d = a.get("/api/season").get_json()
    assert d["xp"] == 0 and d["tier"] == 0 and len(d["tiers"]) == 20
    assert a.post("/api/season/claim", json={"tier": 1, "track": "free"}).status_code == 400   # pas atteint
    uid = a.get("/api/auth/me").get_json()["id"]
    app.x("INSERT INTO quest_progress (user_id,week,quest,value) VALUES (:u,'2026-12-14','listen30',230)", u=uid)
    d = a.get("/api/season").get_json()
    assert d["xp"] == 230 and d["tier"] == 2
    before = a.get("/api/auth/me").get_json()["credits"]
    assert a.post("/api/season/claim", json={"tier": 2, "track": "free"}).get_json()["granted"] == 20
    assert a.post("/api/season/claim", json={"tier": 2, "track": "free"}).status_code == 400    # une seule fois
    assert a.post("/api/season/claim", json={"tier": 1, "track": "wave"}).status_code == 403    # réservé à Wave
    assert a.get("/api/auth/me").get_json()["credits"] == before + 20
