"""Boutique à crédits (Noël, Sakura, Chaton kawaii) : objets possédés et achat atomique côté serveur."""
import calendar
import logging
import os
import re
import secrets
import time

from flask import jsonify, send_from_directory
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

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
    # Packs hebdomadaires (créations originales, dessins dans packs/<id>.js, générés par tools/pack_<id>.py)
    "frame:il-drapeau": 300, "pframe:il-fanions": 300, "effect:il-feux": 250, "banner:il-defile": 200, "name:il-eclat": 100, "cur:il-drapeau": 150, "trail:il-fete": 150,
    "frame:dz-drapeau": 300, "pframe:dz-fanions": 300, "effect:dz-feux": 250, "banner:dz-defile": 200, "name:dz-eclat": 100, "cur:dz-drapeau": 150, "trail:dz-fete": 150,
    "frame:fo-ramure": 300, "pframe:fo-sousbois": 300, "effect:fo-brume": 250, "banner:fo-clairiere": 200, "name:fo-feu": 100, "cur:fo-follet": 150, "trail:fo-lueurs": 150,
    "frame:sa-kabuto": 300, "pframe:sa-oni": 300, "effect:sa-eclair": 250, "banner:sa-encre": 200, "name:sa-lame": 100, "cur:sa-katana": 150, "trail:sa-petales": 150,
    "frame:ma-ailes": 300, "pframe:ma-ruban": 300, "effect:ma-etoile": 250, "banner:ma-nuit": 200, "name:ma-poussiere": 100, "cur:ma-baguette": 150, "trail:ma-eclats": 150,
    "frame:nl-lanterne": 300, "pframe:nl-fete": 300, "effect:nl-veillee": 250, "banner:nl-etang": 200, "name:nl-or": 100, "cur:nl-lanterne": 150, "trail:nl-etincelles": 150,
    "frame:si-couronne": 300, "pframe:si-lagon": 300, "effect:si-dauphins": 250, "banner:si-recif": 200, "name:si-perle": 100, "cur:si-dauphin": 150, "trail:si-bulles": 150,
    "frame:pt-portail": 300, "pframe:pt-champilune": 300, "effect:pt-ouverture": 250, "banner:pt-foret": 200, "name:pt-feerie": 100, "cur:pt-chapeau": 150, "trail:pt-farfadets": 150,
    "frame:rq-machoire": 300, "pframe:rq-dents": 300, "effect:rq-aileron": 250, "banner:rq-abysses": 200, "name:rq-abyssal": 100, "cur:rq-aileron": 150, "trail:rq-bulles": 150,
    "frame:rm-manta": 300, "pframe:rm-maree": 300, "effect:rm-etoile": 250, "banner:rm-nocturne": 200, "name:rm-dore": 100, "cur:rm-manta": 150, "trail:rm-etoiles": 150,
    "frame:au-renard": 300, "pframe:au-sous-bois": 300, "effect:au-rayon": 250, "banner:au-couchant": 200, "name:au-braise": 100, "cur:au-erable": 150, "trail:au-feuilles": 150,
    "frame:gr-laurier": 300, "pframe:gr-temple": 300, "effect:gr-olympe": 250, "banner:gr-acropole": 200, "name:gr-or": 100, "cur:gr-trident": 150, "trail:gr-olivier": 150, "theme:grece": 400,
    "frame:gn-nenuphar": 300, "pframe:gn-mare": 300, "effect:gn-lucioles": 250, "banner:gn-etang": 200, "name:gn-menthe": 100, "cur:gn-grenouille": 150, "trail:gn-lucioles": 150,
    "frame:cr-amethyste": 300, "pframe:cr-geode": 300, "effect:cr-eclat": 250, "banner:cr-grotte": 200, "name:cr-prisme": 100, "cur:cr-cristal": 150, "trail:cr-eclats": 150,
    "frame:sv-coeurs": 300, "pframe:sv-guirlande": 300, "effect:sv-battement": 250, "banner:sv-ville": 200, "name:sv-rose": 100, "cur:sv-fleche": 150, "trail:sv-coeurs": 150,
    "frame:pv-tulipes": 300, "pframe:pv-prairie": 300, "effect:pv-eclosion": 250, "banner:pv-collines": 200, "name:pv-lilas": 100, "cur:pv-tulipe": 150, "trail:pv-petales": 150,
    "frame:ee-soleil": 300, "pframe:ee-plage": 300, "effect:ee-lever": 250, "banner:ee-couchant": 200, "name:ee-corail": 100, "cur:ee-etoile": 150, "trail:ee-reflets": 150,
    "frame:hw-citrouilles": 300, "pframe:hw-veillee": 300, "effect:hw-envol": 250, "banner:hw-lune": 200, "name:hw-lueur": 100, "cur:hw-bonbon": 150, "trail:hw-braises": 150,
    "frame:dj-dragon": 300, "pframe:dj-nuages": 300, "effect:dj-envol": 250, "banner:dj-montagnes": 200, "name:dj-jade": 100, "cur:dj-perle": 150, "trail:dj-ecailles": 150,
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
    "israel": ("frame:il-drapeau", "pframe:il-fanions", "effect:il-feux", "banner:il-defile", "name:il-eclat", "cur:il-drapeau", "trail:il-fete"),
    "algerie": ("frame:dz-drapeau", "pframe:dz-fanions", "effect:dz-feux", "banner:dz-defile", "name:dz-eclat", "cur:dz-drapeau", "trail:dz-fete"),
    "dark-folklore": ("frame:fo-ramure", "pframe:fo-sousbois", "effect:fo-brume", "banner:fo-clairiere", "name:fo-feu", "cur:fo-follet", "trail:fo-lueurs"),
    "ink-steel": ("frame:sa-kabuto", "pframe:sa-oni", "effect:sa-eclair", "banner:sa-encre", "name:sa-lame", "cur:sa-katana", "trail:sa-petales"),
    "starlight-magic": ("frame:ma-ailes", "pframe:ma-ruban", "effect:ma-etoile", "banner:ma-nuit", "name:ma-poussiere", "cur:ma-baguette", "trail:ma-eclats"),
    "lunar-new-year": ("frame:nl-lanterne", "pframe:nl-fete", "effect:nl-veillee", "banner:nl-etang", "name:nl-or", "cur:nl-lanterne", "trail:nl-etincelles"),
    "mermaid-melodies": ("frame:si-couronne", "pframe:si-lagon", "effect:si-dauphins", "banner:si-recif", "name:si-perle", "cur:si-dauphin", "trail:si-bulles"),
    "magic-portals": ("frame:pt-portail", "pframe:pt-champilune", "effect:pt-ouverture", "banner:pt-foret", "name:pt-feerie", "cur:pt-chapeau", "trail:pt-farfadets"),
    "shark-attack": ("frame:rq-machoire", "pframe:rq-dents", "effect:rq-aileron", "banner:rq-abysses", "name:rq-abyssal", "cur:rq-aileron", "trail:rq-bulles"),
    "midnight-mantas": ("frame:rm-manta", "pframe:rm-maree", "effect:rm-etoile", "banner:rm-nocturne", "name:rm-dore", "cur:rm-manta", "trail:rm-etoiles"),
    "autumn-leaves": ("frame:au-renard", "pframe:au-sous-bois", "effect:au-rayon", "banner:au-couchant", "name:au-braise", "cur:au-erable", "trail:au-feuilles"),
    "ancient-greece": ("frame:gr-laurier", "pframe:gr-temple", "effect:gr-olympe", "banner:gr-acropole", "name:gr-or", "cur:gr-trident", "trail:gr-olivier", "theme:grece"),
    "frog-pond": ("frame:gn-nenuphar", "pframe:gn-mare", "effect:gn-lucioles", "banner:gn-etang", "name:gn-menthe", "cur:gn-grenouille", "trail:gn-lucioles"),
    "crystal-cavern": ("frame:cr-amethyste", "pframe:cr-geode", "effect:cr-eclat", "banner:cr-grotte", "name:cr-prisme", "cur:cr-cristal", "trail:cr-eclats"),
    "saint-valentin": ("frame:sv-coeurs", "pframe:sv-guirlande", "effect:sv-battement", "banner:sv-ville", "name:sv-rose", "cur:sv-fleche", "trail:sv-coeurs"),
    "spring-garden": ("frame:pv-tulipes", "pframe:pv-prairie", "effect:pv-eclosion", "banner:pv-collines", "name:pv-lilas", "cur:pv-tulipe", "trail:pv-petales"),
    "summer-beach": ("frame:ee-soleil", "pframe:ee-plage", "effect:ee-lever", "banner:ee-couchant", "name:ee-corail", "cur:ee-etoile", "trail:ee-reflets"),
    "halloween-night": ("frame:hw-citrouilles", "pframe:hw-veillee", "effect:hw-envol", "banner:hw-lune", "name:hw-lueur", "cur:hw-bonbon", "trail:hw-braises"),
    "jade-dragon": ("frame:dj-dragon", "pframe:dj-nuages", "effect:dj-envol", "banner:dj-montagnes", "name:dj-jade", "cur:dj-perle", "trail:dj-ecailles"),
}
# Bandeaux tout faits retirés de la vente (choix du propriétaire, 12/2026) : chacun est remplacé par une carte de profil
# illustrée ("pcard:<même valeur>"). Ceux qui avaient le bandeau (seul ou dans un pack) le gardent et reçoivent la carte.
LEGACY_BANNERS = {}
for _p, _v in list(PACKS.items()):
    _old = [i for i in _v if i.startswith("banner:")]
    if _old:
        LEGACY_BANNERS[_p] = _old[0]
        PACKS[_p] = tuple("pcard:" + i.split(":", 1)[1] if i.startswith("banner:") else i for i in _v)
for _k in [k for k in ITEMS if k.startswith("banner:")]:
    ITEMS["pcard:" + _k.split(":", 1)[1]] = ITEMS.pop(_k)
LEGACY = set(LEGACY_BANNERS.values())
# Événements : objets offerts (jamais vendus) à qui se connecte pendant la période, gardés pour toujours (heure de Paris)
EVENTS = {"nouvel-an-2027": {"name": "Nouvel An 2027", "start": os.environ.get("NY_START", "2026-12-29"), "end": os.environ.get("NY_END", "2027-01-05"),
                             "items": ("name:ev-minuit", "event:ny2027")}}
EVENT_ITEMS = {i for e in EVENTS.values() for i in e["items"]}
ITEMS.update({i: 0 for i in EVENT_ITEMS if not i.startswith("event:")})   # valeurs portables (style du pseudo) ; prix 0 jamais utilisé : pas en vente
MYSTERY_PRICE = 200
PACK_PRICES = {"saint-valentin": 500, "spring-garden": 500, "summer-beach": 500, "halloween-night": 500, "christmas-magic": 500, "frozen-aurora": 500, "sakura-garden": 1100, "kawaii-cat": 1100, "lunar-dream": 500, "miami-nights": 500,
               "israel": 500, "algerie": 500, "dark-folklore": 500, "ink-steel": 500, "starlight-magic": 500, "lunar-new-year": 500, "mermaid-melodies": 500, "magic-portals": 500, "shark-attack": 500, "midnight-mantas": 500, "autumn-leaves": 500, "ancient-greece": 500, "frog-pond": 500, "crystal-cavern": 500, "jade-dragon": 500}
# (id, nom, limitée dans le temps, préfixe des objets) : l'ordre est celui de la boutique
COLLECTIONS = (("noel", "Christmas Collection", True, "xm-"), ("sakura", "Sakura", False, "sk-"),
               ("chaton", "Chaton kawaii", False, "ch-"), ("celeste", "Céleste", False, "lu-"),
               ("miami", "Miami Nights", False, "mn-"),
               ("israel", "Israël", False, "il-"),
               ("algerie", "Algérie", False, "dz-"),
               ("folklore", "Folklore sombre", False, "fo-"),
               ("samourai", "Encre et acier", False, "sa-"),
               ("magie", "Magie étoilée", False, "ma-"),
               ("lunaire", "Nouvel An lunaire", False, "nl-"),
               ("sirenes", "Mélodie des sirènes", False, "si-"),
               ("portails", "Portails et champilunes", False, "pt-"),
               ("requin", "Requin", False, "rq-"),
               ("mantas", "Raies mantas de minuit", False, "rm-"),
               ("automne", "Feuillage d'automne", False, "au-"),
               ("grece", "Grèce antique", False, "gr-"),
               ("mare", "Mare enchantée", False, "gn-"),
               ("cristal", "Grotte de cristal", False, "cr-"),
               ("dragon", "Dragon de jade", False, "dj-"),
               ("valentin", "Saint-Valentin", False, "sv-"),
               ("printemps", "Printemps", False, "pv-"),
               ("ete", "Été", False, "ee-"),
               ("halloween", "Halloween", False, "hw-"))
# Calendrier des sorties : un pack sort un lundi à 00:00 heure de Paris (tous en vente depuis le 30/11/2026, choix du propriétaire). Date par défaut ici, l'admin peut la changer
# (table pack_releases). Un pack sans date, désactivé ou futur n'apparaît nulle part et ne s'achète pas.
# Packs de saison : en vente à partir de leur lundi (3 semaines avant la fête), puis toute l'année ; l'admin peut décaler ou désactiver.
RELEASES = {"saint-valentin": "2027-01-25", "spring-garden": "2027-03-22", "summer-beach": "2027-06-21", "halloween-night": "2027-10-18", "christmas-magic": "2026-11-30", "frozen-aurora": "2026-11-30",
            "sakura-garden": "2026-11-30", "kawaii-cat": "2026-11-30", "lunar-dream": "2026-11-30",
            "miami-nights": "2026-11-30", "israel": "2026-11-30", "algerie": "2026-11-30", "dark-folklore": "2026-11-30", "ink-steel": "2026-11-30", "starlight-magic": "2026-11-30", "lunar-new-year": "2026-11-30", "mermaid-melodies": "2026-11-30", "magic-portals": "2026-11-30", "shark-attack": "2026-11-30", "midnight-mantas": "2026-11-30", "autumn-leaves": "2026-11-30", "ancient-greece": "2026-11-30", "frog-pond": "2026-11-30", "crystal-cavern": "2026-11-30", "jade-dragon": "2026-11-30"}
# Dessins et libellés des nouveaux packs : packs/<id>.js, servi seulement une fois le pack sorti (jamais avant).
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "packs")
NOW = time.time            # remplacé par une horloge simulée dans les tests
LIMITED = {i for i in ITEMS if i.split(":", 1)[1].startswith("xm-")} | {"christmas-magic", "frozen-aurora"}
XMAS_VALUES = {tuple(item.split(":", 1)) for item in set(ITEMS) | LEGACY}   # tous les objets à crédits, anciens bandeaux compris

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


RETIRED = set()                     # packs retirés de la vente mais gardés par leurs acheteurs (aucun en ce moment)


def hidden(live):
    """Objets et packs invisibles : packs pas sortis ou retirés, leurs pièces, et les objets seuls d'une collection sans pack sorti."""
    out = {p for p in PACKS if p not in live or p in RETIRED} | EVENT_ITEMS
    shown = {i for p in live - RETIRED for i in PACKS[p]}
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
        if row.item in LEGACY_BANNERS:                 # pack acheté avant le retrait des bandeaux : il garde le sien
            out.add(LEGACY_BANNERS[row.item])
        if row.item in LEGACY:                         # bandeau acheté seul : la carte qui le remplace est offerte
            out.add("pcard:" + row.item.split(":", 1)[1])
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
    if price is None or item in EVENT_ITEMS:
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


def event_open(ev, now=None):
    day = time.strftime("%Y-%m-%d", time.gmtime((time.time() if now is None else now) + PARIS_WINTER))
    return ev["start"] <= day <= ev["end"]


def claim_event(engine, user_id, eid, now=None):
    ev = EVENTS.get(eid)
    if not ev:
        return "unknown"
    if not event_open(ev, now):
        return "closed"
    with engine.begin() as conn:
        have = {r.item for r in conn.execute(text("SELECT item FROM user_items WHERE user_id=:u"), {"u": user_id}).fetchall()}
        new = [i for i in ev["items"] if i not in have]
        if not new:
            return "owned"
        for i in new:
            conn.execute(text("INSERT INTO user_items (user_id, item, created) VALUES (:u,:i,:c)"), {"u": user_id, "i": i, "c": _stamp()})
    return "ok"


def mystery(engine, q, user_id, now=None):
    """Pack mystère : un objet au hasard parmi ceux en vente que la personne n'a pas, débit et objet dans la même transaction."""
    off = hidden(live_packs(q, now))
    with engine.begin() as conn:
        rows = conn.execute(text("SELECT item FROM user_items WHERE user_id=:u"), {"u": user_id}).fetchall()
        mine = _expand(rows)
        pool = [i for i in ITEMS if i not in off and i not in mine and not (i in LIMITED and not is_open(now)) and not i.startswith("theme:")]
        if not pool:
            return "empty", None
        done = conn.execute(text("UPDATE users SET credits=credits-:p WHERE id=:u AND COALESCE(credits,0)>=:p"), {"p": MYSTERY_PRICE, "u": user_id})
        if done.rowcount != 1:
            return "poor", None
        item = secrets.SystemRandom().choice(pool)
        conn.execute(text("INSERT INTO user_items (user_id, item, created) VALUES (:u,:i,:c)"), {"u": user_id, "i": item, "c": _stamp()})
        _log(conn, user_id, -MYSTERY_PRICE, "pack mystère " + item)
    return "ok", item


# Packs supprimés le 10 déc. 2026 à la demande du propriétaire : plus vendus, plus affichés, plus portables.
# Chaque acheteur récupère une fois les crédits de ce qu'il possédait (prix du pack s'il l'avait en entier, sinon prix de chaque objet).
REMOVED = {
    'retro-future': (500, {'frame:rf-casque': 300, 'pframe:rf-cockpit': 300, 'effect:rf-hyperespace': 250, 'pcard:rf-station': 200, 'name:rf-holo': 100, 'cur:rf-fusee': 150, 'trail:rf-propulsion': 150}),
    'rl-drop': (600, {'frame:rl-import': 300, 'frame:rl-exotique': 300, 'frame:rl-marche-noir': 300, 'pframe:rl-drop': 300, 'effect:rl-ouverture': 250, 'pcard:rl-arene': 200, 'name:rl-exotique': 100, 'cur:rl-caisse': 150, 'trail:rl-etincelles': 150}),
    'neon-chaos': (500, {'frame:nc-glitch': 300, 'pframe:nc-graffiti': 300, 'effect:nc-surtension': 250, 'pcard:nc-ruelle': 200, 'name:nc-acide': 100, 'cur:nc-eclair': 150, 'trail:nc-pixels': 150}),
    'uhq': (500, {'frame:uq-casque': 300, 'pframe:uq-setup': 300, 'effect:uq-allume': 250, 'pcard:uq-bureau': 200, 'name:uq-rgb': 100, 'cur:uq-micro': 150, 'trail:uq-touches': 150}),
    'pole-position': (500, {'frame:po-damier': 300, 'pframe:po-grille': 300, 'effect:po-depart': 250, 'pcard:po-circuit': 200, 'name:po-pole': 100, 'cur:po-monoplace': 150, 'trail:po-vitesse': 150}),
}
REMOVED_IDS = set(REMOVED) | {j for _, its in REMOVED.values() for i in its for j in (i, "banner:" + i.split(":", 1)[1] if i.startswith("pcard:") else i)}


def _in(ids):
    return ",".join(f":i{n}" for n in range(len(ids))), {f"i{n}": v for n, v in enumerate(ids)}


def refund_removed(engine):
    """Rembourse et retire les objets des packs supprimés. Rejouable sans risque : ce qui est remboursé est effacé dans la même transaction."""
    done, ids = [], sorted(REMOVED_IDS)
    marks, params = _in(ids)
    with engine.begin() as conn:
        rows = conn.execute(text(f"SELECT user_id, item FROM user_items WHERE item IN ({marks})"), params).fetchall()
        gifts = conn.execute(text(f"SELECT id, sender, cost FROM gifts WHERE status='pending' AND ref IN ({marks})"), params).fetchall()
    by = {}
    for r in rows:
        by.setdefault(r.user_id, set()).add("pcard:" + r.item.split(":", 1)[1] if r.item.startswith("banner:") else r.item)
    for uid, items in by.items():
        total = 0
        for p, (price, its) in REMOVED.items():
            if p in items:
                total += price
                items -= set(its)
        total += sum(its[i] for _, its in REMOVED.values() for i in items if i in its)
        with engine.begin() as conn:
            gone = conn.execute(text(f"DELETE FROM user_items WHERE user_id=:u AND item IN ({marks})"), dict(params, u=uid)).rowcount
            if gone and total:
                grant(conn, uid, total, "remboursement packs retirés")
        if gone and total:
            done.append((uid, total))
    for g in gifts:                                  # cadeau pas encore ouvert : l'expéditeur récupère ses crédits
        with engine.begin() as conn:
            if conn.execute(text("UPDATE gifts SET status='void', opened=:t WHERE id=:i AND status='pending'"),
                            {"t": _stamp(), "i": g.id}).rowcount == 1 and g.cost:
                grant(conn, g.sender, g.cost, "remboursement cadeau")
    return done

def catalog(q, owned=(), now=None):
    """Ce que la boutique montre : seulement les packs sortis (et ce que la personne possède déjà)."""
    live = live_packs(q, now)
    off = hidden(live) - set(owned)
    kept = {p: list(PACKS[p]) for p in live & RETIRED if any(i in owned for i in PACKS[p])}
    themes = {"sk-": "theme:sakura", "ch-": "theme:chaton", "gr-": "theme:grece"}
    def of(prefix):
        return [i for i in ITEMS if (i.split(":", 1)[1].startswith(prefix) or i == themes.get(prefix)) and i not in off]
    cols = [{"id": cid, "name": name, "limited": limited, "items": of(prefix),
             "packs": [k for k, v in PACKS.items() if v[0].split(":", 1)[1].startswith(prefix) and k not in off]}
            for cid, name, limited, prefix in COLLECTIONS]
    return {"open": is_open(now), "start": START, "end": END,
            "items": {k: v for k, v in ITEMS.items() if k not in off},
            "packs": {k: {"price": PACK_PRICES[k], "items": list(v)} for k, v in PACKS.items() if k not in off},
            "collections": [c for c in cols if c["items"] or c["packs"]],
            "assets": sorted(p for p in live if (p not in off or p in kept) and os.path.isfile(os.path.join(ASSETS, p + ".js"))),
            "kept": kept, "mystery": MYSTERY_PRICE,
            "events": [{"id": k, "name": v["name"], "end": v["end"], "items": [i for i in v["items"] if not i.startswith("event:")],
                        "claimed": all(i in owned for i in v["items"])} for k, v in EVENTS.items() if event_open(v, now)]}   # pack retiré dont la personne a des objets : ses dessins restent chargés (sans le remettre en vente)   # pack retiré : son fichier n'est plus téléchargé par la boutique (sauf pour qui l'a)


def register_christmas_shop(app, *, engine, q, q1, body, err, require_auth, require_admin):
    def state(user_id):
        row = q1("SELECT credits FROM users WHERE id=:u", u=user_id)
        owned = owned_items(q, user_id)
        return dict(catalog(q, owned), credits=int(getattr(row, "credits", 0) or 0), owned=sorted(owned))

    @app.get("/api/shop/christmas")
    def christmas_state():
        u, e = require_auth()
        return jsonify(dict(catalog(q), credits=0, owned=[]) if e else state(u["sub"]))

    @app.post("/api/shop/christmas/mystery")
    def christmas_mystery():
        u, e = require_auth()
        if e:
            return e
        try:
            result, item = mystery(engine, q, u["sub"])
        except IntegrityError:
            return err("Réessaie dans un instant", 409)
        if result == "empty":
            return err("Tu as déjà tous les objets en vente !", 409)
        if result == "poor":
            return err("Pas assez de crédits", 402)
        return jsonify(dict(state(u["sub"]), won=item))

    @app.post("/api/events/claim")
    def event_claim():
        u, e = require_auth()
        if e:
            return e
        result = claim_event(engine, u["sub"], str(body().get("event") or ""))
        if result == "unknown":
            return err("Événement introuvable", 404)
        if result == "closed":
            return err("Cet événement est terminé", 410)
        if result == "owned":
            return err("Déjà récupéré", 409)
        return jsonify(state(u["sub"]))

    @app.get("/packs/<pack>.js")
    def pack_asset(pack):
        if pack not in live_packs(q):                   # pack futur ou désactivé : comme s'il n'existait pas
            return "", 404
        return send_from_directory(ASSETS, pack + ".js", mimetype="text/javascript", max_age=3600)

    @app.get("/packs/<pack>/<name>")
    def pack_image(pack, name):
        """Images d'un pack (rendus 3D en WebP, packs/<id>/…) : seulement après sa sortie, seulement des images."""
        if pack not in live_packs(q) or not re.fullmatch(r"[a-z0-9-]{1,40}\.(webp|png|avif)", name):
            return "", 404
        return send_from_directory(os.path.join(ASSETS, pack), name, max_age=7 * 86400, mimetype="image/" + name.rsplit(".", 1)[1])   # Windows ne connaît pas toujours .webp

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
        except IntegrityError:                             # course perdue sur la clé primaire : rien n'a été débité
            result = "owned"
        except Exception:
            logging.getLogger("tiksound").exception("Achat boutique : échec")
            return err("Achat impossible pour le moment, réessaie dans un instant", 500)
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
