"""Quêtes de la semaine : 7 quêtes, 100 crédits chacune, remise à zéro le lundi 00:00 (heure de Paris).

Tout est compté côté serveur. L'écoute arrive par battements (/api/quests/beat) : une minute au plus toutes les 50 s,
120 minutes comptées par jour au plus. Le reste se lit dans la base (j'aime, publications, playlists publiques)."""
import calendar
import hashlib
import time

from flask import jsonify
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from christmas_shop import grant

REWARD = 100
BEAT_GAP, DAY_CAP = 50, 120
# id → (objectif, phrase affichée) ; l'ordre est celui de l'écran
QUESTS = {
    "listen30": (30, "Écoute 30 minutes de musique"),
    "tracks10": (10, "Écoute 10 sons différents"),
    "days3": (3, "Écoute de la musique 3 jours différents"),
    "fx10": (10, "Écoute 10 minutes avec un effet (Bass boost, Slowed…)"),
    "likes3": (3, "Aime 3 sons publiés dans Explorer"),
    "publish1": (1, "Publie un son"),
    "playlist1": (1, "Partage ou mets à jour une playlist publique"),
    "listen60": (60, "Écoute 1 heure de musique"),
    "tracks25": (25, "Écoute 25 sons différents"),
    "days5": (5, "Écoute de la musique 5 jours différents"),
}
BIG = {"listen60": 150, "tracks25": 150, "days5": 150}     # quêtes plus longues : plus de crédits
SHARED = {"listen60": "listen30", "tracks25": "tracks10", "days5": "days3"}   # même compteur, objectif plus haut
DDL = (
    """CREATE TABLE IF NOT EXISTS quest_progress (
        user_id TEXT NOT NULL, week TEXT NOT NULL, quest TEXT NOT NULL, value INTEGER DEFAULT 0,
        PRIMARY KEY (user_id, week, quest))""",
    """CREATE TABLE IF NOT EXISTS quest_marks (
        user_id TEXT NOT NULL, week TEXT NOT NULL, kind TEXT NOT NULL, mark TEXT NOT NULL,
        PRIMARY KEY (user_id, week, kind, mark))""",
    """CREATE TABLE IF NOT EXISTS quest_claims (
        user_id TEXT NOT NULL, week TEXT NOT NULL, quest TEXT NOT NULL, created TEXT,
        PRIMARY KEY (user_id, week, quest))""",
)


def _last_sunday(year, month):
    last = calendar.monthrange(year, month)[1]
    return last - (calendar.weekday(year, month, last) + 1) % 7


def paris_offset(ts):
    """Heure d'été européenne : +2 h du dernier dimanche de mars au dernier dimanche d'octobre (1 h UTC), sinon +1 h."""
    year = time.gmtime(ts).tm_year
    start = calendar.timegm((year, 3, _last_sunday(year, 3), 1, 0, 0))
    end = calendar.timegm((year, 10, _last_sunday(year, 10), 1, 0, 0))
    return 7200 if start <= ts < end else 3600


def paris_day(ts):
    return time.strftime("%Y-%m-%d", time.gmtime(ts + paris_offset(ts)))


def week_bounds(now=None):
    """(lundi "AAAA-MM-JJ", début de semaine en UTC "AAAA-MM-JJ HH:MM:SS", horodatage de la prochaine remise à zéro)."""
    now = time.time() if now is None else now
    local = now + paris_offset(now)
    tm = time.gmtime(local)
    monday_local = calendar.timegm((tm.tm_year, tm.tm_mon, tm.tm_mday, 0, 0, 0)) - tm.tm_wday * 86400
    start_utc = monday_local - paris_offset(monday_local - 3600)
    nxt_local = monday_local + 7 * 86400
    nxt_utc = nxt_local - paris_offset(nxt_local - 3600)
    return (time.strftime("%Y-%m-%d", time.gmtime(monday_local)),
            time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(start_utc)), nxt_utc)


def _value(conn, uid, week, quest):
    row = conn.execute(text("SELECT value FROM quest_progress WHERE user_id=:u AND week=:w AND quest=:q"),
                       {"u": uid, "w": week, "q": quest}).fetchone()
    return int(row.value) if row else 0


def _bump(conn, uid, week, quest, delta=1, value=None):
    new = _value(conn, uid, week, quest) + delta if value is None else value
    done = conn.execute(text("UPDATE quest_progress SET value=:v WHERE user_id=:u AND week=:w AND quest=:q"),
                        {"v": new, "u": uid, "w": week, "q": quest})
    if done.rowcount == 0:
        conn.execute(text("INSERT INTO quest_progress (user_id, week, quest, value) VALUES (:u,:w,:q,:v)"),
                     {"u": uid, "w": week, "q": quest, "v": new})


def _mark(conn, uid, week, kind, mark):
    """Vrai si la marque est nouvelle (son distinct, jour distinct)."""
    if conn.execute(text("SELECT 1 FROM quest_marks WHERE user_id=:u AND week=:w AND kind=:k AND mark=:m"),
                    {"u": uid, "w": week, "k": kind, "m": mark}).fetchone():
        return False
    conn.execute(text("INSERT INTO quest_marks (user_id, week, kind, mark) VALUES (:u,:w,:k,:m)"),
                 {"u": uid, "w": week, "k": kind, "m": mark})
    return True


def beat(engine, uid, url, fx, now=None):
    """Un battement d'écoute. Faux s'il arrive trop tôt ou si le plafond du jour est atteint."""
    now = time.time() if now is None else now
    week, _, _ = week_bounds(now)
    day = paris_day(now)
    try:                                     # première ligne : un doublon simultané n'est pas une erreur
        with engine.begin() as conn:
            if not conn.execute(text("SELECT 1 FROM quest_progress WHERE user_id=:u AND week='-' AND quest='beat'"), {"u": uid}).fetchone():
                conn.execute(text("INSERT INTO quest_progress (user_id, week, quest, value) VALUES (:u,'-','beat',0)"), {"u": uid})
    except IntegrityError:
        pass
    with engine.begin() as conn:
        # l'écart de BEAT_GAP et le plafond du jour sont réservés atomiquement : la ligne « beat » verrouille cette personne
        took = conn.execute(text("UPDATE quest_progress SET value=:n WHERE user_id=:u AND week='-' AND quest='beat' AND value<=:l"),
                            {"n": int(now), "u": uid, "l": now - BEAT_GAP})
        if took.rowcount != 1 or _value(conn, uid, day, "daymin") >= DAY_CAP:
            return False
        _bump(conn, uid, day, "daymin")
        _bump(conn, uid, week, "listen30")
        if fx:
            _bump(conn, uid, week, "fx10")
        if url and _mark(conn, uid, week, "track", hashlib.sha1(url.encode()).hexdigest()[:16]):
            _bump(conn, uid, week, "tracks10")
        if _mark(conn, uid, week, "day", day):
            _bump(conn, uid, week, "days3")
    return True


def progress(engine, uid, now=None):
    week, start, reset = week_bounds(now)
    with engine.connect() as conn:
        def count(sql):
            return int(conn.execute(text(sql), {"u": uid, "s": start}).scalar() or 0)
        values = {q: _value(conn, uid, week, q) for q in ("listen30", "tracks10", "days3", "fx10")}
        values.update({q: values[base] for q, base in SHARED.items()})
        values["likes3"] = count("SELECT COUNT(*) FROM post_likes WHERE user_id=:u AND created>=:s")
        values["publish1"] = count("SELECT COUNT(*) FROM posts WHERE user_id=:u AND created>=:s")
        values["playlist1"] = count("SELECT COUNT(*) FROM public_playlists WHERE user_id=:u AND updated>=:s")
        claimed = {r.quest for r in conn.execute(
            text("SELECT quest FROM quest_claims WHERE user_id=:u AND week=:w"), {"u": uid, "w": week})}
    return week, reset, [{"id": q, "goal": goal, "label": label, "value": min(values[q], goal),
                          "claimed": q in claimed, "reward": BIG.get(q, REWARD)} for q, (goal, label) in QUESTS.items()]


def claim(engine, uid, quest, now=None):
    """Tout-ou-rien : quête finie, réclamation unique (clé primaire) et crédit dans la même transaction."""
    if quest not in QUESTS:
        return "unknown"
    week, _, items = progress(engine, uid, now)
    item = next(i for i in items if i["id"] == quest)
    if item["claimed"]:
        return "claimed"
    if item["value"] < item["goal"]:
        return "todo"
    try:
        with engine.begin() as conn:
            conn.execute(text("INSERT INTO quest_claims (user_id, week, quest, created) VALUES (:u,:w,:q,:c)"),
                         {"u": uid, "w": week, "q": quest, "c": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())})
            grant(conn, uid, BIG.get(quest, REWARD), "quête " + quest)
    except IntegrityError:
        return "claimed"
    return "ok"


def register_quests(app, *, engine, q1, body, err, require_auth, T, limited):
    def state(uid):
        week, reset, items = progress(engine, uid)
        for item in items:
            item["label"] = T(item["label"])
        row = q1("SELECT credits FROM users WHERE id=:u", u=uid)
        return {"week": week, "reset": reset, "quests": items, "credits": int(getattr(row, "credits", 0) or 0)}

    @app.get("/api/quests")
    def quests_state():
        u, e = require_auth()
        return e or jsonify(state(u["sub"]))

    @app.post("/api/quests/beat")
    def quests_beat():
        u, e = require_auth()
        if e:
            return e
        if limited("beat:" + u["sub"], 4, 60):
            return jsonify(ok=False)
        d = body()
        url = str(d.get("url") or "")[:500]
        return jsonify(ok=beat(engine, u["sub"], url if url.startswith("https://") else "", bool(d.get("fx"))))

    @app.post("/api/quests/claim")
    def quests_claim():
        u, e = require_auth()
        if e:
            return e
        result = claim(engine, u["sub"], str(body().get("quest") or ""))
        if result == "unknown":
            return err("Quête introuvable", 404)
        if result == "claimed":
            return err("Récompense déjà récupérée", 409)
        if result == "todo":
            return err("Cette quête n'est pas encore finie", 400)
        return jsonify(state(u["sub"]))
