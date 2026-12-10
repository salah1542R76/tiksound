"""Vie de la communauté : commentaires et réactions sur les sons publiés, mentions, messages privés entre amis,
statut « écoute en ce moment », écoute ensemble (salons), classement de la semaine, bonus de connexion et parrainage.
Tout est vérifié côté serveur ; jamais d'e-mail renvoyé."""
import json
import os
import re
import secrets
import threading
import time

from flask import jsonify, request
from sqlalchemy import text

DDL = (
    """CREATE TABLE IF NOT EXISTS post_comments (
        id TEXT PRIMARY KEY, post_id TEXT NOT NULL, user_id TEXT NOT NULL, body TEXT NOT NULL, created TEXT)""",
    "CREATE INDEX IF NOT EXISTS ix_comments_post ON post_comments (post_id, created)",
    """CREATE TABLE IF NOT EXISTS post_reactions (
        post_id TEXT NOT NULL, user_id TEXT NOT NULL, emoji TEXT NOT NULL, created TEXT, PRIMARY KEY (post_id, user_id, emoji))""",
    # saison : paliers récupérés (piste gratuite « free » ou piste Wave « wave »)
    """CREATE TABLE IF NOT EXISTS season_claims (
        user_id TEXT NOT NULL, season TEXT NOT NULL, tier INTEGER NOT NULL, track TEXT NOT NULL, created TEXT,
        PRIMARY KEY (user_id, season, tier, track))""",
    # livre d'or du profil (100 mots au plus par profil, les plus anciens partent)
    """CREATE TABLE IF NOT EXISTS guestbook (
        id TEXT PRIMARY KEY, owner TEXT NOT NULL, author TEXT NOT NULL, body TEXT NOT NULL, created TEXT)""",
    "CREATE INDEX IF NOT EXISTS ix_gb_owner ON guestbook (owner, created)",
    # playlist collaborative : une ligne = les amis du propriétaire peuvent proposer des sons
    "CREATE TABLE IF NOT EXISTS playlist_collab (playlist_id TEXT PRIMARY KEY, owner TEXT NOT NULL)",
    # sons proposés, en attente que l'appli du propriétaire les range dans sa playlist (sinon sa synchro les écraserait)
    """CREATE TABLE IF NOT EXISTS playlist_adds (
        id TEXT PRIMARY KEY, playlist_id TEXT NOT NULL, owner TEXT NOT NULL, user_id TEXT NOT NULL, track TEXT NOT NULL, created TEXT)""",
    "CREATE INDEX IF NOT EXISTS ix_pladds_owner ON playlist_adds (owner)",
)
# colonnes ajoutées à users (migration additive faite par server.init_db)
USER_COLS = [("wish", "TEXT DEFAULT ''"), ("gb_off", "INTEGER DEFAULT 0"), ("np", "TEXT DEFAULT ''"), ("np_at", "BIGINT DEFAULT 0"), ("np_off", "INTEGER DEFAULT 0"), ("lb_off", "INTEGER DEFAULT 0"),
             ("daily_last", "TEXT DEFAULT ''"), ("daily_streak", "INTEGER DEFAULT 0"),
             ("ref_by", "TEXT DEFAULT ''"), ("ref_paid", "INTEGER DEFAULT 0"), ("pmusic", "TEXT DEFAULT ''")]
EMOJIS = ("🔥", "😍", "😂", "😮", "😢", "👏")
MENTION_RE = re.compile(r"(?<![\w@])@([A-Za-z0-9_.\-]{2,30})")
NP_TTL = 600                 # « écoute en ce moment » oublié après 10 min sans nouvelle
ROOM_TTL = 2 * 3600          # salon fermé après 2 h sans activité de l'hôte
# Saison : 8 semaines, 20 paliers de 100 points. Points = minutes d'écoute comptées pour les quêtes + 30 par quête récupérée
# (rien de nouveau n'est enregistré). Récompenses en crédits : piste gratuite pour tous, piste Wave en plus pour les abonnés.
SEASON = {"id": os.environ.get("SEASON_ID", "hiver-2027"), "name": os.environ.get("SEASON_NAME", "Saison Hiver"),
          "start": os.environ.get("SEASON_START", "2026-12-14"), "end": os.environ.get("SEASON_END", "2027-02-08")}
SEASON_TIERS, SEASON_STEP = 20, 100
SEASON_FREE = lambda n: 50 if n % 5 == 0 else 20
SEASON_WAVE = lambda n: 400 if n == SEASON_TIERS else 100 if n % 5 == 0 else 40

REF_BONUS, REF_MAX, REF_MINUTES = 200, 20, 30


def _now():
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())


def clean_text(v, n):
    v = re.sub(r"[\u0000-\u0008\u000b-\u001f\u007f]", "", str(v or ""))
    v = re.sub(r"\n{3,}", "\n\n", v).strip()
    return v[:n]


def clean_track(t, ok_url):
    """Son joint à un message ou joué dans un salon : seulement des adresses sûres, rien d'autre."""
    if not isinstance(t, dict):
        return None
    url = str(t.get("url") or "")[:500]
    if not ok_url(url):
        return None
    out = {"url": url, "title": clean_text(t.get("title"), 200), "author": clean_text(t.get("author"), 200)}
    cover = str(t.get("cover") or "")[:500]
    if cover.startswith("https://"):
        out["cover"] = cover
    remote = str(t.get("remote") or "")[:500]
    if remote.startswith("https://") or remote.startswith("/api/media/audio/"):
        out["remote"] = remote
    try:
        out["duration"] = max(0, min(36000, int(t.get("duration") or 0)))
    except (TypeError, ValueError):
        out["duration"] = 0
    return out


def register_community(app, *, engine, q, q1, x, err, require_auth, current_user, limited, user_card, card_cols,
                       notify, blocked_between, ok_url, grant, paris_day, week_bounds, premium_of=lambda uid: False):
    def me():
        u, e = require_auth()
        return (u["sub"], None) if not e else (None, e)

    def user_by_name(name):
        return q1("SELECT * FROM users WHERE lower(username)=:u", u=str(name or "").lower())

    # ── Commentaires, réactions, mentions ────────────────────────────────────
    def extras(post_ids, uid):
        """Pour une liste de sons publiés : nombre de commentaires, réactions par émoji et celles de la personne."""
        ids = [i for i in post_ids if i][:200]
        out = {i: {"comments": 0, "reactions": {}, "reacted": []} for i in ids}
        if not ids:
            return out
        marks = ",".join(f":p{n}" for n in range(len(ids)))
        params = {f"p{n}": v for n, v in enumerate(ids)}
        for r in q(f"SELECT post_id, COUNT(*) AS n FROM post_comments WHERE post_id IN ({marks}) GROUP BY post_id", **params):
            out[r.post_id]["comments"] = int(r.n)
        for r in q(f"SELECT post_id, emoji, COUNT(*) AS n FROM post_reactions WHERE post_id IN ({marks}) GROUP BY post_id, emoji", **params):
            out[r.post_id]["reactions"][r.emoji] = int(r.n)
        if uid:
            for r in q(f"SELECT post_id, emoji FROM post_reactions WHERE user_id=:u AND post_id IN ({marks})", u=uid, **params):
                out[r.post_id]["reacted"].append(r.emoji)
        return out

    def mention(body, actor, post_id, skip):
        done = set()
        for name in MENTION_RE.findall(body)[:5]:
            t = user_by_name(name)
            if t and t.id != actor and t.id not in skip and t.id not in done and not blocked_between(actor, t.id):
                done.add(t.id)
                notify(t.id, "mention", actor, post_id)

    def comment_json(r, uid, owner):
        return {"id": r.cid, "body": r.body, "created": r.ccreated, "user": user_card(r),
                "mine": r.id == uid, "can_delete": bool(uid and (r.id == uid or owner == uid))}

    @app.get("/api/posts/<pid>/comments")
    def comments(pid):
        post = q1("SELECT id,user_id FROM posts WHERE id=:i", i=pid)
        if not post:
            return err("Publication introuvable", 404)
        cu = current_user()
        uid = cu["sub"] if cu else None
        rows = q("SELECT c.id AS cid, c.body, c.created AS ccreated, " + card_cols + " FROM post_comments c JOIN users u ON u.id=c.user_id "
                 "WHERE c.post_id=:p ORDER BY c.created ASC, c.id ASC LIMIT 300", p=pid)
        if uid:
            rows = [r for r in rows if r.id == uid or not blocked_between(uid, r.id)]
        return jsonify(comments=[comment_json(r, uid, post.user_id) for r in rows])

    @app.post("/api/posts/<pid>/comments")
    def comment_add(pid):
        uid, e = me()
        if e:
            return e
        if limited("comment:" + uid, 8, 60):
            return err("Trop de commentaires d'un coup, patiente un peu", 429)
        post = q1("SELECT id,user_id FROM posts WHERE id=:i", i=pid)
        if not post:
            return err("Publication introuvable", 404)
        if blocked_between(uid, post.user_id):
            return err("Tu ne peux pas commenter ce son", 403)
        body = clean_text((request.get_json(silent=True) or {}).get("body"), 500)
        if not body:
            return err("Écris un commentaire")
        cid = secrets.token_hex(8)
        x("INSERT INTO post_comments (id,post_id,user_id,body,created) VALUES (:i,:p,:u,:b,:c)", i=cid, p=pid, u=uid, b=body, c=_now())
        if post.user_id != uid:
            notify(post.user_id, "comment", uid, pid)
        mention(body, uid, pid, {post.user_id} if post.user_id != uid else set())
        r = q1("SELECT c.id AS cid, c.body, c.created AS ccreated, " + card_cols + " FROM post_comments c JOIN users u ON u.id=c.user_id WHERE c.id=:i", i=cid)
        return jsonify(comment=comment_json(r, uid, post.user_id)), 201

    @app.delete("/api/comments/<cid>")
    def comment_del(cid):
        uid, e = me()
        if e:
            return e
        c = q1("SELECT c.id, c.user_id, p.user_id AS owner FROM post_comments c JOIN posts p ON p.id=c.post_id WHERE c.id=:i", i=cid)
        if not c:
            return err("Commentaire introuvable", 404)
        if uid not in (c.user_id, c.owner):
            return err("Ce n'est pas ton commentaire", 403)
        x("DELETE FROM post_comments WHERE id=:i", i=cid)
        return jsonify(ok=True)

    @app.post("/api/posts/<pid>/react")
    def react(pid):
        uid, e = me()
        if e:
            return e
        if limited("react:" + uid, 40, 60):
            return err("Trop d'actions, patiente un peu", 429)
        emoji = str((request.get_json(silent=True) or {}).get("e") or "")
        if emoji not in EMOJIS:
            return err("Réaction inconnue")
        post = q1("SELECT id,user_id FROM posts WHERE id=:i", i=pid)
        if not post:
            return err("Publication introuvable", 404)
        if blocked_between(uid, post.user_id):
            return err("Tu ne peux pas réagir à ce son", 403)
        if q1("SELECT 1 FROM post_reactions WHERE post_id=:p AND user_id=:u AND emoji=:e", p=pid, u=uid, e=emoji):
            x("DELETE FROM post_reactions WHERE post_id=:p AND user_id=:u AND emoji=:e", p=pid, u=uid, e=emoji)
        else:
            try:
                x("INSERT INTO post_reactions (post_id,user_id,emoji,created) VALUES (:p,:u,:e,:c)", p=pid, u=uid, e=emoji, c=_now())
            except Exception:
                pass
        return jsonify(extras([pid], uid)[pid])

    # ── « Écoute en ce moment » ─────────────────────────────────────────────
    def np_of(row):
        if getattr(row, "np_off", 0) or not getattr(row, "np", "") or time.time() - (getattr(row, "np_at", 0) or 0) > NP_TTL:
            return None
        try:
            return json.loads(row.np)
        except ValueError:
            return None

    @app.post("/api/presence")
    def presence():
        uid, e = me()
        if e:
            return e
        if limited("np:" + uid, 8, 60):
            return jsonify(ok=False)
        d = request.get_json(silent=True) or {}
        tr = clean_track(d.get("track"), ok_url) if d.get("playing") else None
        if tr:
            tr = {k: tr[k] for k in ("title", "author", "cover", "url") if k in tr}
        x("UPDATE users SET np=:n, np_at=:t WHERE id=:u", n=json.dumps(tr, ensure_ascii=False) if tr else "", t=int(time.time()), u=uid)
        return jsonify(ok=True)

    # ── Écoute ensemble : salons en mémoire (un seul processus serveur) ─────
    # shortcut: salons perdus au redémarrage du serveur et liés à 1 processus ; passer en base si Gunicorn a plusieurs processus
    ROOMS = {}
    RLOCK = threading.Lock()

    def room_gc():
        now = time.time()
        for code in [c for c, r in ROOMS.items() if now - r["updated"] > ROOM_TTL]:
            ROOMS.pop(code, None)

    def room_json(code, r, uid):
        now = time.time()
        cards = []
        for m in [m for m, seen in r["members"].items() if now - seen < 30][:50]:
            u = q1("SELECT " + card_cols + " FROM users u WHERE u.id=:i", i=m)
            if u:
                cards.append(user_card(u))
        pos = r["pos"] + (now - r["ts"]) * r.get("rate", 1) if r["playing"] else r["pos"]
        return {"code": code, "host": r["host"] == uid, "host_name": r["host_name"], "track": r["track"], "pos": round(pos, 2),
                "playing": r["playing"], "members": cards, "v": r["v"]}

    @app.post("/api/rooms")
    def room_create():
        uid, e = me()
        if e:
            return e
        if limited("room:" + uid, 10, 3600):
            return err("Trop de salons créés, patiente un peu", 429)
        host = q1("SELECT username FROM users WHERE id=:i", i=uid)
        with RLOCK:
            room_gc()
            for c in [c for c, r in ROOMS.items() if r["host"] == uid]:
                ROOMS.pop(c, None)
            code = "".join(secrets.choice("ABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(6))
            ROOMS[code] = {"host": uid, "host_name": host.username if host else "", "track": None, "pos": 0, "playing": False,
                           "ts": time.time(), "updated": time.time(), "members": {uid: time.time()}, "v": 0, "rate": 1}
            return jsonify(room_json(code, ROOMS[code], uid)), 201

    @app.get("/api/rooms/<code>")
    def room_get(code):
        uid, e = me()
        if e:
            return e
        code = str(code).upper()
        with RLOCK:
            room_gc()
            r = ROOMS.get(code)
            if not r:
                return err("Ce salon est fermé", 404)
            if uid not in r["members"] and len(r["members"]) >= 50:
                return err("Ce salon est plein", 403)
            r["members"][uid] = time.time()
            return jsonify(room_json(code, r, uid))

    @app.post("/api/rooms/<code>")
    def room_set(code):
        uid, e = me()
        if e:
            return e
        code = str(code).upper()
        d = request.get_json(silent=True) or {}
        with RLOCK:
            r = ROOMS.get(code)
            if not r:
                return err("Ce salon est fermé", 404)
            if r["host"] != uid:
                return err("Seul l'hôte choisit la musique", 403)
            if "track" in d:
                r["track"] = clean_track(d.get("track"), ok_url)
            try:
                r["pos"] = max(0.0, min(36000.0, float(d.get("pos") or 0)))
                r["rate"] = max(.5, min(2.0, float(d.get("rate") or 1)))
            except (TypeError, ValueError):
                r["pos"] = 0.0
            r["playing"] = bool(d.get("playing")) and bool(r["track"])
            r["ts"] = r["updated"] = time.time()
            r["members"][uid] = time.time()
            r["v"] += 1
            return jsonify(room_json(code, r, uid))

    @app.delete("/api/rooms/<code>")
    def room_close(code):
        uid, e = me()
        if e:
            return e
        code = str(code).upper()
        with RLOCK:
            r = ROOMS.get(code)
            if r and r["host"] == uid:
                ROOMS.pop(code, None)
            elif r:
                r["members"].pop(uid, None)
        return jsonify(ok=True)

    # ── Livre d'or du profil ───────────────────────────────────────────────
    GB_MAX = 100

    @app.get("/api/users/<username>/guestbook")
    def guestbook(username):
        t = user_by_name(username)
        if not t:
            return err("Utilisateur introuvable", 404)
        cu = current_user()
        uid = cu["sub"] if cu else None
        rows = q(f"SELECT g.id AS gid,g.author,g.body,g.created AS gcreated,{card_cols} FROM guestbook g JOIN users u ON u.id=g.author "
                 "WHERE g.owner=:o ORDER BY g.created DESC, g.id DESC LIMIT 50", o=t.id)
        rows = [r for r in rows if not uid or r.author == uid or not blocked_between(uid, r.author)]
        return jsonify(off=bool(getattr(t, "gb_off", 0)), entries=[{"id": r.gid, "body": r.body, "created": r.gcreated, "user": user_card(r),
                                                                    "mine": r.author == uid, "can_delete": bool(uid and uid in (r.author, t.id))} for r in rows])

    @app.post("/api/users/<username>/guestbook")
    def guestbook_add(username):
        uid, e = me()
        if e:
            return e
        t = user_by_name(username)
        if not t:
            return err("Utilisateur introuvable", 404)
        if getattr(t, "gb_off", 0) and t.id != uid:
            return err("Ce livre d'or est fermé", 403)
        if blocked_between(uid, t.id):
            return err("Tu ne peux pas écrire sur ce profil", 403)
        if limited("gb:" + uid, 5, 600):
            return err("Trop de mots d'un coup, patiente un peu", 429)
        body = clean_text((request.get_json(silent=True) or {}).get("body"), 200)
        if not body:
            return err("Écris un petit mot")
        gid = secrets.token_hex(8)
        x("INSERT INTO guestbook (id,owner,author,body,created) VALUES (:i,:o,:a,:b,:c)", i=gid, o=t.id, a=uid, b=body, c=_now())
        old = q("SELECT id FROM guestbook WHERE owner=:o ORDER BY created DESC, id DESC LIMIT 1000 OFFSET :n", o=t.id, n=GB_MAX)
        for r in old:
            x("DELETE FROM guestbook WHERE id=:i", i=r.id)
        if t.id != uid:
            notify(t.id, "guestbook", uid, gid)
        return jsonify(ok=True, id=gid), 201

    @app.delete("/api/guestbook/<gid>")
    def guestbook_del(gid):
        uid, e = me()
        if e:
            return e
        r = q1("SELECT owner, author FROM guestbook WHERE id=:i", i=gid)
        if not r:
            return err("Mot introuvable", 404)
        if uid not in (r.owner, r.author):
            return err("Interdit", 403)
        x("DELETE FROM guestbook WHERE id=:i", i=gid)
        return jsonify(ok=True)

    # ── Playlists collaboratives (amis du propriétaire) ────────────────────
    def friends(a, b):
        return bool(q1("SELECT 1 FROM friendships WHERE state='friends' AND ((requester=:a AND addressee=:b) OR (requester=:b AND addressee=:a))",
                       a=a, b=b))

    def collab_of(pid, uid):
        row = q1("SELECT owner FROM playlist_collab WHERE playlist_id=:p", p=pid)
        can = bool(row and uid and uid != row.owner and friends(uid, row.owner) and not blocked_between(uid, row.owner))
        return {"collab": bool(row), "can_add": can}

    @app.post("/api/playlists/<pid>/collab")
    def collab_set(pid):
        uid, e = me()
        if e:
            return e
        pl = q1("SELECT user_id FROM public_playlists WHERE id=:p", p=pid)
        if not pl:
            return err("Playlist introuvable", 404)
        if pl.user_id != uid:
            return err("Interdit", 403)
        on = bool((request.get_json(silent=True) or {}).get("on"))
        x("DELETE FROM playlist_collab WHERE playlist_id=:p", p=pid)
        if on:
            x("INSERT INTO playlist_collab (playlist_id, owner) VALUES (:p, :o)", p=pid, o=uid)
        return jsonify(collab=on)

    @app.post("/api/playlists/<pid>/add")
    def collab_add(pid):
        uid, e = me()
        if e:
            return e
        row = q1("SELECT owner FROM playlist_collab WHERE playlist_id=:p", p=pid)
        if not row or not q1("SELECT 1 FROM public_playlists WHERE id=:p", p=pid):
            return err("Cette playlist n'est pas collaborative", 404)
        if not collab_of(pid, uid)["can_add"]:
            return err("Seuls les amis de la personne peuvent ajouter des sons", 403)
        if limited("pladd:" + uid, 30, 3600):
            return err("Trop d'ajouts d'un coup, patiente un peu", 429)
        tr = clean_track((request.get_json(silent=True) or {}).get("track"), ok_url)
        if not tr:
            return err("Son invalide")
        if int(q1("SELECT COUNT(*) AS n FROM playlist_adds WHERE playlist_id=:p", p=pid).n or 0) >= 100:
            return err("Trop de sons en attente pour cette playlist, réessaie plus tard", 429)
        x("INSERT INTO playlist_adds (id,playlist_id,owner,user_id,track,created) VALUES (:i,:p,:o,:u,:t,:c)",
          i=secrets.token_hex(8), p=pid, o=row.owner, u=uid, t=json.dumps(tr), c=_now())
        notify(row.owner, "pl_add", uid, pid)
        return jsonify(ok=True), 201

    @app.get("/api/me/playlist-adds")
    def collab_pending():
        uid, e = me()
        if e:
            return e
        rows = q("SELECT a.id,a.playlist_id,a.track,u.username FROM playlist_adds a JOIN users u ON u.id=a.user_id "
                 "WHERE a.owner=:o ORDER BY a.created ASC LIMIT 200", o=uid)
        return jsonify(adds=[{"id": r.id, "playlist": r.playlist_id, "track": json.loads(r.track), "by": r.username} for r in rows])

    @app.post("/api/me/playlist-adds/ack")
    def collab_ack():
        uid, e = me()
        if e:
            return e
        ids = [str(i)[:32] for i in ((request.get_json(silent=True) or {}).get("ids") or [])][:200]
        for i in ids:
            x("DELETE FROM playlist_adds WHERE id=:i AND owner=:o", i=i, o=uid)
        return jsonify(ok=True)

    # ── Saison (barre de récompenses) ──────────────────────────────────────
    def season_xp(uid):
        s, e = SEASON["start"], SEASON["end"]
        mins = q1("SELECT COALESCE(SUM(value),0) AS n FROM quest_progress WHERE user_id=:u AND quest='listen30' AND week>=:s AND week<:e",
                  u=uid, s=s, e=e).n
        quests = q1("SELECT COUNT(*) AS n FROM quest_claims WHERE user_id=:u AND week>=:s AND week<:e", u=uid, s=s, e=e).n
        return int(mins or 0) + 30 * int(quests or 0)

    def season_open():
        return SEASON["start"] <= paris_day(time.time()) < SEASON["end"]

    @app.get("/api/season")
    def season():
        uid, e = me()
        if e:
            return e
        xp = season_xp(uid)
        got = {(r.tier, r.track) for r in q("SELECT tier, track FROM season_claims WHERE user_id=:u AND season=:s", u=uid, s=SEASON["id"])}
        return jsonify(**SEASON, open=season_open(), xp=xp, step=SEASON_STEP, tier=min(SEASON_TIERS, xp // SEASON_STEP), wave=premium_of(uid),
                       tiers=[{"n": n, "free": SEASON_FREE(n), "wave": SEASON_WAVE(n), "got_free": (n, "free") in got, "got_wave": (n, "wave") in got}
                              for n in range(1, SEASON_TIERS + 1)])

    @app.post("/api/season/claim")
    def season_claim():
        uid, e = me()
        if e:
            return e
        d = request.get_json(silent=True) or {}
        track = d.get("track")
        try:
            n = int(d.get("tier"))
        except (TypeError, ValueError):
            return err("Palier inconnu")
        if track not in ("free", "wave") or not 1 <= n <= SEASON_TIERS:
            return err("Palier inconnu")
        if not season_open():
            return err("La saison est terminée")
        if season_xp(uid) < n * SEASON_STEP:
            return err("Palier pas encore atteint")
        if track == "wave" and not premium_of(uid):
            return err("Cette récompense est réservée à Wave", 403)
        amount = SEASON_FREE(n) if track == "free" else SEASON_WAVE(n)
        with engine.begin() as conn:
            took = conn.execute(text("INSERT INTO season_claims (user_id,season,tier,track,created) SELECT :u,:s,:n,:t,:c "
                                     "WHERE NOT EXISTS (SELECT 1 FROM season_claims WHERE user_id=:u AND season=:s AND tier=:n AND track=:t)"),
                                {"u": uid, "s": SEASON["id"], "n": n, "t": track, "c": _now()}).rowcount
            if not took:
                return err("Déjà récupéré")
            grant(conn, uid, amount, "saison")
        return jsonify(ok=True, granted=amount)

    # ── Classement de la semaine (minutes d'écoute comptées pour les quêtes) ─
    @app.get("/api/leaderboard")
    def leaderboard():
        week, _, reset = week_bounds()
        rows = q("SELECT p.value, " + card_cols + " FROM quest_progress p JOIN users u ON u.id=p.user_id "
                 "WHERE p.week=:w AND p.quest='listen30' AND p.value>0 AND COALESCE(u.lb_off,0)=0 ORDER BY p.value DESC, u.username ASC LIMIT 20", w=week)
        top = [dict(user_card(r), minutes=int(r.value)) for r in rows]
        cu = current_user()
        mine = None
        if cu:
            v = q1("SELECT value FROM quest_progress WHERE user_id=:u AND week=:w AND quest='listen30'", u=cu["sub"], w=week)
            mv = int(v.value) if v else 0
            rank = int(q1("SELECT COUNT(*) AS n FROM quest_progress p JOIN users u ON u.id=p.user_id WHERE p.week=:w AND p.quest='listen30' "
                          "AND p.value>:v AND COALESCE(u.lb_off,0)=0", w=week, v=mv).n) + 1
            hidden = q1("SELECT lb_off FROM users WHERE id=:u", u=cu["sub"])
            mine = {"minutes": mv, "rank": rank if mv else None, "hidden": bool(hidden and hidden.lb_off)}
        return jsonify(top=top, me=mine, reset=reset)

    # ── Bonus de connexion du jour, série de jours, parrainage ──────────────
    def daily_amount(streak):
        return 10 + min(streak, 7) * 5 + (100 if streak % 7 == 0 else 0)

    def referral_tick(uid):
        """Quand la personne parrainée a écouté REF_MINUTES minutes, les deux reçoivent REF_BONUS crédits (une fois ; parrain : REF_MAX fois au plus)."""
        row = q1("SELECT ref_by, ref_paid FROM users WHERE id=:u", u=uid)
        if not row or not row.ref_by or row.ref_paid:
            return None
        total = q1("SELECT COALESCE(SUM(value),0) AS n FROM quest_progress WHERE user_id=:u AND quest='listen30'", u=uid).n or 0
        if int(total) < REF_MINUTES:
            return None
        paid = int(q1("SELECT COUNT(*) AS n FROM users WHERE ref_by=:r AND ref_paid=1", r=row.ref_by).n or 0)
        with engine.begin() as conn:
            if conn.execute(text("UPDATE users SET ref_paid=1 WHERE id=:u AND COALESCE(ref_paid,0)=0 AND COALESCE(ref_by,'')<>''"), {"u": uid}).rowcount != 1:
                return None
            grant(conn, uid, REF_BONUS, "parrainage")
            if paid < REF_MAX:
                grant(conn, row.ref_by, REF_BONUS, "parrainage")
        notify(uid, "referral", row.ref_by, str(REF_BONUS))
        if paid < REF_MAX:
            notify(row.ref_by, "referral", uid, str(REF_BONUS))
        return REF_BONUS

    @app.post("/api/daily")
    def daily():
        uid, e = me()
        if e:
            return e
        today, yesterday = paris_day(time.time()), paris_day(time.time() - 86400)
        ref = referral_tick(uid)
        row = q1("SELECT daily_last, daily_streak FROM users WHERE id=:u", u=uid)
        if not row:
            return err("Compte introuvable", 404)
        if row.daily_last == today:
            return jsonify(granted=0, streak=int(row.daily_streak or 0), next=daily_amount(int(row.daily_streak or 0) + 1), referral=ref)
        streak = int(row.daily_streak or 0) + 1 if row.daily_last == yesterday else 1
        amount = daily_amount(streak)
        with engine.begin() as conn:
            took = conn.execute(text("UPDATE users SET daily_last=:t, daily_streak=:s WHERE id=:u AND COALESCE(daily_last,'')<>:t"),
                                {"t": today, "s": streak, "u": uid}).rowcount
            if took != 1:
                return jsonify(granted=0, streak=streak, next=daily_amount(streak + 1), referral=ref)
            grant(conn, uid, amount, "bonus du jour")
        return jsonify(granted=amount, streak=streak, bonus=streak % 7 == 0, next=daily_amount(streak + 1), referral=ref)

    @app.get("/api/referral")
    def referral_info():
        uid, e = me()
        if e:
            return e
        n = int(q1("SELECT COUNT(*) AS n FROM users WHERE ref_by=:r AND ref_paid=1", r=uid).n or 0)
        pending = int(q1("SELECT COUNT(*) AS n FROM users WHERE ref_by=:r AND COALESCE(ref_paid,0)=0", r=uid).n or 0)
        return jsonify(done=n, pending=pending, bonus=REF_BONUS, max=REF_MAX, minutes=REF_MINUTES)

    return {"extras": extras, "np_of": np_of, "referral_tick": referral_tick, "rooms": ROOMS, "collab_of": collab_of}
