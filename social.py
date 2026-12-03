"""Abonnements (suivre), amis, blocage et notifications. Tout est vérifié côté serveur."""
import logging
import secrets
import threading
import time

from flask import jsonify, request
from sqlalchemy.exc import IntegrityError

DDL = (
    """CREATE TABLE IF NOT EXISTS follows (
        follower TEXT NOT NULL, followee TEXT NOT NULL, created TEXT, PRIMARY KEY (follower, followee))""",
    # une ligne par paire, dans le sens de la demande ; state : pending (en attente) ou friends
    """CREATE TABLE IF NOT EXISTS friendships (
        requester TEXT NOT NULL, addressee TEXT NOT NULL, state TEXT NOT NULL, created TEXT,
        PRIMARY KEY (requester, addressee))""",
    """CREATE TABLE IF NOT EXISTS blocks (
        blocker TEXT NOT NULL, blocked TEXT NOT NULL, created TEXT, PRIMARY KEY (blocker, blocked))""",
    """CREATE TABLE IF NOT EXISTS notifications (
        id TEXT PRIMARY KEY, user_id TEXT NOT NULL, kind TEXT NOT NULL, actor TEXT NOT NULL, ref TEXT DEFAULT '',
        created TEXT, seen INTEGER DEFAULT 0)""",
    "CREATE INDEX IF NOT EXISTS ix_follows_followee ON follows (followee)",
    "CREATE INDEX IF NOT EXISTS ix_notif_user ON notifications (user_id, created)",
)
PAGE = 30
# Colonnes lues par user_card / list_badge ; la photo (base64, jusqu'à ~2 Mo) n'est jamais chargée, seulement son existence
CARD = ("u.id,u.username,u.color,u.avatar,u.email,u.premium_until,u.gift_until,u.cosm,u.imgv,"
        "(CASE WHEN COALESCE(u.avatar_img,'')<>'' THEN '1' ELSE '' END) AS avatar_img")
FAN_OUT = 500          # au-delà, les abonnés ne sont pas prévenus un par un de chaque publication


def _now():
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())


def register_social(app, *, q, q1, x, err, require_auth, limited, user_card):
    """user_card(row) → dict public d'un utilisateur (pseudo, avatar, décoration), jamais l'e-mail."""

    def me():
        u, e = require_auth()
        return (u["sub"], None) if not e else (None, e)

    def target(username):
        return q1("SELECT * FROM users WHERE lower(username)=:u", u=str(username or "").lower())

    def blocked_between(a, b):
        return bool(q1("SELECT 1 FROM blocks WHERE (blocker=:a AND blocked=:b) OR (blocker=:b AND blocked=:a)", a=a, b=b))

    def notify(user_id, kind, actor, ref=""):
        prefs = q1("SELECT notif_off FROM users WHERE id=:u", u=user_id)
        if kind in str(getattr(prefs, "notif_off", "") or "").split(","):
            return
        # pas deux fois la même notification encore non lue (suivre / ne plus suivre en boucle)
        if q1("SELECT 1 FROM notifications WHERE user_id=:u AND kind=:k AND actor=:a AND ref=:r AND seen=0",
              u=user_id, k=kind, a=actor, r=ref):
            return
        x("INSERT INTO notifications (id,user_id,kind,actor,ref,created,seen) VALUES (:i,:u,:k,:a,:r,:c,0)",
          i=secrets.token_hex(8), u=user_id, k=kind, a=actor, r=ref, c=_now())

    def relation(viewer, other):
        """Ce que la personne connectée voit sur le profil d'une autre."""
        if not viewer or viewer == other:
            return {}
        f = q1("SELECT requester,state FROM friendships WHERE (requester=:a AND addressee=:b) OR (requester=:b AND addressee=:a)",
               a=viewer, b=other)
        friend = "none" if not f else "friends" if f.state == "friends" else "sent" if f.requester == viewer else "received"
        return {"following": bool(q1("SELECT 1 FROM follows WHERE follower=:a AND followee=:b", a=viewer, b=other)),
                "follows_you": bool(q1("SELECT 1 FROM follows WHERE follower=:b AND followee=:a", a=viewer, b=other)),
                "friend": friend,
                "blocked": bool(q1("SELECT 1 FROM blocks WHERE blocker=:a AND blocked=:b", a=viewer, b=other))}

    def counts(user_id):
        return {"followers": q1("SELECT COUNT(*) AS n FROM follows WHERE followee=:u", u=user_id).n,
                "following": q1("SELECT COUNT(*) AS n FROM follows WHERE follower=:u", u=user_id).n,
                "friends": q1("SELECT COUNT(*) AS n FROM friendships WHERE state='friends' AND (requester=:u OR addressee=:u)",
                              u=user_id).n}

    def reply(uid, t):
        return jsonify(dict(counts(t.id), relation=relation(uid, t.id)))

    @app.post("/api/social/follow/<username>")
    def follow(username):
        uid, e = me()
        if e:
            return e
        t = target(username)
        if not t:
            return err("Utilisateur introuvable", 404)
        if t.id == uid:
            return err("Tu ne peux pas te suivre toi-même")
        if blocked_between(uid, t.id):
            return err("Action impossible avec ce compte", 403)
        if limited("follow:" + uid, 60, 600):
            return err("Trop d'actions d'un coup, patiente un peu", 429)
        try:
            x("INSERT INTO follows (follower,followee,created) VALUES (:a,:b,:c)", a=uid, b=t.id, c=_now())
            notify(t.id, "follow", uid)
        except IntegrityError:
            pass                                          # déjà abonné : rien ne change
        return reply(uid, t)

    @app.delete("/api/social/follow/<username>")
    def unfollow(username):
        uid, e = me()
        if e:
            return e
        t = target(username)
        if not t:
            return err("Utilisateur introuvable", 404)
        x("DELETE FROM follows WHERE follower=:a AND followee=:b", a=uid, b=t.id)
        return reply(uid, t)

    @app.post("/api/social/friends/<username>")
    def friend_add(username):
        """Envoie une demande, ou accepte celle que l'autre personne a déjà envoyée."""
        uid, e = me()
        if e:
            return e
        t = target(username)
        if not t:
            return err("Utilisateur introuvable", 404)
        if t.id == uid:
            return err("Tu ne peux pas t'ajouter toi-même")
        if blocked_between(uid, t.id):
            return err("Action impossible avec ce compte", 403)
        rel = relation(uid, t.id)["friend"]
        if rel == "received":
            x("UPDATE friendships SET state='friends' WHERE requester=:b AND addressee=:a", a=uid, b=t.id)
            notify(t.id, "friend_accept", uid)
        elif rel == "none":
            if (getattr(t, "friend_policy", "") or "") == "nobody":
                return err("Cette personne n'accepte pas de demandes d'amis", 403)
            if limited("friend:" + uid, 20, 3600):
                return err("Trop de demandes d'un coup, patiente un peu", 429)
            try:
                x("INSERT INTO friendships (requester,addressee,state,created) VALUES (:a,:b,'pending',:c)", a=uid, b=t.id, c=_now())
                notify(t.id, "friend_request", uid)
            except IntegrityError:
                pass
        return reply(uid, t)

    @app.delete("/api/social/friends/<username>")
    def friend_remove(username):
        """Annule sa demande, refuse celle reçue, ou retire un ami."""
        uid, e = me()
        if e:
            return e
        t = target(username)
        if not t:
            return err("Utilisateur introuvable", 404)
        x("DELETE FROM friendships WHERE (requester=:a AND addressee=:b) OR (requester=:b AND addressee=:a)", a=uid, b=t.id)
        return reply(uid, t)

    @app.post("/api/social/block/<username>")
    def block(username):
        uid, e = me()
        if e:
            return e
        t = target(username)
        if not t or t.id == uid:
            return err("Utilisateur introuvable", 404)
        try:
            x("INSERT INTO blocks (blocker,blocked,created) VALUES (:a,:b,:c)", a=uid, b=t.id, c=_now())
        except IntegrityError:
            pass
        # bloquer coupe tout lien dans les deux sens
        x("DELETE FROM follows WHERE (follower=:a AND followee=:b) OR (follower=:b AND followee=:a)", a=uid, b=t.id)
        x("DELETE FROM friendships WHERE (requester=:a AND addressee=:b) OR (requester=:b AND addressee=:a)", a=uid, b=t.id)
        return reply(uid, t)

    @app.delete("/api/social/block/<username>")
    def unblock(username):
        uid, e = me()
        if e:
            return e
        t = target(username)
        if not t:
            return err("Utilisateur introuvable", 404)
        x("DELETE FROM blocks WHERE blocker=:a AND blocked=:b", a=uid, b=t.id)
        return reply(uid, t)

    def people(sql, **p):
        try:
            page = max(0, int(request.args.get("page", 0)))
        except ValueError:
            page = 0
        rows = q(sql + " LIMIT :n OFFSET :o", n=PAGE + 1, o=page * PAGE, **p)
        return {"more": len(rows) > PAGE, "users": [user_card(r) for r in rows[:PAGE]]}

    @app.get("/api/social/<username>/followers")
    def followers(username):
        t = target(username)
        if not t:
            return err("Utilisateur introuvable", 404)
        return jsonify(people("SELECT " + CARD + " FROM follows f JOIN users u ON u.id=f.follower WHERE f.followee=:u ORDER BY f.created DESC", u=t.id))

    @app.get("/api/social/<username>/following")
    def following(username):
        t = target(username)
        if not t:
            return err("Utilisateur introuvable", 404)
        return jsonify(people("SELECT " + CARD + " FROM follows f JOIN users u ON u.id=f.followee WHERE f.follower=:u ORDER BY f.created DESC", u=t.id))

    @app.get("/api/social/friends")
    def friends():
        uid, e = me()
        if e:
            return e

        def side(sql):
            return [user_card(r) for r in q(sql + " LIMIT 200", u=uid)]
        return jsonify(
            friends=side("SELECT " + CARD + " FROM friendships f JOIN users u ON u.id = CASE WHEN f.requester=:u THEN f.addressee ELSE f.requester END "
                         "WHERE f.state='friends' AND (f.requester=:u OR f.addressee=:u) ORDER BY u.username"),
            received=side("SELECT " + CARD + " FROM friendships f JOIN users u ON u.id=f.requester WHERE f.addressee=:u AND f.state='pending' ORDER BY f.created DESC"),
            sent=side("SELECT " + CARD + " FROM friendships f JOIN users u ON u.id=f.addressee WHERE f.requester=:u AND f.state='pending' ORDER BY f.created DESC"),
            blocked=side("SELECT " + CARD + " FROM blocks b JOIN users u ON u.id=b.blocked WHERE b.blocker=:u ORDER BY b.created DESC"))

    @app.get("/api/notifications")
    def notifications():
        uid, e = me()
        if e:
            return e
        rows = q("SELECT n.id AS nid, n.kind, n.ref, n.created AS ncreated, n.seen, " + CARD + " FROM notifications n "
                 "JOIN users u ON u.id=n.actor WHERE n.user_id=:u ORDER BY n.created DESC LIMIT 50", u=uid)
        unread = q1("SELECT COUNT(*) AS n FROM notifications WHERE user_id=:u AND seen=0", u=uid).n
        return jsonify(unread=unread, items=[{"id": r.nid, "kind": r.kind, "ref": r.ref, "created": r.ncreated,
                                              "seen": bool(r.seen), "user": user_card(r)} for r in rows])

    @app.post("/api/notifications/read")
    def notifications_read():
        uid, e = me()
        if e:
            return e
        x("UPDATE notifications SET seen=1 WHERE user_id=:u AND seen=0", u=uid)
        return jsonify(ok=True, unread=0)

    def notify_post(author_id, post_id):
        """Prévient les abonnés d'une nouvelle publication (au plus FAN_OUT, les plus récents), en arrière-plan."""
        def run():
            try:
                for r in q("SELECT follower FROM follows WHERE followee=:u ORDER BY created DESC LIMIT :n", u=author_id, n=FAN_OUT):
                    notify(r.follower, "post", author_id, post_id)
            except Exception:
                logging.getLogger("tiksound").exception("Notifications de publication : échec")
        notify_post.thread = threading.Thread(target=run, daemon=True)     # le test l'attend avec .join()
        notify_post.thread.start()

    return {"relation": relation, "counts": counts, "notify_post": notify_post, "blocked_between": blocked_between,
            "notify": notify}
