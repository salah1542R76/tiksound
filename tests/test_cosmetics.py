"""Cosmétiques de profil (bandeau, cadre, badge) et options d'apparence Premium : validation + réservé aux abonnés."""
import time


def set_prem(app, email, until):
    app.x("UPDATE users SET gift_until=:g WHERE email=:e", g=until, e=email)


COS = {"frame": "wave-crete", "pframe": "wave-houle"}


def test_free_account_cannot_set_cosmetics(app, make_client, signup):
    c = make_client(); signup(c, "a@example.com", "alice")
    r = c.patch("/api/auth/me", json={"cos": COS})
    assert r.status_code == 403
    assert c.get("/api/auth/me").get_json()["cos"] == {}


def test_free_account_can_still_clear_cosmetics(app, make_client, signup):
    c = make_client(); signup(c, "a@example.com", "alice")
    assert c.patch("/api/auth/me", json={"cos": {}}).status_code == 200


def test_premium_sets_cosmetics_and_unknown_values_are_dropped(app, make_client, signup):
    c = make_client(); signup(c, "a@example.com", "alice")
    set_prem(app, "a@example.com", app.FOREVER)
    c.patch("/api/auth/me", json={"cos": {"frame": "wave-crete", "pframe": "<b>", "badge": "👑", "x": "y"}})
    assert c.get("/api/auth/me").get_json()["cos"] == {"frame": "wave-crete"}
    c.patch("/api/auth/me", json={"cos": COS})
    assert c.get("/api/auth/me").get_json()["cos"] == COS
    c.patch("/api/auth/me", json={"cos": {"frame": "", "effect": "wave-chill"}})
    assert c.get("/api/auth/me").get_json()["cos"] == {"effect": "wave-chill"}


def test_old_premium_cosmetics_are_gone_and_only_the_wave_set_is_offered(app, make_client, signup):
    c = make_client(); signup(c, "a@example.com", "alice")
    set_prem(app, "a@example.com", app.FOREVER)
    old = {"banner": "galaxie", "frame": "lune", "pframe": "roses", "effect": "aurore", "name": "degrade"}
    for k, v in old.items():                                            # retirés le 3 déc. 2026 : refusés en silence
        assert c.patch("/api/auth/me", json={"cos": {k: v}}).get_json()["cos"] == {}, (k, v)
    assert app.COS_BANNER == ()
    for k, lst in (("frame", app.COS_FRAME), ("pframe", app.COS_PFRAME), ("effect", app.COS_EFFECT), ("name", app.COS_NAME)):
        assert lst and all(v.startswith("wave-") for v in lst)


def test_cosmetics_are_public_only_while_premium(app, make_client, signup):
    c = make_client(); signup(c, "a@example.com", "alice")
    set_prem(app, "a@example.com", app.FOREVER)
    c.patch("/api/auth/me", json={"cos": COS})
    assert make_client().get("/api/users/alice").get_json()["cos"] == COS
    set_prem(app, "a@example.com", int(time.time()) - 10 * 86400)     # abonnement fini (au-delà de la marge)
    assert make_client().get("/api/users/alice").get_json()["cos"] == {}
    assert c.get("/api/auth/me").get_json()["cos"] == {}
    set_prem(app, "a@example.com", app.FOREVER)                         # il revient avec l'abonnement
    assert c.get("/api/auth/me").get_json()["cos"] == COS


def test_new_appearance_options_are_synced_and_checked(app, make_client, signup):
    c = make_client(); signup(c, "a@example.com", "alice")
    c.patch("/api/auth/me", json={"ui": {"trail": "spark", "cur": "def", "amb": "petals", "glow": True}})
    assert c.get("/api/auth/me").get_json()["ui"] == {"trail": "spark", "cur": "def", "amb": "petals", "glow": True}
    c.patch("/api/auth/me", json={"ui": {"trail": "laser", "cur": "<img>", "amb": "pluie"}})
    assert c.get("/api/auth/me").get_json()["ui"] == {}


def test_discord_like_cosmetics_with_free_colours(app, make_client, signup):
    c = make_client(); signup(c, "a@example.com", "alice")
    set_prem(app, "a@example.com", app.FOREVER)
    cos = {"bc1": "#FF0000", "bc2": "#00ff00", "frame": "wave-crete", "fc": "#123abc",
           "effect": "wave-chill", "t1": "#111111", "t2": "#222222", "name": "wave-ecume"}
    c.patch("/api/auth/me", json={"cos": cos})
    got = c.get("/api/auth/me").get_json()["cos"]
    assert got == dict(cos, bc1="#ff0000")
    c.patch("/api/auth/me", json={"cos": {"bc1": "red", "fc": "#12", "effect": "<x>", "name": "gras", "t1": "#abcdef"}})
    assert c.get("/api/auth/me").get_json()["cos"] == {"t1": "#abcdef"}
    for k, lst in (("frame", app.COS_FRAME), ("effect", app.COS_EFFECT), ("name", app.COS_NAME)):
        for v in lst:
            assert c.patch("/api/auth/me", json={"cos": {k: v}}).get_json()["cos"] == {k: v}


def test_free_account_cannot_set_only_colours_either(app, make_client, signup):
    c = make_client(); signup(c, "a@example.com", "alice")
    assert c.patch("/api/auth/me", json={"cos": {"t1": "#abcdef"}}).status_code == 403


def test_cursor_and_trail_colours_are_synced(app, make_client, signup):
    c = make_client(); signup(c, "a@example.com", "alice")
    c.patch("/api/auth/me", json={"ui": {"trc": "#FF00AA", "curc": "#00ffcc"}})
    assert c.get("/api/auth/me").get_json()["ui"] == {"trc": "#ff00aa", "curc": "#00ffcc"}
    c.patch("/api/auth/me", json={"ui": {"trc": "rainbow", "curc": ""}})
    assert c.get("/api/auth/me").get_json()["ui"] == {"trc": "rainbow", "curc": ""}
    c.patch("/api/auth/me", json={"ui": {"trc": "bleu", "curc": "rainbow"}})
    assert c.get("/api/auth/me").get_json()["ui"] == {}


NEW_COS = {"frame": ["wave-crete"], "pframe": ["wave-houle"], "effect": ["wave-chill"], "name": ["wave-ecume"]}


def test_new_premium_decorations_are_accepted_for_premium_only(app, make_client, signup):
    free, prem = make_client(), make_client()
    signup(free, "f@example.com", "gratuit"); signup(prem, "p@example.com", "payeur")
    set_prem(app, "p@example.com", app.FOREVER)
    for kind, values in NEW_COS.items():
        for v in values:
            assert prem.patch("/api/auth/me", json={"cos": {kind: v}}).get_json()["cos"] == {kind: v}, (kind, v)
            assert free.patch("/api/auth/me", json={"cos": {kind: v}}).status_code == 403


def _vip_and_free(app, make_client, signup):
    vip, free = make_client(), make_client()
    signup(vip, "vip@example.com", "vip"); signup(free, "free@example.com", "simple")
    set_prem(app, "vip@example.com", app.FOREVER)
    vip.patch("/api/auth/me", json={"cos": {"frame": "wave-crete", "effect": "wave-chill"}})
    for c, n in ((vip, 1), (free, 2)):
        c.post("/api/playlists", json={"name": f"Liste {n}", "tracks": [{"url": f"https://www.tiktok.com/@a/video/{n}", "title": "Son"}]})
        c.post("/api/posts", json={"url": f"https://www.tiktok.com/@a/video/{n}", "title": "Son"})
    return vip, free


def test_explore_lists_say_who_is_premium_with_their_avatar_decoration(app, make_client, signup):
    _vip_and_free(app, make_client, signup)
    c = make_client()
    feed = c.get("/api/feed").get_json()
    posts = c.get("/api/posts").get_json()["posts"]
    search = c.get("/api/search?q=i").get_json()
    rows = feed["users"] + feed["top"] + feed["recent"] + posts + search["users"] + search["playlists"]
    rows += c.get("/api/users/search?q=i").get_json()["users"]
    by = {}
    for r in rows:
        by.setdefault(r["username"], []).append(r)
    assert all(r["premium"] is True and r["cos"] == {"frame": "wave-crete"} for r in by["vip"])
    assert all(r["premium"] is False and "cos" not in r for r in by["simple"])
    assert "@example.com" not in str(rows)                     # l'e-mail sert au calcul, jamais envoyé


def test_premium_mark_disappears_when_premium_ends(app, make_client, signup):
    _vip_and_free(app, make_client, signup)
    set_prem(app, "vip@example.com", int(time.time()) - 10)
    users = make_client().get("/api/feed").get_json()["users"]
    assert [u["premium"] for u in users if u["username"] == "vip"] == [False]


def test_emoji_badges_are_gone_and_real_badges_are_computed(app, make_client, signup):
    c = make_client(); signup(c, "a@example.com", "alice")
    set_prem(app, "a@example.com", app.FOREVER)
    c.patch("/api/auth/me", json={"cos": {"badge": "🔥"}})
    me = c.get("/api/auth/me").get_json()
    assert me["cos"] == {} and me["badges"] == ["beta", "wave"]         # bêta-testeur pour tous + badge Wave des abonnés
    c.post("/api/posts", json={"url": "https://www.tiktok.com/@a/video/1", "title": "Son"})
    assert make_client().get("/api/users/alice").get_json()["badges"] == ["beta", "wave", "createur"]
    app.x("UPDATE users SET created='2027-06-01 00:00:00' WHERE email='a@example.com'")
    assert "beta" not in c.get("/api/auth/me").get_json()["badges"]    # les comptes créés après la bêta ne l'ont pas


def test_anyone_can_hide_their_badges(app, make_client, signup):
    c = make_client(); signup(c, "a@example.com", "alice")                 # compte gratuit
    c.post("/api/posts", json={"url": "https://www.tiktok.com/@a/video/1", "title": "Son"})
    assert c.patch("/api/auth/me", json={"cos": {"hb": "beta"}}).status_code == 200
    assert make_client().get("/api/users/alice").get_json()["badges"] == ["createur"]   # les autres ne le voient plus
    me = c.get("/api/auth/me").get_json()
    assert me["badges"] == ["beta", "createur"] and me["cos"] == {"hb": "beta"}    # soi-même : tout, pour pouvoir le remettre
    c.patch("/api/auth/me", json={"cos": {"hb": "<script>"}})
    assert c.get("/api/auth/me").get_json()["cos"] == {}


def test_tier_badges_grow_and_follow_the_chosen_order(app, make_client, signup):
    c = make_client(); signup(c, "a@example.com", "alice")
    uid = app.q1("SELECT id FROM users").id
    for i, minutes in enumerate((300, 400)):                               # 700 min d'écoute = 10 h passées : palier 1
        app.x("INSERT INTO quest_progress (user_id, week, quest, value) VALUES (:u,:w,'daymin',:v)", u=uid, w=f"2026-12-0{i + 1}", v=minutes)
    for i in range(10):
        c.post("/api/posts", json={"url": f"https://www.tiktok.com/@a/video/{i}", "title": "Son"})
    me = c.get("/api/auth/me").get_json()
    assert me["badges"] == ["beta", "createur", "ecoute"] and me["tiers"] == {"createur": 2, "ecoute": 1}
    for week in range(30):
        app.x("INSERT INTO quest_claims (user_id, week, quest) VALUES (:u,:w,'listen30')", u=uid, w=f"w{week}")
    assert c.get("/api/auth/me").get_json()["tiers"]["quetes"] == 2
    assert c.patch("/api/auth/me", json={"cos": {"bo": "ecoute,quetes", "hb": "beta"}}).status_code == 200
    pub = make_client().get("/api/users/alice").get_json()
    assert pub["badges"] == ["ecoute", "quetes", "createur"] and "beta" not in pub["tiers"]
    assert c.get("/api/auth/me").get_json()["badges"] == ["ecoute", "quetes", "beta", "createur"]
