"""Wave (l'abonnement) : 1 000 crédits par mois payé ou offert, et cadeaux entre utilisateurs.

Tout est vérifié et fait côté serveur, dans des transactions : débit conditionnel (jamais sous zéro), clés primaires
contre les doubles envois et les doubles attributions, remboursement si un cadeau est refusé ou devenu inutile.
"""
import re
import secrets
import time

from flask import jsonify
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

import christmas_shop as shop
from social import CARD

WAVE_CREDITS = 1000                 # crédits offerts par mois de Wave payé ou offert
PERIOD = 30 * 86400                 # un « mois » de Wave offert = 30 jours
WAVE_MONTHS = (1, 3, 12)            # durées qu'on peut offrir (paiement unique Stripe, jamais d'abonnement récurrent)
CREDIT_GIFT = (50, 2000)            # crédits offerts : minimum et maximum par cadeau
CREDIT_DAY_CAP = 3000               # crédits qu'une personne peut offrir par jour (contre le transfert entre comptes)
MSG_MAX = 200

DDL = (
    """CREATE TABLE IF NOT EXISTS wave_grants (
        user_id TEXT NOT NULL, k TEXT NOT NULL, created TEXT, PRIMARY KEY (user_id, k))""",
    # status : pending (pas encore ouvert), opened, refused (remboursé), void (devenu inutile, remboursé)
    """CREATE TABLE IF NOT EXISTS gifts (
        id TEXT PRIMARY KEY, sender TEXT NOT NULL, recipient TEXT NOT NULL, kind TEXT NOT NULL, ref TEXT DEFAULT '',
        amount INTEGER DEFAULT 0, months INTEGER DEFAULT 0, cost INTEGER DEFAULT 0, message TEXT DEFAULT '',
        status TEXT NOT NULL, thanked INTEGER DEFAULT 0, created TEXT, opened TEXT)""",
    "CREATE INDEX IF NOT EXISTS ix_gifts_recipient ON gifts (recipient, created)",
    "CREATE INDEX IF NOT EXISTS ix_gifts_sender ON gifts (sender, created)",
)


def _stamp():
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())


def clean_message(m):
    return re.sub(r"[\x00-\x1f\x7f]+", " ", str(m or "")).strip()[:MSG_MAX]


def _once(conn, user_id, k):
    """Réserve la clé (user_id, k) ; False si elle existe déjà (attribution déjà faite).
    Pas de point de sauvegarde : avec SQLite, le relâcher pouvait valider la réservation sans les crédits."""
    return conn.execute(text("INSERT INTO wave_grants (user_id, k, created) VALUES (:u,:k,:c) "
                             "ON CONFLICT (user_id, k) DO NOTHING"),
                        {"u": user_id, "k": k, "c": _stamp()}).rowcount == 1


def stripe_grant(conn, user_id, invoice_id):
    """Facture d'abonnement payée : 1 000 crédits, une seule fois par facture (dans la transaction du webhook)."""
    if not _once(conn, user_id, "inv:" + invoice_id):
        return False
    shop.grant(conn, user_id, WAVE_CREDITS, "wave")
    return True


TENURE = (1, 2, 4, 6, 12)            # mois de Wave → palier du badge (couleur), comme les badges d'ancienneté Nitro


def wave_tier(q1, user_id):
    """Palier d'ancienneté 0-5 : chaque mois payé ou offert a laissé une ligne dans wave_grants (facture ou période)."""
    n = int(q1("SELECT COUNT(*) AS n FROM wave_grants WHERE user_id=:u", u=user_id).n or 0)
    return sum(1 for t in TENURE if n >= t)


def add_wave_months(conn, row, months, now=None):
    """Wave offert : prolonge gift_until. Une nouvelle période offerte repart de maintenant pour les crédits mensuels."""
    now = int(time.time() if now is None else now)
    # calcul dans l'UPDATE, à partir de la valeur en base : deux cadeaux ouverts en même temps s'additionnent (accès à vie : inchangé)
    conn.execute(text(
        "UPDATE users SET "
        "wave_anchor=CASE WHEN COALESCE(gift_until,0)>=:life THEN wave_anchor "
        "WHEN COALESCE(gift_until,0)>:n AND COALESCE(wave_anchor,0)>0 THEN wave_anchor ELSE :n END, "
        "gift_until=CASE WHEN COALESCE(gift_until,0)>=:life THEN gift_until "
        "WHEN COALESCE(gift_until,0)>:n THEN gift_until+:d ELSE :n+:d END WHERE id=:u"),
        {"life": 2 ** 40, "n": now, "d": months * PERIOD, "u": row.id})
    return int(conn.execute(text("SELECT gift_until FROM users WHERE id=:u"), {"u": row.id}).fetchone().gift_until)


def register_gifts(app, *, engine, q, q1, body, err, require_auth, limited, user_card, notify, blocked_between,
                   premium_state, paywall_on, wave_price, create_wave_checkout, public_base):

    def stripe_live(row, now):
        return (getattr(row, "plan_status", "") or "") in ("active", "trialing") and int(getattr(row, "premium_until", 0) or 0) > now

    def wave_tick(row, now=None):
        """Wave offert (clé ou cadeau) : verse les crédits des mois commencés pas encore versés. Renvoie la prochaine date."""
        now = int(time.time() if now is None else now)
        ps = premium_state(row, now)
        gu = int(getattr(row, "gift_until", 0) or 0)
        anchor = int(getattr(row, "wave_anchor", 0) or 0)
        # un cadeau fini verse quand même les mois commencés pas encore versés (retour après la fin d'un cadeau de 3 mois)
        if ps["src"] == "admin" or not (ps["premium"] or 0 < anchor < gu):
            return None
        if stripe_live(row, now):                       # abonnement payé : les crédits arrivent avec chaque facture
            return int(row.premium_until or 0) or None
        if anchor and anchor <= now:                    # chemin rapide (appelé à chaque /api/auth/me) : mois en cours déjà versé ?
            cur = (min(now, gu - 1) - anchor) // PERIOD
            if q1("SELECT 1 FROM wave_grants WHERE user_id=:u AND k=:k", u=row.id, k=f"gift:{anchor}:{cur}"):
                nxt = anchor + (cur + 1) * PERIOD
                return nxt if nxt < gu else None
        given, n = 0, 0
        with engine.begin() as conn:
            if not anchor or anchor > now:
                anchor = now
                conn.execute(text("UPDATE users SET wave_anchor=:a WHERE id=:u"), {"a": anchor, "u": row.id})
            while anchor + n * PERIOD <= now and anchor + n * PERIOD < gu and n < 600:   # la fin du cadeau n'ouvre pas un mois
                if _once(conn, row.id, f"gift:{anchor}:{n}"):
                    shop.grant(conn, row.id, WAVE_CREDITS, "wave")
                    given += 1
                n += 1
        if given:
            notify(row.id, "wave_credits", row.id, f"{anchor}:{n}")
        nxt = anchor + n * PERIOD
        return nxt if nxt < gu else None

    def me():
        u, e = require_auth()
        if e:
            return None, e
        return q1("SELECT * FROM users WHERE id=:u", u=u["sub"]), None

    def others(gs, side):
        """Les autres personnes de ces cadeaux, en une seule requête (colonnes de carte, sans photo)."""
        ids = sorted({g.sender if side == "in" else g.recipient for g in gs})
        if not ids:
            return {}
        rows = q("SELECT " + CARD + " FROM users u WHERE u.id IN (" + ",".join(f":i{n}" for n in range(len(ids))) + ")",
                 **{f"i{n}": v for n, v in enumerate(ids)})
        return {r.id: r for r in rows}

    def gift_json(g, side, known=None):
        known = others([g], side) if known is None else known
        other = known.get(g.sender if side == "in" else g.recipient)
        return {"id": g.id, "kind": g.kind, "ref": g.ref, "amount": g.amount, "months": g.months,
                "message": g.message or "", "status": g.status, "thanked": bool(g.thanked), "created": g.created,
                "user": user_card(other) if other else None}

    @app.get("/api/wave")
    def wave_state():
        row, e = me()
        if e:
            return e
        nxt = wave_tick(row)
        row = q1("SELECT * FROM users WHERE id=:u", u=row.id)
        hist = q("SELECT delta, reason, created FROM credit_tx WHERE user_id=:u ORDER BY created DESC LIMIT 30", u=row.id)
        on = paywall_on()
        return jsonify(active=premium_state(row)["premium"], credits=int(row.credits or 0), monthly=WAVE_CREDITS,
                       next_grant=nxt, history=[{"delta": h.delta, "reason": h.reason, "created": h.created} for h in hist],
                       gift_months=list(WAVE_MONTHS) if on else [], price=wave_price() if on else None)

    @app.get("/api/gifts")
    def gifts_list():
        row, e = me()
        if e:
            return e
        wave_tick(row)
        rec = q("SELECT * FROM gifts WHERE recipient=:u ORDER BY CASE WHEN status='pending' THEN 0 ELSE 1 END, created DESC "
                "LIMIT 60", u=row.id)                   # cadeaux en attente d'abord : jamais cachés par 60 cadeaux ouverts
        sent = q("SELECT * FROM gifts WHERE sender=:u ORDER BY created DESC LIMIT 60", u=row.id)
        ri, so = others(rec, "in"), others(sent, "out")
        return jsonify(received=[gift_json(g, "in", ri) for g in rec], sent=[gift_json(g, "out", so) for g in sent],
                       pending=int(q1("SELECT COUNT(*) AS n FROM gifts WHERE recipient=:u AND status='pending'", u=row.id).n or 0))

    def find_recipient(sender, name):
        t = q1("SELECT * FROM users WHERE lower(username)=:n", n=str(name or "").strip().lstrip("@").lower())
        if not t:
            return None, err("Utilisateur introuvable", 404)
        if t.id == sender.id:
            return None, err("Tu ne peux pas t'offrir un cadeau à toi-même")
        if blocked_between(sender.id, t.id):
            return None, err("Impossible d'offrir un cadeau à cette personne", 403)
        return t, None

    @app.post("/api/gifts/send")
    def gift_send():
        row, e = me()
        if e:
            return e
        d = body()
        kind, ref = str(d.get("kind") or ""), str(d.get("ref") or "")
        if kind not in ("item", "pack", "credits"):
            return err("Cadeau invalide")
        if limited("gift:" + row.id, 12, 3600):
            return err("Trop de cadeaux envoyés, réessaie plus tard", 429)
        t, e = find_recipient(row, d.get("to"))
        if e:
            return e
        amount = 0
        if kind == "credits":
            try:
                amount = int(d.get("amount"))
            except (TypeError, ValueError):
                amount = 0
            if not CREDIT_GIFT[0] <= amount <= CREDIT_GIFT[1]:
                return err("Choisis entre 50 et 2000 crédits")         # bornes de CREDIT_GIFT
            ref, cost = "", amount
        else:
            known = ref in shop.PACKS if kind == "pack" else ref in shop.ITEMS
            if not known or ref in shop.hidden(shop.live_packs(q)):
                return err("Objet introuvable", 404)
            if ref in shop.LIMITED and not shop.is_open():
                return err("La collection de Noël n'est plus en vente", 410)
            cost = shop.PACK_PRICES[ref] if kind == "pack" else shop.ITEMS[ref]
        msg = clean_message(d.get("message"))
        gid = "g_" + secrets.token_hex(10)
        with engine.begin() as conn:
            if kind == "credits":
                conn.execute(text("UPDATE users SET credits=credits WHERE id=:u"), {"u": row.id})   # verrou : deux envois ne cumulent pas le plafond
                sent = conn.execute(text("SELECT COALESCE(SUM(amount),0) AS s FROM gifts WHERE sender=:u AND kind='credits' "
                                         "AND created>=:d AND status NOT IN ('refused','void')"),
                                    {"u": row.id, "d": time.strftime("%Y-%m-%d", time.gmtime())}).fetchone().s
                if int(sent or 0) + amount > CREDIT_DAY_CAP:
                    return err("Tu as déjà offert beaucoup de crédits aujourd'hui", 429)
            else:
                rows = conn.execute(text("SELECT item FROM user_items WHERE user_id=:u"), {"u": t.id}).fetchall()
                have = shop._expand(rows)
                if ref in {r.item for r in rows} or ref in have or (kind == "pack" and set(shop.PACKS[ref]) <= have):
                    return err("Cette personne l'a déjà", 409)
                if conn.execute(text("SELECT 1 FROM gifts WHERE recipient=:r AND ref=:f AND status='pending'"),
                                {"r": t.id, "f": ref}).fetchone():
                    return err("Un cadeau identique l'attend déjà", 409)
            # débit conditionnel : deux envois simultanés ne peuvent pas passer sous zéro
            done = conn.execute(text("UPDATE users SET credits=credits-:p WHERE id=:u AND COALESCE(credits,0)>=:p"),
                                {"p": cost, "u": row.id})
            if done.rowcount != 1:
                return err("Pas assez de crédits", 402)
            conn.execute(text("INSERT INTO gifts (id,sender,recipient,kind,ref,amount,months,cost,message,status,thanked,created) "
                              "VALUES (:i,:s,:r,:k,:f,:a,0,:c,:m,'pending',0,:t)"),
                         {"i": gid, "s": row.id, "r": t.id, "k": kind, "f": ref, "a": amount, "c": cost, "m": msg, "t": _stamp()})
            shop._log(conn, row.id, -cost, "cadeau " + (ref or f"{amount} crédits"))
        notify(t.id, "gift", row.id, gid)
        return jsonify(ok=True, id=gid, credits=int(q1("SELECT credits FROM users WHERE id=:u", u=row.id).credits or 0))

    def refund(conn, g, status):
        conn.execute(text("UPDATE gifts SET status=:s, opened=:t WHERE id=:i"), {"s": status, "t": _stamp(), "i": g.id})
        if g.cost:
            shop.grant(conn, g.sender, g.cost, "remboursement cadeau")

    @app.post("/api/gifts/<gid>/open")
    def gift_open(gid):
        row, e = me()
        if e:
            return e
        wave_tick(row)                                  # mois d'un ancien cadeau versés avant qu'un nouveau remplace son départ
        with engine.begin() as conn:
            g = conn.execute(text("SELECT * FROM gifts WHERE id=:i AND recipient=:u"), {"i": gid, "u": row.id}).fetchone()
            if not g:
                return err("Cadeau introuvable", 404)
            if g.status != "pending":
                return jsonify(ok=True, already=True, gift=gift_json(g, "in"))
            took = conn.execute(text("UPDATE gifts SET status='opened', opened=:t WHERE id=:i AND status='pending'"),
                                {"t": _stamp(), "i": gid})
            if took.rowcount != 1:                      # ouvert au même moment sur un autre appareil
                return err("Cadeau déjà ouvert", 409)
            if g.kind == "credits":
                shop.grant(conn, row.id, g.amount, "cadeau reçu")
            elif g.kind == "wave":
                add_wave_months(conn, row, int(g.months or 1))
            else:
                rows = conn.execute(text("SELECT item FROM user_items WHERE user_id=:u"), {"u": row.id}).fetchall()
                if g.ref in {r.item for r in rows} or g.ref in shop._expand(rows):
                    refund(conn, g, "void")             # acheté entre-temps : l'expéditeur récupère ses crédits
                else:
                    conn.execute(text("INSERT INTO user_items (user_id, item, created) VALUES (:u,:i,:c)"),
                                 {"u": row.id, "i": g.ref, "c": _stamp()})
            g = conn.execute(text("SELECT * FROM gifts WHERE id=:i"), {"i": gid}).fetchone()
        return jsonify(ok=True, gift=gift_json(g, "in"))

    @app.post("/api/gifts/<gid>/refuse")
    def gift_refuse(gid):
        row, e = me()
        if e:
            return e
        with engine.begin() as conn:
            g = conn.execute(text("SELECT * FROM gifts WHERE id=:i AND recipient=:u"), {"i": gid, "u": row.id}).fetchone()
            if not g:
                return err("Cadeau introuvable", 404)
            if g.kind == "wave":
                return err("Un cadeau Wave ne peut pas être refusé", 409)
            if conn.execute(text("UPDATE gifts SET status='refused' WHERE id=:i AND status='pending'"), {"i": gid}).rowcount != 1:
                return err("Cadeau déjà ouvert", 409)
            refund(conn, g, "refused")
        return jsonify(ok=True)

    @app.post("/api/gifts/<gid>/thank")
    def gift_thank(gid):
        row, e = me()
        if e:
            return e
        g = q1("SELECT * FROM gifts WHERE id=:i AND recipient=:u", i=gid, u=row.id)
        if not g or g.status != "opened":
            return err("Cadeau introuvable", 404)
        with engine.begin() as conn:
            if conn.execute(text("UPDATE gifts SET thanked=1 WHERE id=:i AND thanked=0"), {"i": gid}).rowcount != 1:
                return jsonify(ok=True, already=True)
        notify(g.sender, "gift_thanks", row.id, gid)
        return jsonify(ok=True)

    @app.post("/api/gifts/wave")
    def gift_wave():
        """Offrir Wave : paiement unique, jamais récurrent. Le cadeau est créé par le webhook une fois payé."""
        row, e = me()
        if e:
            return e
        if not paywall_on():
            return err("L'abonnement n'est pas disponible pour le moment", 503)
        d = body()
        try:
            months = int(d.get("months"))
        except (TypeError, ValueError):
            months = 0
        if months not in WAVE_MONTHS:
            return err("Durée invalide")
        if limited("giftwave:" + row.id, 10, 3600):
            return err("Trop d'essais, réessaie plus tard", 429)
        t, e = find_recipient(row, d.get("to"))
        if e:
            return e
        price = wave_price()
        if not price or not price.get("amount"):
            return err("Le paiement est momentanément indisponible, réessaie dans un instant", 502)
        try:
            secret = create_wave_checkout(row, t, months, int(price["amount"]) * months, price.get("currency") or "eur",
                                          clean_message(d.get("message")), public_base())
        except Exception:
            return err("Le paiement est momentanément indisponible, réessaie dans un instant", 502)
        return jsonify(client_secret=secret)

    def wave_gift_paid(conn, session):
        """Webhook d'un cadeau Wave payé : crée le cadeau, une seule fois par session de paiement."""
        md = session.get("metadata") or {}
        try:
            months = int(md.get("months") or 0)
        except ValueError:
            months = 0
        if session.get("payment_status") != "paid" or months not in WAVE_MONTHS:
            return None
        sender, recipient = str(md.get("sender") or ""), str(md.get("recipient") or "")
        if not conn.execute(text("SELECT 1 FROM users WHERE id=:u"), {"u": recipient}).fetchone():
            return None
        gid = "w_" + str(session.get("id") or "")[-40:]
        try:
            with conn.begin_nested():
                conn.execute(text("INSERT INTO gifts (id,sender,recipient,kind,ref,amount,months,cost,message,status,thanked,created) "
                                  "VALUES (:i,:s,:r,'wave','',0,:m,0,:g,'pending',0,:t)"),
                             {"i": gid, "s": sender, "r": recipient, "m": months, "g": clean_message(md.get("message")),
                              "t": _stamp()})
        except IntegrityError:
            return None
        return (recipient, sender, gid)

    return {"wave_tick": wave_tick, "wave_gift_paid": wave_gift_paid}
