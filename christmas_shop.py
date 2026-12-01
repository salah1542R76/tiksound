"""Boutique à crédits (Noël, Sakura, Chaton kawaii) : objets possédés et achat atomique côté serveur."""
import calendar
import os
import re
import secrets
import time

from flask import jsonify, send_from_directory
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
    # Céleste (sorties hebdomadaires, dessins dans packs/<id>.js)
    "frame:lu-croissant": 300, "pframe:lu-nuit": 300, "effect:lu-etoiles": 250, "banner:lu-ciel": 200, "name:lu-astral": 100,
    # Miami (création originale : palmiers, néons, voiture de sport)
    "frame:mn-palmier": 300, "pframe:mn-ocean": 300, "effect:mn-coucher": 250, "banner:mn-skyline": 200, "name:mn-neon": 100,
    "cur:mn-voiture": 150, "trail:mn-neon": 150,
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
    "lunar-dream": ("frame:lu-croissant", "pframe:lu-nuit", "effect:lu-etoiles", "banner:lu-ciel", "name:lu-astral"),
    "miami-nights": ("frame:mn-palmier", "pframe:mn-ocean", "effect:mn-coucher", "banner:mn-skyline", "name:mn-neon",
                     "cur:mn-voiture", "trail:mn-neon"),
}
PACK_PRICES = {"christmas-magic": 500, "frozen-aurora": 500, "sakura-garden": 1100, "kawaii-cat": 1100, "lunar-dream": 500, "miami-nights": 500}
# (id, nom, limitée dans le temps, préfixe des objets) : l'ordre est celui de la boutique
COLLECTIONS = (("noel", "Christmas Collection", True, "xm-"), ("sakura", "Sakura", False, "sk-"),
               ("chaton", "Chaton kawaii", False, "ch-"), ("celeste", "Céleste", False, "lu-"),
               ("miami", "Miami Nights", False, "mn-"))
# Calendrier des sorties : un pack sort un lundi à 00:00 heure de Paris. Date par défaut ici, l'admin peut la changer
# (table pack_releases). Un pack sans date, désactivé ou futur n'apparaît nulle part et ne s'achète pas.
RELEASES = {"christmas-magic": "2026-11-30", "frozen-aurora": "2026-11-30",
            "sakura-garden": "2026-11-30", "kawaii-cat": "2026-11-30", "lunar-dream": "2026-12-07",
            "miami-nights": "2026-12-14"}
# Dessins et libellés des nouveaux packs : packs/<id>.js, servi seulement une fois le pack sorti (jamais avant).
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "packs")
NOW = time.time            # remplacé par une horloge simulée dans les tests
LIMITED = {i for i in ITEMS if i.split(":", 1)[1].startswith("xm-")} | {"christmas-magic", "frozen-aurora"}
XMAS_VALUES = {tuple(item.split(":", 1)) for item in ITEMS}   # tous les objets à crédits (pas seulement Noël)

DDL = (
    """CREATE TABLE IF NOT EXISTS user_items (
        user_id TEXT NOT NULL, item TEXT NOT NULL, created TEXT, PRIMARY KEY (user_id, item))""",
    """CREATE TABLE IF NOT EXISTS credit_tx (
        id TEXT PRIMARY KEY, user_id TEXT NOT NULL, delta INTEGER NOT NULL, reason TEXT, created TEXT)""",
    """CREATE TABLE IF NOT EXISTS pack_releases (
        pack TEXT PRIMARY KEY, day TEXT, disabled INTEGER DEFAULT 0, updated TEXT)""",
)


def is_open(now=None):
    day = time.strftime("%Y-%m-%d", time.gmtime((time.time() if now is None else now) + PARIS_WINTER))
    return START <= day <= END


def monday_ts(day):
    """Horodatage UTC du jour "AAAA-MM-JJ" à 00:00 heure de Paris (heure d'été comprise)."""
    from quests import paris_offset          # import tardif : quests importe ce module
    t = calendar.timegm(time.strptime(day, "%Y-%m-%d"))
    return t - paris_offset(t)


def valid_monday(day):
    try:
        return bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", day or "")) and time.strptime(day, "%Y-%m-%d").tm_wday == 0
    except ValueError:
        return False


def schedule(q):
    """{pack: {"day": "AAAA-MM-JJ" ou None, "disabled": bool}} : la base passe avant les dates du code."""
    out = {p: {"day": RELEASES.get(p), "disabled": False} for p in PACKS}
    for r in q("SELECT pack, day, disabled FROM pack_releases"):
        if r.pack in out:
            out[r.pack] = {"day": r.day or None, "disabled": bool(r.disabled)}
    return out


def live_packs(q, now=None):
    now = NOW() if now is None else now
    return {p for p, s in schedule(q).items() if s["day"] and not s["disabled"] and monday_ts(s["day"]) <= now}


def hidden(live):
    """Objets et packs invisibles : packs pas sortis, leurs pièces, et les objets seuls d'une collection sans pack sorti."""
    out = {p for p in PACKS if p not in live}
    shown = {i for p in live for i in PACKS[p]}
    for item in ITEMS:
        if any(item in v for v in PACKS.values()):
            if item not in shown:
                out.add(item)
            continue
        prefix = item.split(":", 1)[1][:3]
        col = [p for p, v in PACKS.items() if v[0].split(":", 1)[1].startswith(prefix)]
        if col and not set(col) & live:
            out.add(item)
    return out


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


def catalog(q, owned=(), now=None):
    """Ce que la boutique montre : seulement les packs sortis (et ce que la personne possède déjà)."""
    live = live_packs(q, now)
    off = hidden(live) - set(owned)
    themes = {"sk-": "theme:sakura", "ch-": "theme:chaton"}
    def of(prefix):
        return [i for i in ITEMS if (i.split(":", 1)[1].startswith(prefix) or i == themes.get(prefix)) and i not in off]
    cols = [{"id": cid, "name": name, "limited": limited, "items": of(prefix),
             "packs": [k for k, v in PACKS.items() if v[0].split(":", 1)[1].startswith(prefix) and k not in off]}
            for cid, name, limited, prefix in COLLECTIONS]
    return {"open": is_open(now), "start": START, "end": END,
            "items": {k: v for k, v in ITEMS.items() if k not in off},
            "packs": {k: {"price": PACK_PRICES[k], "items": list(v)} for k, v in PACKS.items() if k not in off},
            "collections": [c for c in cols if c["items"] or c["packs"]],
            "assets": sorted(p for p in live if os.path.isfile(os.path.join(ASSETS, p + ".js")))}


def register_christmas_shop(app, *, engine, q, q1, body, err, require_auth, require_admin):
    def state(user_id):
        row = q1("SELECT credits FROM users WHERE id=:u", u=user_id)
        owned = owned_items(q, user_id)
        return dict(catalog(q, owned), credits=int(getattr(row, "credits", 0) or 0), owned=sorted(owned))

    @app.get("/api/shop/christmas")
    def christmas_state():
        u, e = require_auth()
        return jsonify(dict(catalog(q), credits=0, owned=[]) if e else state(u["sub"]))

    @app.get("/packs/<pack>.js")
    def pack_asset(pack):
        if pack not in live_packs(q):                   # pack futur ou désactivé : comme s'il n'existait pas
            return "", 404
        return send_from_directory(ASSETS, pack + ".js", mimetype="text/javascript", max_age=3600)

    @app.post("/api/shop/christmas/buy")
    def christmas_buy():
        u, e = require_auth()
        if e:
            return e
        item = str(body().get("item") or "")
        if item in hidden(live_packs(q)):
            return err("Objet introuvable", 404)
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

    def admin_packs_state():
        live = live_packs(q)
        return {"packs": [{"id": p, "day": s["day"], "disabled": s["disabled"], "live": p in live,
                           "items": len(PACKS[p]), "price": PACK_PRICES[p]} for p, s in schedule(q).items()]}

    @app.get("/api/admin/packs")
    def admin_packs():
        _, e = require_admin()
        return e or jsonify(admin_packs_state())

    @app.post("/api/admin/packs")
    def admin_pack_set():
        """Programmer (un lundi), décaler ou désactiver un pack déclaré dans le code."""
        _, e = require_admin()
        if e:
            return e
        d = body()
        pack = str(d.get("pack") or "")
        if pack not in PACKS:
            return err("Pack introuvable", 404)
        cur = schedule(q)[pack]
        day = cur["day"] if "day" not in d else (str(d.get("day") or "") or None)
        if day is not None and not valid_monday(day):
            return err("Choisis un lundi")
        disabled = cur["disabled"] if "disabled" not in d else bool(d.get("disabled"))
        with engine.begin() as conn:
            conn.execute(text("DELETE FROM pack_releases WHERE pack=:p"), {"p": pack})
            conn.execute(text("INSERT INTO pack_releases (pack, day, disabled, updated) VALUES (:p,:d,:x,:u)"),
                         {"p": pack, "d": day, "x": 1 if disabled else 0, "u": _stamp()})
        return jsonify(admin_packs_state())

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
