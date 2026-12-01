"""Boutique à crédits (Noël, Sakura, Chaton kawaii) : objets possédés et achat atomique côté serveur."""
import os
import secrets
import time

from flask import jsonify
from sqlalchemy import text

# Dates de la collection (incluses, heure de Paris) : réglables sur Render sans toucher au code.
START = os.environ.get("XMAS_START", "2026-12-01")
END = os.environ.get("XMAS_END", "2027-01-07")
PARIS_WINTER = 3600   # shortcut: Paris = UTC+1 en décembre-janvier ; passer à zoneinfo si la collection sort de l'hiver

# Objet = "emplacement:valeur" ; la valeur va directement dans les cosmétiques du profil (cosm).
ITEMS = {
    "frame:xm-bonnet": 250, "pframe:xm-guirlande": 250, "effect:xm-flocons": 200, "banner:xm-magic": 150, "name:xm-sucre": 100,
    "frame:xm-givre": 250, "pframe:xm-frimas": 250, "effect:xm-aurore": 200, "banner:xm-aurora": 150, "name:xm-givre": 100,
    "frame:xm-renne": 250, "frame:xm-houx": 250,
    "cur:xm-sapin": 150, "trail:xm-ampoules": 150, "cur:xm-flocon": 150, "trail:xm-flocons": 150, "cur:xm-sucre": 150,
    # Sakura (toute l'année)
    "frame:sk-branche": 300, "frame:sk-couronne": 300, "pframe:sk-cerisier": 300, "effect:sk-petales": 250,
    "banner:sk-jardin": 200, "name:sk-rose": 100, "cur:sk-fleur": 150, "trail:sk-petales": 150, "theme:sakura": 400,
    # Chaton kawaii (toute l'année)
    "frame:ch-oreilles": 300, "frame:ch-patounes": 300, "pframe:ch-chat": 300, "effect:ch-coeurs": 250,
    "banner:ch-nuages": 200, "name:ch-bonbon": 100, "cur:ch-patte": 150, "trail:ch-coeurs": 150, "theme:chaton": 400,
}
PACKS = {
    "christmas-magic": ("frame:xm-bonnet", "pframe:xm-guirlande", "effect:xm-flocons", "banner:xm-magic", "name:xm-sucre",
                        "cur:xm-sapin", "trail:xm-ampoules"),
    "frozen-aurora": ("frame:xm-givre", "pframe:xm-frimas", "effect:xm-aurore", "banner:xm-aurora", "name:xm-givre",
                      "cur:xm-flocon", "trail:xm-flocons"),
    "sakura-garden": ("frame:sk-branche", "pframe:sk-cerisier", "effect:sk-petales", "banner:sk-jardin",
                      "cur:sk-fleur", "trail:sk-petales", "theme:sakura"),
    "kawaii-cat": ("frame:ch-oreilles", "pframe:ch-chat", "effect:ch-coeurs", "banner:ch-nuages",
                   "cur:ch-patte", "trail:ch-coeurs", "theme:chaton"),
}
PACK_PRICES = {"christmas-magic": 500, "frozen-aurora": 500, "sakura-garden": 1100, "kawaii-cat": 1100}
# (id, nom, limitée dans le temps, préfixe des objets) : l'ordre est celui de la boutique
COLLECTIONS = (("noel", "Christmas Collection", True, "xm-"), ("sakura", "Sakura", False, "sk-"),
               ("chaton", "Chaton kawaii", False, "ch-"))
LIMITED = {i for i in ITEMS if i.split(":", 1)[1].startswith("xm-")} | {"christmas-magic", "frozen-aurora"}
XMAS_VALUES = {tuple(item.split(":", 1)) for item in ITEMS}   # tous les objets à crédits (pas seulement Noël)

DDL = (
    """CREATE TABLE IF NOT EXISTS user_items (
        user_id TEXT NOT NULL, item TEXT NOT NULL, created TEXT, PRIMARY KEY (user_id, item))""",
    """CREATE TABLE IF NOT EXISTS credit_tx (
        id TEXT PRIMARY KEY, user_id TEXT NOT NULL, delta INTEGER NOT NULL, reason TEXT, created TEXT)""",
)


def is_open(now=None):
    day = time.strftime("%Y-%m-%d", time.gmtime((time.time() if now is None else now) + PARIS_WINTER))
    return START <= day <= END


def _expand(rows):
    out = set()
    for row in rows:
        out.update(PACKS.get(row.item, (row.item,)))
    return out


def owned_items(q, user_id):
    """Objets possédés, packs développés en leurs pièces."""
    return _expand(q("SELECT item FROM user_items WHERE user_id=:u", u=user_id))


def owned_values(q, user_id):
    return {tuple(item.split(":", 1)) for item in owned_items(q, user_id)}


def _stamp():
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())


def _log(conn, user_id, delta, reason):
    conn.execute(text("INSERT INTO credit_tx (id, user_id, delta, reason, created) VALUES (:i,:u,:d,:r,:c)"),
                 {"i": secrets.token_hex(8), "u": user_id, "d": delta, "r": reason[:60], "c": _stamp()})


def grant(conn, user_id, delta, reason):
    """Ajoute (ou retire) des crédits et garde la trace. À appeler dans une transaction."""
    conn.execute(text("UPDATE users SET credits=COALESCE(credits,0)+:d WHERE id=:u"), {"d": delta, "u": user_id})
    _log(conn, user_id, delta, reason)


def buy(engine, user_id, item):
    """Achat tout-ou-rien : pas déjà possédé, solde suffisant, débit et objet dans la même transaction."""
    price = PACK_PRICES.get(item) or ITEMS.get(item)
    if price is None:
        return "unknown"
    with engine.begin() as conn:
        rows = conn.execute(text("SELECT item FROM user_items WHERE user_id=:u"), {"u": user_id}).fetchall()
        if item in {row.item for row in rows} or (item in ITEMS and item in _expand(rows)):
            return "owned"
        # le débit conditionnel empêche deux achats simultanés de passer sous zéro
        done = conn.execute(text("UPDATE users SET credits=credits-:p WHERE id=:u AND COALESCE(credits,0)>=:p"),
                            {"p": price, "u": user_id})
        if done.rowcount != 1:
            return "poor"
        conn.execute(text("INSERT INTO user_items (user_id, item, created) VALUES (:u,:i,:c)"),
                     {"u": user_id, "i": item, "c": _stamp()})       # clé primaire : un double achat annule tout
        _log(conn, user_id, -price, "achat " + item)
    return "ok"


def catalog():
    themes = {"sk-": "theme:sakura", "ch-": "theme:chaton"}
    def of(prefix):
        return [i for i in ITEMS if i.split(":", 1)[1].startswith(prefix) or i == themes.get(prefix)]
    return {"open": is_open(), "start": START, "end": END, "items": ITEMS,
            "packs": {k: {"price": PACK_PRICES[k], "items": list(v)} for k, v in PACKS.items()},
            "collections": [{"id": cid, "name": name, "limited": limited, "items": of(prefix),
                             "packs": [k for k, v in PACKS.items() if v[0].split(":", 1)[1].startswith(prefix)]}
                            for cid, name, limited, prefix in COLLECTIONS]}


def register_christmas_shop(app, *, engine, q, q1, body, err, require_auth, require_admin):
    def state(user_id):
        row = q1("SELECT credits FROM users WHERE id=:u", u=user_id)
        return dict(catalog(), credits=int(getattr(row, "credits", 0) or 0), owned=sorted(owned_items(q, user_id)))

    @app.get("/api/shop/christmas")
    def christmas_state():
        u, e = require_auth()
        return jsonify(dict(catalog(), credits=0, owned=[]) if e else state(u["sub"]))

    @app.post("/api/shop/christmas/buy")
    def christmas_buy():
        u, e = require_auth()
        if e:
            return e
        item = str(body().get("item") or "")
        if item in LIMITED and not is_open():
            return err("La collection de Noël n'est plus en vente", 410)
        try:
            result = buy(engine, u["sub"], item)
        except Exception:                                  # course perdue sur la clé primaire : rien n'a été débité
            result = "owned"
        if result == "unknown":
            return err("Objet introuvable", 404)
        if result == "owned":
            return err("Tu as déjà cet objet", 409)
        if result == "poor":
            return err("Pas assez de crédits", 402)
        return jsonify(state(u["sub"]))

    @app.post("/api/admin/credits")
    def admin_credits():
        _, e = require_admin()
        if e:
            return e
        d = body()
        target = q1("SELECT id FROM users WHERE lower(email)=:m OR lower(username)=:m",
                    m=str(d.get("user") or "").strip().lower())
        try:
            amount = int(d.get("amount"))
        except (TypeError, ValueError):
            amount = 0
        if not target or not amount or abs(amount) > 100000:
            return err("Utilisateur ou montant invalide")
        with engine.begin() as conn:
            grant(conn, target.id, amount, "admin")
        return jsonify(ok=True, credits=int(q1("SELECT credits FROM users WHERE id=:u", u=target.id).credits or 0))
