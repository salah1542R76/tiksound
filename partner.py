"""Partenariat RL Drop : chaque nouvel abonné Wave reçoit un code (5 € de caisse sur RL Drop), un seul par compte.

L'admin crée les codes par lots (Profil → admin) et les transmet au partenaire ; ils ne sont jamais dans le dépôt.
Le code est donné au premier paiement d'un abonnement (facture Stripe « subscription_create »), dans la
transaction du webhook. user_id UNIQUE : jamais deux codes pour un compte, même si deux factures arrivent ensemble.
"""
import secrets
import time

from flask import jsonify
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

ALPHABET = "23456789ABCDEFGHJKMNPQRSTUVWXYZ"     # sans 0 O 1 I L : pas de confusion en recopiant
MAX_BATCH = 5000

DDL = ("""CREATE TABLE IF NOT EXISTS partner_codes (
    code TEXT PRIMARY KEY, batch TEXT, user_id TEXT UNIQUE, given TEXT)""",
       # abonnés arrivés quand le stock était vide : servis dès que l'admin crée de nouveaux codes
       """CREATE TABLE IF NOT EXISTS partner_pending (user_id TEXT PRIMARY KEY, created TEXT)""")


def new_code():
    return "TWRL-" + "-".join("".join(secrets.choice(ALPHABET) for _ in range(4)) for _ in range(2))


def give(conn, user_id):
    """Donne un code libre au compte (dans la transaction appelante). Renvoie le code, ou None si le stock est vide."""
    have = conn.execute(text("SELECT code FROM partner_codes WHERE user_id=:u"), {"u": user_id}).first()
    if have:
        return have.code
    for _ in range(5):                                  # deux paiements au même instant : on retente un autre code
        row = conn.execute(text("SELECT code FROM partner_codes WHERE user_id IS NULL ORDER BY batch, code LIMIT 1")).first()
        if not row:                                     # stock vide : promesse gardée, tenue au prochain lot
            conn.execute(text("INSERT INTO partner_pending (user_id, created) VALUES (:u,:c) ON CONFLICT (user_id) DO NOTHING"),
                         {"u": user_id, "c": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())})
            return None
        try:
            with conn.begin_nested():
                n = conn.execute(text("UPDATE partner_codes SET user_id=:u, given=:g WHERE code=:c AND user_id IS NULL"),
                                 {"u": user_id, "g": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), "c": row.code}).rowcount
            if n == 1:
                return row.code
        except IntegrityError:                          # ce compte vient d'en recevoir un par ailleurs
            have = conn.execute(text("SELECT code FROM partner_codes WHERE user_id=:u"), {"u": user_id}).first()
            return have.code if have else None
    return None


def code_of(q1, user_id):
    row = q1("SELECT code FROM partner_codes WHERE user_id=:u", u=user_id)
    return row.code if row else None


def register_partner(app, *, engine, q, body, err, require_admin):

    def state():
        rows = q("SELECT code, user_id FROM partner_codes ORDER BY batch, code")
        given = sum(1 for r in rows if r.user_id)
        return {"free": len(rows) - given, "given": given, "codes": [r.code for r in rows]}

    @app.get("/api/admin/partner")
    def partner_state():
        _, e = require_admin()
        return e or jsonify(state())

    @app.post("/api/admin/partner")
    def partner_create():
        _, e = require_admin()
        if e:
            return e
        try:
            count = int(body().get("count"))
        except (TypeError, ValueError):
            count = 0
        if not 1 <= count <= MAX_BATCH:
            return err("Nombre de codes invalide")
        batch, made = time.strftime("%Y%m%d%H%M%S", time.gmtime()), set()
        while len(made) < count:
            made.add(new_code())
        with engine.begin() as conn:
            taken = {r.code for r in conn.execute(text("SELECT code FROM partner_codes"))}
            made -= taken                                   # quasi impossible (31^8 codes), mais jamais de doublon
            for c in made:
                conn.execute(text("INSERT INTO partner_codes (code, batch) VALUES (:c, :b)"), {"c": c, "b": batch})
            for p in conn.execute(text("SELECT user_id FROM partner_pending ORDER BY created, user_id")).fetchall():
                if not give(conn, p.user_id):           # plus de stock : les suivants attendent le lot d'après
                    break
                conn.execute(text("DELETE FROM partner_pending WHERE user_id=:u"), {"u": p.user_id})
        return jsonify(codes=sorted(made), **{k: v for k, v in state().items() if k != "codes"})
