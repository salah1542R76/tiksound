"""Abonnements, amis, blocage et notifications : tout vérifié côté serveur."""


def two(make_client, signup):
    a, b = make_client(), make_client()
    signup(a, "a@example.com", "alice"); signup(b, "b@example.com", "bob")
    return a, b


def test_follow_unfollow_counts_and_notification(app, make_client, signup):
    a, b = two(make_client, signup)
    assert a.post("/api/social/follow/alice").status_code == 400            # pas soi-même
    d = a.post("/api/social/follow/BOB").get_json()
    assert d["followers"] == 1 and d["relation"]["following"] is True
    a.post("/api/social/follow/bob")                                         # en double : rien ne change
    a.delete("/api/social/follow/bob"); a.post("/api/social/follow/bob")     # pas de notification en double
    n = b.get("/api/notifications").get_json()
    assert n["unread"] == 1 and n["items"][0]["kind"] == "follow" and n["items"][0]["user"]["username"] == "alice"
    assert "email" not in str(n)
    b.post("/api/notifications/read")
    assert b.get("/api/notifications").get_json()["unread"] == 0
    prof = a.get("/api/users/bob").get_json()
    assert prof["followers"] == 1 and prof["relation"]["following"] is True
    assert [u["username"] for u in a.get("/api/social/bob/followers").get_json()["users"]] == ["alice"]


def test_friend_request_accept_refuse_and_remove(app, make_client, signup):
    a, b = two(make_client, signup)
    assert a.post("/api/social/friends/bob").get_json()["relation"]["friend"] == "sent"
    assert b.get("/api/social/friends").get_json()["received"][0]["username"] == "alice"
    assert b.post("/api/social/friends/alice").get_json()["relation"]["friend"] == "friends"   # accepter
    assert a.get("/api/social/friends").get_json()["friends"][0]["username"] == "bob"
    assert [i["kind"] for i in a.get("/api/notifications").get_json()["items"]] == ["friend_accept"]
    assert a.delete("/api/social/friends/bob").get_json()["relation"]["friend"] == "none"
    a.post("/api/social/friends/bob")
    assert b.delete("/api/social/friends/alice").get_json()["relation"]["friend"] == "none"      # refuser


def test_block_cuts_everything_and_policy(app, make_client, signup):
    a, b = two(make_client, signup)
    a.post("/api/social/follow/bob"); a.post("/api/social/friends/bob")
    assert b.post("/api/social/block/alice").get_json()["relation"]["blocked"] is True
    assert a.post("/api/social/follow/bob").status_code == 403
    assert a.post("/api/social/friends/bob").status_code == 403
    assert b.get("/api/users/alice").get_json()["followers"] == 0
    b.delete("/api/social/block/alice")
    b.patch("/api/auth/me", json={"friend_policy": "nobody"})
    assert a.post("/api/social/friends/bob").status_code == 403


def test_following_feed_and_post_notification(app, make_client, signup):
    a, b = two(make_client, signup)
    a.post("/api/social/follow/bob")
    b.post("/api/posts", json={"url": "https://www.tiktok.com/@b/video/1", "title": "Son de Bob"})
    feed = a.get("/api/posts?following=1").get_json()["posts"]
    assert [p["title"] for p in feed] == ["Son de Bob"]
    app.SOCIAL["notify_post"].thread.join(5)             # prévenus en arrière-plan
    assert "post" in [i["kind"] for i in a.get("/api/notifications").get_json()["items"]]


def test_social_settings_are_sent_back_to_the_settings_screen(app, make_client, signup):
    c = make_client(); signup(c, "a@example.com", "alice")
    me = c.get("/api/auth/me").get_json()
    assert me["friend_policy"] == "everyone" and me["notif_off"] == []
    me = c.patch("/api/auth/me", json={"friend_policy": "nobody", "notif_off": ["post", "follow", "pirate"]}).get_json()
    assert me["friend_policy"] == "nobody" and sorted(me["notif_off"]) == ["follow", "post"]
    assert "friend_policy" not in make_client().get("/api/users/alice").get_json()          # jamais montré aux autres
