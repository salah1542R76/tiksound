import glob
import gzip
from functools import lru_cache
import os, re, time, uuid, hashlib, hmac, json, base64, secrets, smtplib, ssl, threading, logging, shutil
import concurrent.futures, collections, tempfile, gc
import html as _html
import urllib.request, urllib.error, urllib.parse
from email.message import EmailMessage
from email.utils import parseaddr, formataddr
from flask import Flask, request, jsonify, send_from_directory, make_response
from werkzeug.middleware.proxy_fix import ProxyFix
import yt_dlp
from i18n_server import T, lang
from music_match import distinct_catalog_tracks, normalize, rank_search, recording_matches, versions
from spotify_import import DDL as SPOTIFY_IMPORT_DDL, parse_other_url, parse_spotify_url, register_spotify_import
from sqlalchemy import create_engine, text, inspect, bindparam
from sqlalchemy.exc import IntegrityError
import christmas_shop
from christmas_shop import DDL as CHRISTMAS_DDL, grant as CHRISTMAS_GRANT, XMAS_VALUES, owned_items, owned_values, register_christmas_shop
from quests import DDL as QUESTS_DDL, paris_day, paris_offset, register_quests, week_bounds
from social import CARD as SOCIAL_CARD, DDL as SOCIAL_DDL, register_social
import community
from gifts import DDL as GIFTS_DDL, register_gifts, stripe_grant, wave_tier
import partner
import dj
from theme_shop import DDL as THEME_ORDERS_DDL, LIVE_ORDER_INDEX, register_theme_shop, theme_access

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("tiksound")

app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024
os.makedirs("audio", exist_ok=True)
os.makedirs("ads", exist_ok=True)


# ── Secret (persistant, partagé entre workers) ────────────────────────────────
def _load_secret():
    s = os.environ.get("JWT_SECRET")
    if s:
        return s
    path = os.environ.get("SECRET_FILE", ".tiksound_secret")
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        s = secrets.token_hex(32)
        with os.fdopen(fd, "w") as f:
            f.write(s)
        log.warning("JWT_SECRET absent : clé générée dans %s. Définis JWT_SECRET en production.", path)
        return s
    except FileExistsError:
        for _ in range(100):
            with open(path) as f:
                s = f.read().strip()
            if s:
                return s
            time.sleep(0.05)
        raise RuntimeError("Fichier secret vide")

SECRET = _load_secret()

# ── Config ───────────────────────────────────────────────────────────────────
DB_URL = os.environ.get("DATABASE_URL", "sqlite:///tiksound.db")
# Tolère les adresses copiées telles quelles depuis Neon : guillemets, « psql ... », postgres://, postgresql+psycopg://
DB_URL = re.sub(r"^psql\s+", "", DB_URL.strip()).strip("'\"")
DB_URL = re.sub(r"^postgres(?:ql)?(?:\+\w+)?://", "postgresql://", DB_URL)
if DB_URL.startswith("postgresql://"):   # force psycopg2 (celui installé dans requirements.txt)
    DB_URL = "postgresql+psycopg2://" + DB_URL[len("postgresql://"):]
log.info("Base de données : %s", DB_URL.split("://")[0])
IS_SQLITE = DB_URL.startswith("sqlite")
TOKEN_DAYS = 30
CODE_TTL = 15 * 60          # durée de validité d'un code
RESEND_COOLDOWN = 60        # délai avant de renvoyer un code
MAX_ATTEMPTS = 5            # essais par code
MAX_CODES_PER_DAY = 8       # nouveaux codes par email, usage et adresse IP : renvoyer un code ne redonne pas des essais sans fin,
                            # et un inconnu qui connaît l'email ne bloque pas la vraie personne
MAX_PUBLIC_PLAYLISTS = 100
FOREVER = 4102444800        # 2100-01-01 : « à vie »
PREMIUM_GRACE = 2 * 86400   # marge après la fin de période Stripe (webhook en retard, serveur en panne…)
STRIPE_KEY = os.environ.get("STRIPE_SECRET_KEY", "")
STRIPE_PRICE = os.environ.get("STRIPE_PRICE_ID", "")
STRIPE_PUB = os.environ.get("STRIPE_PUBLISHABLE_KEY", "")     # clé publique (pk_…) : le formulaire de paiement intégré en a besoin
STRIPE_WH = os.environ.get("STRIPE_WEBHOOK_SECRET", "")
PUBLIC_URL = os.environ.get("PUBLIC_URL", "").rstrip("/")

def parse_admin_emails(s):
    return {e.strip().lower() for e in (s or "").split(",") if e.strip()}

ADMIN_EMAILS = parse_admin_emails(os.environ.get("ADMIN_EMAIL", ""))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
      "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36")
STATIQUE = {
    "lang-en.js":           "text/javascript",
    "sw.js":                "text/javascript",
    "interface.css":        "text/css",
    "theme-shop.css":       "text/css",
    "wave-cos.css":         "text/css",
    "cosmetics.css":        "text/css",
    "icon-192.png":         "image/png",
    "icon-512.png":         "image/png",
    "icon-maskable-512.png": "image/png",
    "apple-touch-icon.png": "image/png",
    "favicon-16.png":       "image/png",
    "favicon-32.png":       "image/png",
    "favicon.ico":          "image/x-icon",
    "favicon.svg":          "image/svg+xml",
    "promo.mp4":            "video/mp4",    # vidéo de l'accueil : send_from_directory répond 206 aux demandes par morceaux (Range)
    "promo-poster.jpg":     "image/jpeg",
}
COLORS = 10
RESERVED = {"admin", "administrateur", "root", "support", "moderator", "moderateur", "modo", "tiksound", "tikwave", "tikwav",
            "api", "system", "systeme", "staff", "help", "aide", "contact", "null", "undefined",
            "anonymous", "anonyme", "official", "officiel", "tiktok", "me", "moi"}
USER_RE = re.compile(r"^[A-Za-z0-9_-]{3,24}$")
EMAIL_RE = re.compile(r"^[^@\s]{1,64}@[^@\s]+\.[^@\s]{2,}$")
TT_RE = re.compile(r"^https?://([a-z0-9-]+\.)*tiktok\.com/", re.I)
SPT_RE = re.compile(r"^https://open\.spotify\.com/track/[A-Za-z0-9]{22}$")
# Titres Deezer / Apple Music (import de playlists) : convertis comme Spotify, en cherchant le même titre sur YouTube puis SoundCloud
CAT_RE = re.compile(r"^https://(?:www\.deezer\.com/track/\d{1,15}|music\.apple\.com/[a-z]{2}/song/\d{1,15})$")
# Résultats de la recherche de sons : une vidéo YouTube ou un titre SoundCloud (pas de playlist / album)
FIND_URL_RE = re.compile(r"^https://(?:(?:www\.|m\.|music\.)?youtube\.com/watch\?v=[\w-]{11}(?:&[^\s]*)?|youtu\.be/[\w-]{11}"
                         r"|(?:www\.|m\.)?soundcloud\.com/(?!sets/|discover|search|stream)[\w-]+/(?!sets/)[\w-]+/?)$")
def ok_url(u):
    return bool(TT_RE.match(u) or SPT_RE.match(u) or CAT_RE.match(u) or FIND_URL_RE.match(u))

def provider_link(raw):
    """Normalize single public provider tracks without following user-controlled redirects."""
    if isinstance(raw, str) and raw.startswith("spotify:track:") and parse_spotify_url(raw):
        raw = "https://open.spotify.com/track/" + raw.split(":")[-1]
    try:
        p = urllib.parse.urlsplit(raw)
        if p.scheme != "https" or p.username or p.password or p.port:
            return None
        host = p.hostname
    except ValueError:
        return None
    path = p.path.rstrip("/")
    if host in {"youtube.com", "www.youtube.com", "m.youtube.com", "music.youtube.com", "youtu.be"}:
        if host == "youtu.be":
            video = path.removeprefix("/")
        elif path == "/watch":
            video = urllib.parse.parse_qs(p.query).get("v", [""])[0]
        else:
            m = re.fullmatch(r"/(?:shorts|live|embed)/([A-Za-z0-9_-]{11})", path)
            video = m.group(1) if m else ""
        if re.fullmatch(r"[A-Za-z0-9_-]{11}", video):
            return "youtube", "https://www.youtube.com/watch?v=" + video, video
    if host in {"on.soundcloud.com", "snd.sc"} and re.fullmatch(r"/[A-Za-z0-9_-]+", path):
        return "soundcloud", "https://" + host + path, ""
    if host in {"soundcloud.com", "www.soundcloud.com", "m.soundcloud.com"}:
        url = "https://soundcloud.com" + path
        if FIND_URL_RE.fullmatch(url):
            return "soundcloud", url, ""
    # Le catalogue et la conversion partagent les mêmes règles pour les liens régionaux et ?i=.
    sp = parse_spotify_url(raw)
    if sp and sp[0] == "track":
        return "spotify", "https://open.spotify.com/track/" + sp[1], ""
    other = parse_other_url(raw)
    if other and other[1] in ("track", "song"):
        service, _, ident, cc = other
        link = f"https://music.apple.com/{cc}/song/{ident}" if service == "apple" else f"https://www.deezer.com/track/{ident}"
        return "spotify", link, ""
    return None


# ── Email ────────────────────────────────────────────────────────────────────
RESEND_KEY = os.environ.get("RESEND_API_KEY", "")
BREVO_KEY  = os.environ.get("BREVO_API_KEY", "")
SMTP_HOST  = os.environ.get("SMTP_HOST", "")
SMTP_PORT  = int(os.environ.get("SMTP_PORT", "587") or 587)
SMTP_USER  = os.environ.get("SMTP_USER", "")
SMTP_PASS  = os.environ.get("SMTP_PASS", "")
MAIL_FROM  = os.environ.get("MAIL_FROM") or (f"TIKWAVE <{SMTP_USER}>" if SMTP_USER else "TIKWAVE <no-reply@tikwave.fr>")
MAIL_ON    = bool(RESEND_KEY or BREVO_KEY or SMTP_HOST)
if not MAIL_ON:
    log.warning("Aucun service email configuré : les codes seront affichés dans les logs du serveur.")


def send_mail(to, subject, html_body, text_body):
    name, addr = parseaddr(MAIL_FROM)
    try:
        if BREVO_KEY:
            payload = {"sender": {"name": name or "TIKWAVE", "email": addr}, "to": [{"email": to}],
                       "subject": subject, "htmlContent": html_body, "textContent": text_body}
            req = urllib.request.Request("https://api.brevo.com/v3/smtp/email", data=json.dumps(payload).encode(),
                                         headers={"api-key": BREVO_KEY, "Content-Type": "application/json",
                                                  "Accept": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=15) as r:
                return 200 <= r.status < 300
        if RESEND_KEY:
            payload = {"from": MAIL_FROM, "to": [to], "subject": subject, "html": html_body, "text": text_body}
            req = urllib.request.Request("https://api.resend.com/emails", data=json.dumps(payload).encode(),
                                         headers={"Authorization": f"Bearer {RESEND_KEY}",
                                                  "Content-Type": "application/json", "User-Agent": "tikwave/2"},
                                         method="POST")
            with urllib.request.urlopen(req, timeout=15) as r:
                return 200 <= r.status < 300
        if SMTP_HOST:
            msg = EmailMessage()
            msg["From"] = formataddr((name or "TIKWAVE", addr))
            msg["To"] = to
            msg["Subject"] = subject
            msg.set_content(text_body)
            msg.add_alternative(html_body, subtype="html")
            ctx = ssl.create_default_context()
            if SMTP_PORT == 465:
                with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, context=ctx, timeout=15) as s:
                    if SMTP_USER: s.login(SMTP_USER, SMTP_PASS)
                    s.send_message(msg)
            else:
                with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=15) as s:
                    s.starttls(context=ctx)
                    if SMTP_USER: s.login(SMTP_USER, SMTP_PASS)
                    s.send_message(msg)
            return True
        log.warning("=== EMAIL (non configuré) === À : %s | %s\n%s", to, subject, text_body)
        return True
    except urllib.error.HTTPError as e:
        log.error("Envoi email échoué (%s) : %s", e.code, e.read()[:400])
    except Exception as e:
        log.error("Envoi email échoué : %s", e)
    return False


def mail_code(to, code, purpose, username=""):
    u = _html.escape(username or "")
    if purpose == "register":
        subject = T("{code} est ton code TIKWAVE", code=code)
        title = T("Bienvenue {pseudo}", pseudo=u) if u else T("Bienvenue")
        intro = T("Voici ton code pour vérifier ton adresse email et activer ton compte TIKWAVE :")
    else:
        subject = T("{code} : réinitialise ton mot de passe TIKWAVE", code=code)
        title = T("Mot de passe oublié ?")
        intro = T("Voici ton code pour choisir un nouveau mot de passe :")
    outro = T("Ce code expire dans {min} minutes. Si tu n'es pas à l'origine de cette demande, ignore simplement cet email.",
              min=CODE_TTL // 60)
    digits = "".join(
        f'<span style="display:inline-block;width:40px;height:52px;line-height:52px;margin:0 3px;border-radius:12px;'
        f'background:#202026;color:#ffffff;font:700 26px/52px Arial,sans-serif;text-align:center">{c}</span>' for c in code)
    html_body = f"""<!doctype html><html><body style="margin:0;background:#0b0b0c;padding:32px 12px;font-family:Arial,Helvetica,sans-serif;color:#ececee">
<table role="presentation" width="100%" cellspacing="0" cellpadding="0"><tr><td align="center">
<table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="max-width:460px;background:#151517;border:1px solid #26262a;border-radius:22px"><tr><td style="padding:32px">
<div style="font:800 22px Arial,sans-serif;letter-spacing:-.5px;margin-bottom:22px">TIKWAVE</div>
<div style="font:700 20px Arial,sans-serif;margin-bottom:10px;color:#ffffff">{title}</div>
<p style="color:#a0a0aa;font-size:15px;line-height:1.55;margin:0 0 24px">{intro}</p>
<div style="text-align:center;margin:0 0 24px;white-space:nowrap">{digits}</div>
<p style="color:#7d7d87;font-size:13px;line-height:1.55;margin:0">{outro}</p>
</td></tr></table></td></tr></table></body></html>"""
    text_body = f"{title}\n\n{intro}\n\n    {code}\n\n{outro}\n"
    return send_mail(to, subject, html_body, text_body)


# ── Base de données ──────────────────────────────────────────────────────────
engine = create_engine(DB_URL, pool_pre_ping=True,
                       connect_args={"check_same_thread": False} if IS_SQLITE else {})


def q(sql, **p):
    with engine.connect() as c:
        return c.execute(text(sql), p).fetchall()

def q1(sql, **p):
    r = q(sql, **p)
    return r[0] if r else None

def x(sql, **p):
    with engine.begin() as c:
        return c.execute(text(sql), p)

def now_iso():
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())


def init_db():
    stmts = [
        SPOTIFY_IMPORT_DDL,
        """CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY, email TEXT UNIQUE NOT NULL, username TEXT UNIQUE NOT NULL,
            pw_hash TEXT NOT NULL, color INTEGER DEFAULT 0, created TEXT, bio TEXT DEFAULT '', avatar TEXT DEFAULT '')""",
        """CREATE TABLE IF NOT EXISTS public_playlists (
            id TEXT PRIMARY KEY, user_id TEXT NOT NULL, name TEXT NOT NULL, tracks TEXT NOT NULL, updated TEXT)""",
        """CREATE TABLE IF NOT EXISTS codes (
            email TEXT NOT NULL, purpose TEXT NOT NULL, code_hash TEXT NOT NULL, expires REAL NOT NULL,
            attempts INTEGER DEFAULT 0, last_sent REAL DEFAULT 0, ukey TEXT, payload TEXT,
            PRIMARY KEY (email, purpose))""",
        """CREATE TABLE IF NOT EXISTS track_likes (
            user_id TEXT NOT NULL, url TEXT NOT NULL, created TEXT, PRIMARY KEY (user_id, url))""",
        """CREATE TABLE IF NOT EXISTS posts (
            id TEXT PRIMARY KEY, user_id TEXT NOT NULL, url TEXT NOT NULL, title TEXT, author TEXT,
            cover TEXT, duration INTEGER DEFAULT 0, created TEXT, edit TEXT DEFAULT '')""",
        """CREATE TABLE IF NOT EXISTS post_likes (
            user_id TEXT NOT NULL, post_id TEXT NOT NULL, created TEXT, PRIMARY KEY (user_id, post_id))""",
        """CREATE TABLE IF NOT EXISTS playlist_likes (
            user_id TEXT NOT NULL, playlist_id TEXT NOT NULL, created TEXT, PRIMARY KEY (user_id, playlist_id))""",
        """CREATE TABLE IF NOT EXISTS libraries (
            user_id TEXT PRIMARY KEY, data TEXT NOT NULL, updated TEXT NOT NULL)""",
        """CREATE TABLE IF NOT EXISTS stripe_events (
            id TEXT PRIMARY KEY, type TEXT, created TEXT)""",
        """CREATE TABLE IF NOT EXISTS reports (
            id TEXT PRIMARY KEY, created TEXT, url TEXT NOT NULL, reason TEXT, name TEXT DEFAULT '',
            email TEXT NOT NULL, details TEXT DEFAULT '', status TEXT DEFAULT 'new')""",
        """CREATE TABLE IF NOT EXISTS access_keys (
            id TEXT PRIMARY KEY, key_hash TEXT UNIQUE NOT NULL, label TEXT DEFAULT '', hint TEXT DEFAULT '',
            max_uses INTEGER DEFAULT 1, uses INTEGER DEFAULT 0, days INTEGER DEFAULT 0, created TEXT,
            revoked INTEGER DEFAULT 0)""",
    ]
    stmts.append(THEME_ORDERS_DDL)
    stmts.extend(CHRISTMAS_DDL)
    stmts.extend(QUESTS_DDL)
    stmts.extend(SOCIAL_DDL)
    stmts.extend(GIFTS_DDL)
    stmts.extend(partner.DDL)
    stmts.extend(community.DDL)
    for s in stmts:
        if not IS_SQLITE:  # PostgreSQL : REAL = 4 octets, trop peu précis pour un horodatage
            s = re.sub(r"\bREAL\b", "DOUBLE PRECISION", s)
        try: x(s)
        except Exception as e: log.warning("init_db: %s", e)
    try:
        cols = {c["name"] for c in inspect(engine).get_columns("users")}
        for col, ddl in [("bio", "TEXT DEFAULT ''"), ("avatar", "TEXT DEFAULT ''"), ("created", "TEXT"),
                         ("avatar_img", "TEXT DEFAULT ''"), ("banner_img", "TEXT DEFAULT ''"), ("imgv", "TEXT DEFAULT ''"),
                         ("accent", "TEXT DEFAULT ''"), ("status", "TEXT DEFAULT ''"), ("ui", "TEXT DEFAULT ''"),
                         ("ui_v", "TEXT DEFAULT ''"), ("banner_color", "TEXT DEFAULT ''"), ("cosm", "TEXT DEFAULT ''"),
                         ("premium_until", "BIGINT DEFAULT 0"), ("plan_status", "TEXT DEFAULT ''"),
                         ("cancel_at_end", "INTEGER DEFAULT 0"), ("stripe_customer_id", "TEXT DEFAULT ''"),
                         ("stripe_sub_id", "TEXT DEFAULT ''"), ("gift_until", "BIGINT DEFAULT 0"),
                         ("gift_key_id", "TEXT DEFAULT ''"), ("shop_theme", "TEXT DEFAULT ''"), ("credits", "INTEGER DEFAULT 0"),
                         ("friend_policy", "TEXT DEFAULT ''"), ("notif_off", "TEXT DEFAULT ''"),
                         ("wave_anchor", "BIGINT DEFAULT 0"), ("sess_v", "INTEGER DEFAULT 0")] + community.USER_COLS:
            if col not in cols:
                try: x(f"ALTER TABLE users ADD COLUMN {col} {ddl}")
                except Exception: pass
    except Exception as e:
        log.warning("migration: %s", e)
    try:
        if not IS_SQLITE:
            x("ALTER TABLE posts ADD COLUMN IF NOT EXISTS edit TEXT DEFAULT ''")
        elif "edit" not in {c["name"] for c in inspect(engine).get_columns("posts")}:
            x("ALTER TABLE posts ADD COLUMN edit TEXT DEFAULT ''")
    except Exception as e:
        log.warning("Migration des publications : %s", e)
    for s in ["CREATE UNIQUE INDEX IF NOT EXISTS ux_users_username_lc ON users (lower(username))",
              "CREATE INDEX IF NOT EXISTS ix_pl_user ON public_playlists (user_id)",
              "CREATE INDEX IF NOT EXISTS ix_likes_pl ON playlist_likes (playlist_id)",
              "CREATE INDEX IF NOT EXISTS ix_tlikes_url ON track_likes (url)",
              "CREATE UNIQUE INDEX IF NOT EXISTS ux_posts_user_url ON posts (user_id, url)",
              "CREATE INDEX IF NOT EXISTS ix_posts_created ON posts (created)",
              "CREATE INDEX IF NOT EXISTS ix_plikes_post ON post_likes (post_id)",
              "CREATE INDEX IF NOT EXISTS ix_users_stripe_cust ON users (stripe_customer_id)", LIVE_ORDER_INDEX]:
        try: x(s)
        except Exception as e: log.warning("index: %s (doublons de pseudo existants ?)", e)

init_db()


# ── JWT (HS256) ──────────────────────────────────────────────────────────────
def _b64(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()

def _unb64(s: str) -> bytes:
    s += "=" * (-len(s) % 4)
    return base64.urlsafe_b64decode(s)

def jwt_encode(payload: dict) -> str:
    hdr = _b64(b'{"alg":"HS256","typ":"JWT"}')
    pay = _b64(json.dumps(payload, separators=(",", ":")).encode())
    sig = _b64(hmac.new(SECRET.encode(), f"{hdr}.{pay}".encode(), hashlib.sha256).digest())
    return f"{hdr}.{pay}.{sig}"

def jwt_decode(token: str):
    try:
        hdr, pay, sig = token.split(".")
        expected = _b64(hmac.new(SECRET.encode(), f"{hdr}.{pay}".encode(), hashlib.sha256).digest())
        if not hmac.compare_digest(sig, expected):
            return None
        data = json.loads(_unb64(pay))
        if data.get("exp", 0) < time.time():
            return None
        return data
    except Exception:
        return None

def make_token(user_id, username, sv=0):
    return jwt_encode({"sub": user_id, "usr": username, "sv": int(sv or 0), "exp": time.time() + TOKEN_DAYS * 86400})

def current_user():
    """Session du cookie. sv = version des sessions du compte : un nouveau mot de passe ferme les autres appareils
    (jeton sans sv = version 0, donc les anciennes sessions restent valables tant qu'on n'a rien réinitialisé)."""
    data, r = _session()
    return None if r and int(data.get("sv") or 0) != int(r.sess_v or 0) else data

def _session():
    tok = request.cookies.get("tk_sess") or request.headers.get("Authorization", "").removeprefix("Bearer ")
    data = jwt_decode(tok) if tok else None
    return data, (q1("SELECT sess_v FROM users WHERE id=:id", id=data.get("sub")) if data else None)

def require_auth():
    u, r = _session()
    if not u or not r or int(u.get("sv") or 0) != int(r.sess_v or 0):
        return None, err("Non authentifié", 401)
    return u, None


# ── Wave : qui a droit à quoi ─────────────────────────────────────────────
def paywall_on():
    """Pubs + abonnement actifs seulement si Stripe (clés secrète et publique + tarif) ET le stockage en ligne (R2) sont configurés."""
    return bool(STRIPE_KEY and STRIPE_PRICE and STRIPE_PUB and R2_OK)

def is_admin(row):
    return (getattr(row, "email", "") or "").lower() in ADMIN_EMAILS

def premium_state(row, now=None):
    """Wave = admin, OU clé d'accès (gift_until), OU abonnement Stripe (premium_until + marge)."""
    now = time.time() if now is None else now
    pu = int(getattr(row, "premium_until", 0) or 0)
    gu = int(getattr(row, "gift_until", 0) or 0)
    if is_admin(row):
        exp, src = FOREVER, "admin"
    else:
        s_exp = pu + PREMIUM_GRACE if pu > 0 else 0
        exp = max(gu, s_exp)
        src = "" if exp <= now else ("key" if gu >= s_exp else "stripe")
    return {"premium": exp > now, "premium_until": pu, "premium_exp": exp, "src": src}

def request_premium():
    """L'utilisateur du cookie courant est-il Wave ? (anonyme = gratuit)"""
    u = current_user()
    row = q1("SELECT * FROM users WHERE id=:id", id=u["sub"]) if u else None
    return bool(row and premium_state(row)["premium"])


# ── Mots de passe (sel par utilisateur) ──────────────────────────────────────
PW_ITER = 260_000

def hash_pw(pw: str) -> str:
    salt = secrets.token_hex(16)
    h = hashlib.pbkdf2_hmac("sha256", pw.encode(), salt.encode(), PW_ITER).hex()
    return f"pbkdf2_sha256${PW_ITER}${salt}${h}"

def verify_pw(pw: str, stored: str):
    """Retourne (ok, besoin_de_rehash)."""
    if not stored:
        return False, False
    if stored.startswith("pbkdf2_sha256$"):
        try:
            _, it, salt, h = stored.split("$")
            calc = hashlib.pbkdf2_hmac("sha256", pw.encode(), salt.encode(), int(it)).hex()
            return hmac.compare_digest(calc, h), False
        except Exception:
            return False, False
    legacy = hashlib.pbkdf2_hmac("sha256", pw.encode(), SECRET.encode(), 260_000).hex()
    ok = hmac.compare_digest(stored, legacy)
    return ok, ok


# ── Utilitaires ──────────────────────────────────────────────────────────────
_hits, _lock = {}, threading.Lock()

def limited(key, limit, window):
    t = time.time()
    with _lock:
        arr = [v for v in _hits.get(key, []) if t - v < window]
        if len(arr) >= limit:
            _hits[key] = arr
            return True
        arr.append(t)
        _hits[key] = arr
        if len(_hits) > 10000:
            for k in list(_hits)[:5000]:
                _hits.pop(k, None)
        return False

def ip():
    return request.remote_addr or "?"

def body():
    d = request.get_json(silent=True)
    return d if isinstance(d, dict) else {}

def err(msg, code=400, **extra):
    return jsonify(error=T(msg), **extra), code

def new_code():
    return f"{secrets.randbelow(1_000_000):06d}"

def code_hash(email, purpose, code):
    return hmac.new(SECRET.encode(), f"{purpose}:{email}:{code}".encode(), hashlib.sha256).hexdigest()

def store_code(email, purpose, code, ukey=None, payload=None):
    with engine.begin() as c:
        c.execute(text("DELETE FROM codes WHERE email=:e AND purpose=:p"), {"e": email, "p": purpose})
        c.execute(text("INSERT INTO codes (email,purpose,code_hash,expires,attempts,last_sent,ukey,payload) "
                       "VALUES (:e,:p,:h,:x,0,:t,:u,:pl)"),
                  {"e": email, "p": purpose, "h": code_hash(email, purpose, code), "x": time.time() + CODE_TTL,
                   "t": time.time(), "u": ukey, "pl": payload})

def check_code(row, email, purpose, code):
    if not row:
        return T("Aucun code en attente. Demande un nouveau code.")
    if row.expires < time.time():
        return T("Ce code a expiré. Demande un nouveau code.")
    # L'essai est compté avant la comparaison, en une seule requête : des essais envoyés en même temps ne dépassent jamais la limite
    if x("UPDATE codes SET attempts=attempts+1 WHERE email=:e AND purpose=:p AND attempts<:m",
         e=email, p=purpose, m=MAX_ATTEMPTS).rowcount == 0:
        return T("Trop d'essais. Demande un nouveau code.")
    if not re.fullmatch(r"\d{6}", code or "") or not hmac.compare_digest(row.code_hash, code_hash(email, purpose, code)):
        left = MAX_ATTEMPTS - row.attempts - 1
        if left <= 0:
            return T("Trop d'essais. Demande un nouveau code.")
        return T("Code incorrect ({n} essais restants)", n=left) if left > 1 else T("Code incorrect (1 essai restant)")
    return None

def username_problem(u, exclude_email=None, exclude_uid=None):
    if not USER_RE.fullmatch(u or ""):
        return T("3 à 24 caractères : lettres, chiffres, _ ou -")
    if u.lower() in RESERVED:
        return T("Ce pseudo est réservé")
    row = q1("SELECT id FROM users WHERE lower(username)=:u", u=u.lower())
    if row and row.id != exclude_uid:
        return T("Ce pseudo est déjà pris")
    p = q1("SELECT email FROM codes WHERE purpose='register' AND ukey=:u AND expires>:n", u=u.lower(), n=time.time())
    if p and p.email != exclude_email:
        return T("Ce pseudo est déjà pris")
    return None

HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
IMG_RE = re.compile(r"^data:image/(jpeg|png|webp|gif);base64,[A-Za-z0-9+/=]+$")
UI_KEYS = {"layout": ("focus", "compact", "deck"), "headline": ("auto", "serif", "app"),
           "pageWidth": ("slim", "normal", "wide"), "density": ("tight", "normal", "airy"),
           "theme": ("dark", "oled", "nuit", "clair", "sepia", "foret", "ocean", "contraste", "bordeaux", "pastel", "synth", "studio", "perso"),
           "bg": ("aurora", "cover", "mesh", "plain", "image", "vagues", "etoiles", "degrade"),
           "cover": ("square", "round", "vinyl"),
           "font": ("sys", "dm", "outfit", "space", "nunito", "syne", "mono", "atkinson", "poppins", "lexend", "playfair", "caveat", "pixel"),
           "card": ("glass", "flat", "line"), "npbg": ("cover", "accent", "plain"),
           "trail": ("off", "spark", "star", "flower", "flame", "bolt", "heart", "note", "bubble"),   # + ceux achetés (clean_ui, owned)
           "cur": ("def", "star", "heart", "ring", "arrow", "moon", "note", "diamond", "bolt", "plus"),
           "amb": ("off", "stars", "petals", "snow", "fireflies")}
UI_BOOL = ("packArt", "grain", "motion", "autoAcc", "viz", "navl", "glow", "hourTheme")
# Cosmétiques de profil (Wave) : bandeau, cadre de l'avatar, badge à côté du pseudo
# Décorations d'avatar dessinées (SVG autour de la photo, comme sur Discord) et cadres de la carte de profil
COS_FRAME = ("wave-crete",)      # set exclusif Wave (wave-cos.css)
COS_PFRAME = ("wave-houle",)
COS_EFFECT = ("wave-chill",)
COS_NAME = ("wave-ecume",)
COS_PBG = ("aurore", "vagues", "etoiles", "neon", "braise")   # fonds de profil animés (Wave)
COS_COLORS = ("bc1", "bc2", "fc", "t1", "t2", "nc")     # couleurs libres : bandeau (2), décoration, thème du profil (2)

def clean_cos(d, owned=()):
    """owned : objets de Noël (emplacement, valeur) autorisés en plus de la liste Wave."""
    out = {}
    if not isinstance(d, dict):
        return out
    for k, allowed in (("frame", COS_FRAME),       # plus aucun bandeau (3 déc. 2026) : retirés partout, la carte de profil les remplace
                       ("pframe", COS_PFRAME), ("pcard", ()),
                       ("effect", COS_EFFECT), ("name", COS_NAME), ("nfont", UI_KEYS["font"]), ("pbg", COS_PBG)):
        if d.get(k) in allowed or (k, d.get(k)) in owned:
            out[k] = d[k]
    for k in COS_COLORS:
        v = d.get(k)
        if isinstance(v, str) and HEX_RE.match(v):
            out[k] = v.lower()
    for key in ("hb", "bo"):                        # badges cachés / ordre des badges (gratuit)
        v = d.get(key)
        if isinstance(v, str) and re.fullmatch(r"[a-z0-9]{1,16}(?:,[a-z0-9]{1,16}){0,15}", v):
            out[key] = v
    return out
UI_NUM = {"blur": (0, 40), "radius": (4, 28), "bgo": (5, 100), "bgb": (0, 40), "zoom": (85, 130), "curw": (0, 30)}
UI_HOME = ("waveform", "dj", "feats", "playlist", "clipboard", "suggest", "quick", "promo", "hello", "hero", "steps", "pins", "day", "resume", "recent", "top", "stats", "goal", "comm", "trend", "tip", "faq")

def clean_ui(d, owned=()):
    """Réglages d'apparence synchronisables (rien de lié à l'appareil : taille, tri, vues…).
    owned : curseurs et traînées de Noël achetés, acceptés en plus des listes de base."""
    out = {}
    if not isinstance(d, dict):
        return out
    for k, allowed in UI_KEYS.items():
        if d.get(k) in allowed or (k, d.get(k)) in owned:
            out[k] = d[k]
    for k in UI_BOOL:
        if k in d:
            out[k] = bool(d[k])
    for k, (lo, hi) in UI_NUM.items():
        try:
            if k in d: out[k] = max(lo, min(hi, int(float(d[k]))))
        except Exception:
            pass
    for k in ("accent", "tbg"):                                    # tbg : couleur de fond du thème « perso »
        if isinstance(d.get(k), str) and HEX_RE.match(d[k]):
            out[k] = d[k].lower()
    for k, extra in (("trc", ("", "rainbow")), ("curc", ("",))):      # couleurs de la traînée / du curseur
        v = d.get(k)
        if isinstance(v, str) and (v in extra or HEX_RE.match(v)):
            out[k] = v.lower()
    if isinstance(d.get("accent2"), str) and (d["accent2"] == "" or HEX_RE.match(d["accent2"])):
        out["accent2"] = d["accent2"].lower()                   # vide = pas de dégradé
    if isinstance(d.get("home"), dict):
        home = {k: v for k, v in d["home"].items() if k in UI_HOME and isinstance(v, bool)}
        if home: out["home"] = home
    return out

def visible_cos(row, premium):
    """Cosmétiques affichés : tout si Wave, sinon seulement les objets de Noël (achetés, vérifiés à l'enregistrement)."""
    try: c = clean_cos(json.loads(getattr(row, "cosm", "") or "{}"), XMAS_VALUES)
    except Exception: c = {}
    return c if premium else {k: v for k, v in c.items() if (k, v) in XMAS_VALUES or k in ("hb", "bo")}

BETA_UNTIL = os.environ.get("BETA_UNTIL", "2027-03-01")   # comptes créés avant : badge Bêta-testeur, gardé pour toujours

# Badges à paliers (bronze, argent, or) : seuils des paliers 1 à 3
TIERS = {"ecoute": (600, 3000, 12000),     # minutes d'écoute comptées par les quêtes (10 h, 50 h, 200 h)
         "createur": (1, 10, 50),          # sons publiés
         "quetes": (7, 30, 100),           # quêtes réussies
         "collec": (5, 15, 30)}            # objets de la boutique possédés

def badge_tiers(row):
    n = lambda sql: int(q1(sql, u=row.id).n or 0)
    have = {"ecoute": n("SELECT SUM(value) AS n FROM quest_progress WHERE user_id=:u AND quest='daymin'"),
            "createur": n("SELECT COUNT(*) AS n FROM posts WHERE user_id=:u"),
            "quetes": n("SELECT COUNT(*) AS n FROM quest_claims WHERE user_id=:u"),
            "collec": len([i for i in owned_items(q, row.id) if not i.startswith("banner:")])}
    return {k: sum(have[k] >= s for s in steps) for k, steps in TIERS.items() if have[k] >= steps[0]}

def user_badges(row, ps, tiers=None):
    """Badges du profil, calculés côté serveur (impossibles à s'attribuer soi-même)."""
    out = []
    if (getattr(row, "created", None) or "") < BETA_UNTIL:
        out.append("beta")
    if ps["premium"] and ps["src"] != "admin":
        out.append("wave")
    if getattr(row, "stripe_customer_id", "") or ps["src"] == "stripe":
        out.append("supporter")
    if q1("SELECT 1 FROM user_items WHERE user_id=:u AND item NOT LIKE 'event:%'", u=row.id):
        out.append("noel2026")
    if q1("SELECT 1 FROM user_items WHERE user_id=:u AND item='event:ny2027'", u=row.id):
        out.append("ny2027")
    tiers = badge_tiers(row) if tiers is None else tiers
    return out + [k for k in ("quetes", "createur", "ecoute", "collec") if k in tiers] + secret_badges(row)


SECRET_BADGES = ("fidele", "genereux", "bavard", "populaire")   # succès secrets : montrés « ??? » tant qu'ils ne sont pas gagnés

def secret_badges(row):
    out = []
    if int(getattr(row, "daily_streak", 0) or 0) >= 30:
        out.append("fidele")
    if int(q1("SELECT COUNT(*) AS n FROM gifts WHERE sender=:u AND status='opened'", u=row.id).n or 0) >= 5:
        out.append("genereux")
    if int(q1("SELECT COUNT(*) AS n FROM post_comments WHERE user_id=:u", u=row.id).n or 0) >= 50:
        out.append("bavard")
    if q1("SELECT 1 FROM posts p WHERE p.user_id=:u AND (SELECT COUNT(*) FROM post_likes l WHERE l.post_id=p.id)>=25", u=row.id):
        out.append("populaire")
    return out

def order_badges(badges, cos):
    """Ordre choisi par la personne (cos.bo), les autres à la suite dans l'ordre habituel."""
    pos = {b: i for i, b in enumerate(cos.get("bo", "").split(","))}
    return sorted(badges, key=lambda b: pos.get(b, len(pos) + badges.index(b)))

def list_badge(r):
    """Dans les listes (Explorer, recherche) : membre Wave ou non, et sa décoration d'avatar."""
    premium = premium_state(r)["premium"]
    c = visible_cos(r, premium)
    cos = {k: c[k] for k in ("frame", "fc") if k in c}
    return {"premium": True, "cos": cos} if premium else ({"premium": False, "cos": cos} if cos else {"premium": False})

def pic_url_ver(row, col="avatar_img"):
    return (getattr(row, "imgv", "") or "1") if getattr(row, col, "") else ""

def wish_of(row):
    try:
        w = json.loads(getattr(row, "wish", "") or "[]")
        return [i for i in w if isinstance(i, str)][:30] if isinstance(w, list) else []
    except ValueError:
        return []


def user_json(row, private=True):
    d = {"id": row.id, "username": row.username, "color": row.color or 0,
         "bio": getattr(row, "bio", "") or "", "avatar": getattr(row, "avatar", "") or "",
         "created": getattr(row, "created", None),
         "pic": pic_url_ver(row, "avatar_img"), "ban": pic_url_ver(row, "banner_img"),
         "accent": getattr(row, "accent", "") or "", "status": getattr(row, "status", "") or "",
         "bcolor": getattr(row, "banner_color", "") or "", "wish": wish_of(row)}
    if private:
        d["email"] = row.email
        try: d["ui"] = json.loads(getattr(row, "ui", "") or "{}")
        except Exception: d["ui"] = {}
        d["ui_v"] = getattr(row, "ui_v", "") or ""
        d.update(user_themes(row, getattr(row, "shop_theme", "") or ""))
    ps = premium_state(row)
    d["premium"] = ps["premium"]
    d["cos"] = visible_cos(row, ps["premium"])     # Wave : visibles tant que l'abonnement est actif
    d["wave_tier"] = wave_tier(q1, row.id) if ps["premium"] and ps["src"] != "admin" else 0   # couleur du badge Wave (ancienneté)
    hidden = set(d["cos"].get("hb", "").split(","))
    tiers = badge_tiers(row)
    d["badges"] = order_badges([b for b in user_badges(row, ps, tiers) if private or b not in hidden], d["cos"])
    d["tiers"] = {k: v for k, v in tiers.items() if k in d["badges"]}             # la personne voit tout pour choisir
    if private:
        d.update(premium_until=ps["premium_until"], premium_exp=ps["premium_exp"], premium_src=ps["src"],
                 plan_status=getattr(row, "plan_status", "") or "",
                 cancel_at_end=bool(getattr(row, "cancel_at_end", 0)), is_admin=is_admin(row),
                 credits=int(getattr(row, "credits", 0) or 0),
                 friend_policy=getattr(row, "friend_policy", "") or "everyone",
                 notif_off=[k for k in (getattr(row, "notif_off", "") or "").split(",") if k],
                 np_off=bool(getattr(row, "np_off", 0)), lb_off=bool(getattr(row, "lb_off", 0)), gb_off=bool(getattr(row, "gb_off", 0)), pmusic=getattr(row, "pmusic", "") or "",
                 daily_streak=int(getattr(row, "daily_streak", 0) or 0),
                 partner_code=partner.code_of(q1, row.id))
    return d

def login_response(row, status=200):
    resp = make_response(jsonify(ok=True, **user_json(row)), status)
    resp.set_cookie("tk_sess", make_token(row.id, row.username, getattr(row, "sess_v", 0)), httponly=True, samesite="Lax",
                    max_age=TOKEN_DAYS * 86400, secure=request.is_secure)
    return resp

def clean_tracks(lst):
    out = []
    if not isinstance(lst, list):
        return out
    for t in lst[:300]:
        if not isinstance(t, dict):
            continue
        url = str(t.get("url") or "")[:500]
        if not ok_url(url):
            continue
        cover = str(t.get("cover") or "")[:2000]
        if not cover.startswith("https://"):
            cover = ""
        try:
            dur = max(0, min(int(float(t.get("duration") or 0)), 36000))
        except Exception:
            dur = 0
        out.append({"url": url, "title": str(t.get("title") or T("Son TikTok"))[:120],
                    "author": str(t.get("author") or "")[:60], "cover": cover, "duration": dur})
    return out

def live_cover(c):
    """Couverture encore valable : les liens TikTok signés (x-expires) meurent au bout de quelques jours."""
    c = str(c or "")
    if not c.startswith("https://"):
        return ""
    exp = urllib.parse.parse_qs(urllib.parse.urlsplit(c).query).get("x-expires", [""])[0]
    return "" if exp.isdigit() and int(exp) < time.time() else c

def liked_set(uid):
    if not uid:
        return set()
    return {r.playlist_id for r in q("SELECT playlist_id FROM playlist_likes WHERE user_id=:u", u=uid)}

def pl_summary(p, liked=frozenset()):
    tr = json.loads(p.tracks or "[]")
    return {"id": p.id, "name": p.name, "count": len(tr),
            "preview": [{"title": t.get("title", ""), "cover": live_cover(t.get("cover"))} for t in tr[:4]],
            "username": p.username, "color": p.color or 0, "avatar": p.avatar or "", "pic": p.pic or "",
            "likes": int(p.likes or 0), "liked": p.id in liked, "updated": p.updated, **list_badge(p)}

PL_SELECT = ("SELECT p.id,p.name,p.tracks,p.updated,p.user_id,u.username,u.color,u.avatar,u.email,u.premium_until,u.gift_until,u.cosm,(CASE WHEN COALESCE(u.avatar_img,'')<>'' THEN COALESCE(NULLIF(u.imgv,''),'1') ELSE '' END) AS pic,"
             "(SELECT COUNT(*) FROM playlist_likes l WHERE l.playlist_id=p.id) AS likes "
             "FROM public_playlists p JOIN users u ON u.id=p.user_id ")

def like_escape(s):
    return s.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


@app.after_request
def marque(r):
    r.headers["X-Tiksound"] = "1"
    r.headers["X-Content-Type-Options"] = "nosniff"
    r.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return r


# ── Auth ─────────────────────────────────────────────────────────────────────
@app.get("/api/auth/username")
def check_username():
    u = (request.args.get("u") or "").strip()
    cu = current_user()
    email = (request.args.get("email") or "").strip().lower() or None
    prob = username_problem(u, exclude_email=email, exclude_uid=cu["sub"] if cu else None)
    return jsonify(available=not prob, reason=prob or "")


@app.post("/api/auth/register")
def register():
    d = body()
    email = (d.get("email") or "").strip().lower()
    username = (d.get("username") or "").strip()
    pw = d.get("password") or ""
    if len(email) > 254 or not EMAIL_RE.fullmatch(email):
        return err("Adresse email invalide")
    prob = username_problem(username, exclude_email=email)
    if prob:
        return err(prob, 409, field="username")
    if len(pw) < 8:
        return err("Mot de passe trop court (8 caractères minimum)", field="password")
    if len(pw) > 200:
        return err("Mot de passe trop long")
    if q1("SELECT id FROM users WHERE lower(email)=:e", e=email):
        return err("Un compte existe déjà avec cet email", 409, field="email")
    row = q1("SELECT last_sent FROM codes WHERE email=:e AND purpose='register'", e=email)
    if row and time.time() - row.last_sent < RESEND_COOLDOWN:
        wait = int(RESEND_COOLDOWN - (time.time() - row.last_sent)) + 1
        return err(T("Patiente {s} s avant de redemander un code", s=wait), 429, wait=wait)
    if limited("reg:" + ip(), 8, 3600) or limited(f"code:register:{email}:{ip()}", MAX_CODES_PER_DAY, 86400):
        return err("Trop de tentatives, réessaie plus tard", 429)
    if not MAIL_ON:
        return err("L'envoi d'email n'est pas configuré sur le serveur (ajoute BREVO_API_KEY ou RESEND_API_KEY et MAIL_FROM).", 503)
    code = new_code()
    store_code(email, "register", code, ukey=username.lower(),
               payload=json.dumps({"username": username, "pw_hash": hash_pw(pw), "ref": str(d.get("ref") or "")[:30]}))
    if not mail_code(email, code, "register", username):
        x("DELETE FROM codes WHERE email=:e AND purpose='register'", e=email)
        return err("Impossible d'envoyer l'email de vérification. Réessaie plus tard.", 502)
    return jsonify(ok=True, pending=True, email=email, ttl=CODE_TTL, cooldown=RESEND_COOLDOWN)


@app.post("/api/auth/verify")
def verify():
    if limited("guess:" + ip(), 30, 600):
        return err("Trop de tentatives, réessaie plus tard", 429)
    d = body()
    email = (d.get("email") or "").strip().lower()
    code = re.sub(r"\D", "", str(d.get("code") or ""))
    row = q1("SELECT * FROM codes WHERE email=:e AND purpose='register'", e=email)
    problem = check_code(row, email, "register", code)
    if problem:
        return err(problem)
    data = json.loads(row.payload or "{}")
    username = data.get("username", "")
    if q1("SELECT id FROM users WHERE lower(email)=:e", e=email):
        x("DELETE FROM codes WHERE email=:e AND purpose='register'", e=email)
        return err("Un compte existe déjà avec cet email", 409)
    prob = username_problem(username, exclude_email=email)
    if prob:
        return err("Ce pseudo vient d'être pris. Recommence l'inscription avec un autre pseudo.", 409)
    uid = uuid.uuid4().hex
    try:
        x("INSERT INTO users (id,email,username,pw_hash,color,created,bio,avatar) "
          "VALUES (:id,:e,:u,:h,:c,:t,'','')",
          id=uid, e=email, u=username, h=data["pw_hash"], c=secrets.randbelow(COLORS), t=now_iso())
    except Exception:
        return err("Ce pseudo ou cet email vient d'être utilisé. Recommence.", 409)
    x("DELETE FROM codes WHERE email=:e AND purpose='register'", e=email)
    sponsor = q1("SELECT id FROM users WHERE lower(username)=:u", u=str(data.get("ref") or "").lower()) if data.get("ref") else None
    if sponsor and sponsor.id != uid:
        x("UPDATE users SET ref_by=:r WHERE id=:u", r=sponsor.id, u=uid)
    log.info("Nouveau compte vérifié : %s", username)
    return login_response(q1("SELECT * FROM users WHERE id=:id", id=uid), 201)


@app.post("/api/auth/resend")
def resend():
    d = body()
    email = (d.get("email") or "").strip().lower()
    purpose = "reset" if d.get("purpose") == "reset" else "register"
    row = q1("SELECT * FROM codes WHERE email=:e AND purpose=:p", e=email, p=purpose)
    if not row:
        if purpose == "reset":
            return jsonify(ok=True, cooldown=RESEND_COOLDOWN)
        return err("Aucune inscription en attente pour cet email. Recommence l'inscription.", 404)
    if time.time() - row.last_sent < RESEND_COOLDOWN:
        wait = int(RESEND_COOLDOWN - (time.time() - row.last_sent)) + 1
        return err(T("Patiente {s} s avant de redemander un code", s=wait), 429, wait=wait)
    if limited("resend:" + ip(), 10, 3600) or limited(f"code:{purpose}:{email}:{ip()}", MAX_CODES_PER_DAY, 86400):
        return err("Trop de demandes, réessaie plus tard", 429)
    code = new_code()
    x("UPDATE codes SET code_hash=:h, expires=:x, attempts=0, last_sent=:t WHERE email=:e AND purpose=:p",
      h=code_hash(email, purpose, code), x=time.time() + CODE_TTL, t=time.time(), e=email, p=purpose)
    username = ""
    if purpose == "register":
        try: username = json.loads(row.payload or "{}").get("username", "")
        except Exception: pass
    if not mail_code(email, code, purpose, username):
        return err("Impossible d'envoyer l'email. Réessaie plus tard.", 502)
    return jsonify(ok=True, cooldown=RESEND_COOLDOWN)


@app.post("/api/auth/login")
def login():
    d = body()
    em = (d.get("email") or "").strip().lower()
    pw = d.get("password") or ""
    if limited("login:" + ip(), 20, 600) or limited("login:" + em, 10, 600):
        return err("Trop de tentatives. Réessaie dans quelques minutes.", 429)
    row = q1("SELECT * FROM users WHERE lower(email)=:e", e=em)
    if not row:
        p = q1("SELECT payload FROM codes WHERE email=:e AND purpose='register' AND expires>:n", e=em, n=time.time())
        if p:
            try:
                if verify_pw(pw, json.loads(p.payload).get("pw_hash", ""))[0]:
                    return err("Ton compte n'est pas encore vérifié. Entre le code reçu par email.", 403, needVerify=True)
            except Exception:
                pass
        return err("Email ou mot de passe incorrect", 401)
    ok, rehash = verify_pw(pw, row.pw_hash)
    if not ok:
        return err("Email ou mot de passe incorrect", 401)
    if rehash:
        x("UPDATE users SET pw_hash=:h WHERE id=:id", h=hash_pw(pw), id=row.id)
    return login_response(row)


@app.post("/api/auth/forgot")
def forgot():
    email = (body().get("email") or "").strip().lower()
    if not EMAIL_RE.fullmatch(email):
        return err("Adresse email invalide")
    if limited("forgot:" + ip(), 8, 3600):
        return err("Trop de demandes, réessaie plus tard", 429)
    user = q1("SELECT username FROM users WHERE lower(email)=:e", e=email)
    if user:
        row = q1("SELECT last_sent FROM codes WHERE email=:e AND purpose='reset'", e=email)
        if (not row or time.time() - row.last_sent >= RESEND_COOLDOWN) and not limited(f"code:reset:{email}:{ip()}", MAX_CODES_PER_DAY, 86400):
            code = new_code()
            store_code(email, "reset", code)
            mail_code(email, code, "reset", user.username)
    return jsonify(ok=True, cooldown=RESEND_COOLDOWN)


@app.post("/api/auth/reset")
def reset_pw():
    if limited("guess:" + ip(), 30, 600):
        return err("Trop de tentatives, réessaie plus tard", 429)
    d = body()
    email = (d.get("email") or "").strip().lower()
    code = re.sub(r"\D", "", str(d.get("code") or ""))
    pw = d.get("password") or ""
    if len(pw) < 8:
        return err("Mot de passe trop court (8 caractères minimum)")
    row = q1("SELECT * FROM codes WHERE email=:e AND purpose='reset'", e=email)
    problem = check_code(row, email, "reset", code)
    if problem:
        return err(problem)
    user = q1("SELECT * FROM users WHERE lower(email)=:e", e=email)
    if not user:
        return err("Compte introuvable", 404)
    x("UPDATE users SET pw_hash=:h, sess_v=COALESCE(sess_v,0)+1 WHERE id=:id", h=hash_pw(pw), id=user.id)   # ferme les autres sessions
    x("DELETE FROM codes WHERE email=:e AND purpose='reset'", e=email)
    return login_response(q1("SELECT * FROM users WHERE id=:id", id=user.id))


@app.post("/api/auth/logout")
def logout():
    resp = make_response(jsonify(ok=True))
    resp.delete_cookie("tk_sess")
    return resp


@app.get("/api/auth/me")
def me():
    u = current_user()
    if not u:
        return err("Non authentifié", 401)
    row = q1("SELECT * FROM users WHERE id=:id", id=u["sub"])
    if not row:
        return err("Utilisateur introuvable", 404)
    try:
        GIFTS["wave_tick"](row)                      # Wave offert : crédits du mois versés à la première visite
        row = q1("SELECT * FROM users WHERE id=:id", id=u["sub"])
    except Exception:
        log.exception("Crédits Wave : échec")
    return jsonify(user_json(row))


@app.patch("/api/auth/me")
def update_me():
    u, e = require_auth()
    if e: return e
    d = body()
    fields, params = [], {"id": u["sub"]}
    if "color" in d:
        try: params["color"] = int(d["color"]) % COLORS
        except Exception: return err("Couleur invalide")
        fields.append("color=:color")
    if "bio" in d:
        fields.append("bio=:bio"); params["bio"] = re.sub(r"\s+", " ", str(d["bio"] or "")).strip()[:160]
    if "avatar" in d:
        av = str(d["avatar"] or "").strip()
        if len(av) > 8 or re.search(r"[<>&\"'A-Za-z0-9\s]", av):
            return err("Avatar invalide")
        fields.append("avatar=:avatar"); params["avatar"] = av
    if "accent" in d:
        ac = str(d["accent"] or "").strip()
        if ac and not HEX_RE.match(ac): return err("Couleur invalide")
        fields.append("accent=:accent"); params["accent"] = ac.lower()
    if "bcolor" in d:
        bc = str(d["bcolor"] or "").strip()
        if bc and not HEX_RE.match(bc): return err("Couleur invalide")
        fields.append("banner_color=:bcolor"); params["bcolor"] = bc.lower()
    if "cos" in d:
        mine = owned_values(q, u["sub"])
        cos = clean_cos(d["cos"], mine)
        if any((k, v) not in mine for k, v in cos.items() if k not in ("hb", "bo")):
            me_row = q1("SELECT * FROM users WHERE id=:id", id=u["sub"])
            if not (me_row and premium_state(me_row)["premium"]):
                return err("Les cosmétiques sont réservés à Wave", 403)
        fields.append("cosm=:cosm"); params["cosm"] = json.dumps(cos, ensure_ascii=False)
    if d.get("friend_policy") in ("everyone", "nobody"):
        fields.append("friend_policy=:fp"); params["fp"] = d["friend_policy"]
    if isinstance(d.get("notif_off"), list):
        fields.append("notif_off=:no")
        params["no"] = ",".join(k for k in d["notif_off"] if k in ("follow", "friend_request", "friend_accept", "post", "comment", "mention", "pl_add", "guestbook"))
    if "pmusic" in d:
        pm = str(d.get("pmusic") or "")[:64]
        if pm and not q1("SELECT 1 FROM posts WHERE id=:i AND user_id=:u", i=pm, u=u["sub"]):
            return err("Choisis un de tes sons publiés", 400)
        fields.append("pmusic=:pm"); params["pm"] = pm
    if isinstance(d.get("wish"), list):          # liste de souhaits : objets ou packs de la boutique, 30 au plus
        ok = set(christmas_shop.ITEMS) - set(christmas_shop.EVENT_ITEMS) | set(christmas_shop.PACKS)
        wish = list(dict.fromkeys(i for i in d["wish"] if isinstance(i, str) and i in ok))[:30]
        fields.append("wish=:wish"); params["wish"] = json.dumps(wish)
    for key in ("np_off", "lb_off", "gb_off"):
        if key in d:
            fields.append(f"{key}=:{key}"); params[key] = 1 if d[key] else 0
    if "status" in d:
        fields.append("status=:status"); params["status"] = re.sub(r"\s+", " ", str(d["status"] or "")).strip()[:40]
    for key, col, limit, glimit in (("pic", "avatar_img", 220_000, 1_400_000), ("ban", "banner_img", 650_000, 1_900_000)):
        if key in d:
            v = d[key]
            gif = isinstance(v, str) and v.startswith("data:image/gif;")
            if v in (None, "", False):
                v = ""
            elif not isinstance(v, str) or len(v) > (glimit if gif else limit) or not IMG_RE.match(v):
                return err("Image invalide ou trop lourde")
            elif gif and base64.b64decode(v.split(",", 1)[1][:16] + "==")[:4] != b"GIF8":
                return err("Image invalide ou trop lourde")
            elif gif and not premium_state(q1("SELECT * FROM users WHERE id=:id", id=u["sub"]))["premium"]:
                return err("Les GIF animés sont réservés à Wave", 403)
            fields.append(f"{col}=:{col}"); params[col] = v
            params["imgv"] = f"{time.time():.0f}"
    if "imgv" in params:
        fields.append("imgv=:imgv")
    if "ui" in d:
        ui = clean_ui(d["ui"], owned_values(q, u["sub"]))
        fields.append("ui=:ui"); params["ui"] = json.dumps(ui)
        fields.append("ui_v=:ui_v"); params["ui_v"] = f"{time.time():.3f}"
    new_name = None
    if "username" in d:
        new_name = str(d["username"] or "").strip()
        prob = username_problem(new_name, exclude_uid=u["sub"])
        if prob:
            return err(prob, 409)
        fields.append("username=:username"); params["username"] = new_name
    if fields:
        try:
            x(f"UPDATE users SET {','.join(fields)} WHERE id=:id", **params)
        except Exception:
            return err("Ce pseudo est déjà pris", 409)
    row = q1("SELECT * FROM users WHERE id=:id", id=u["sub"])
    return login_response(row) if new_name else jsonify(ok=True, **user_json(row))


@app.get("/api/img/<username>/<kind>")
def user_img(username, kind):
    col = {"a": "avatar_img", "b": "banner_img"}.get(kind)
    if not col:
        return "", 404
    row = q1(f"SELECT {col} AS img, email, premium_until, gift_until FROM users WHERE lower(username)=:u", u=username.lower())
    m = re.match(r"^data:(image/(?:jpeg|png|webp|gif));base64,(.+)$", (row.img if row else "") or "")
    if not m or (m.group(1) == "image/gif" and not premium_state(row)["premium"]):   # GIF animé : seulement pendant Wave
        return "", 404
    resp = make_response(base64.b64decode(m.group(2)))
    resp.headers["Content-Type"] = m.group(1)
    resp.headers["Cache-Control"] = "public, max-age=31536000, immutable"
    return resp


@app.delete("/api/auth/me")
def delete_me():
    u, e = require_auth()
    if e: return e
    row = q1("SELECT * FROM users WHERE id=:id", id=u["sub"])
    if not verify_pw(body().get("password") or "", row.pw_hash)[0]:
        return err("Mot de passe incorrect", 403)
    # Un abonnement Stripe ne doit jamais survivre au compte : on le résilie d'abord, et on garde le compte si ça échoue.
    sid = str(getattr(row, "stripe_sub_id", "") or "")
    if sid and (getattr(row, "plan_status", "") or "") not in ("canceled", "incomplete_expired"):
        if not STRIPE_KEY:                   # Stripe injoignable : on ne peut pas résilier, donc on garde le compte
            return err("Impossible de résilier ton abonnement pour le moment : ton compte n'a pas été supprimé. Réessaie dans un instant.", 503)
        try:
            stripe_cancel_subscription(sid)
        except Exception as e1:
            try:
                gone = str(stripe_get_subscription(sid).get("status")) in ("canceled", "incomplete_expired")
            except Exception:
                gone = False
            if not gone:
                log.error("Résiliation Stripe impossible pour %s : %s", sid, e1)
                return err("Impossible de résilier ton abonnement pour le moment : ton compte n'a pas été supprimé. Réessaie dans un instant.", 502)
    with engine.begin() as c:
        p = {"u": row.id}
        c.execute(text("DELETE FROM playlist_likes WHERE user_id=:u"), p)
        c.execute(text("DELETE FROM track_likes WHERE user_id=:u"), p)
        c.execute(text("DELETE FROM post_likes WHERE user_id=:u"), p)
        c.execute(text("DELETE FROM post_likes WHERE post_id IN (SELECT id FROM posts WHERE user_id=:u)"), p)
        c.execute(text("DELETE FROM posts WHERE user_id=:u"), p)
        c.execute(text("DELETE FROM playlist_likes WHERE playlist_id IN (SELECT id FROM public_playlists WHERE user_id=:u)"), p)
        c.execute(text("DELETE FROM public_playlists WHERE user_id=:u"), p)
        c.execute(text("DELETE FROM libraries WHERE user_id=:u"), p)
        c.execute(text("DELETE FROM spotify_import_tokens WHERE user_id=:u"), p)
        c.execute(text("DELETE FROM theme_orders WHERE user_id=:u"), p)
        c.execute(text("DELETE FROM partner_pending WHERE user_id=:u"), p)
        # cadeaux en attente pour cette personne : l'expéditeur récupère ses crédits (comme un refus)
        for g in c.execute(text("SELECT id,sender,cost FROM gifts WHERE recipient=:u AND status='pending'"), p).fetchall():
            if c.execute(text("UPDATE gifts SET status='refused' WHERE id=:i AND status='pending'"), {"i": g.id}).rowcount == 1 and g.cost:
                CHRISTMAS_GRANT(c, g.sender, g.cost, "remboursement cadeau")
        for sql in ("DELETE FROM follows WHERE follower=:u OR followee=:u",
                    "DELETE FROM friendships WHERE requester=:u OR addressee=:u",
                    "DELETE FROM blocks WHERE blocker=:u OR blocked=:u",
                    "DELETE FROM notifications WHERE user_id=:u OR actor=:u"):
            c.execute(text(sql), p)
        c.execute(text("DELETE FROM users WHERE id=:u"), p)
    resp = make_response(jsonify(ok=True))
    resp.delete_cookie("tk_sess")
    return resp


# ── Utilisateurs / recherche / feed ──────────────────────────────────────────
@app.get("/api/users/search")
def search_users():
    s = (request.args.get("q") or "").strip()
    if len(s) < 2: return jsonify(users=[])
    rows = q("SELECT id,username,color,avatar,email,premium_until,gift_until,cosm," + "(CASE WHEN COALESCE(avatar_img,'')<>'' THEN COALESCE(NULLIF(imgv,''),'1') ELSE '' END) AS pic" + " FROM users WHERE lower(username) LIKE :q ESCAPE '\\' LIMIT 20",
             q=f"%{like_escape(s.lower())}%")
    return jsonify(users=[{"id": r.id, "username": r.username, "color": r.color or 0, "avatar": r.avatar or "", "pic": r.pic or "", **list_badge(r)} for r in rows])


@app.get("/api/search")
def search_all():
    s = (request.args.get("q") or "").strip()[:60]
    if len(s) < 2: return jsonify(users=[], playlists=[])
    pat = f"%{like_escape(s.lower())}%"
    users = q("SELECT id,username,color,avatar,bio,email,premium_until,gift_until,cosm,(CASE WHEN COALESCE(avatar_img,'')<>'' THEN COALESCE(NULLIF(imgv,''),'1') ELSE '' END) AS pic,"
              "(SELECT COUNT(*) FROM public_playlists p WHERE p.user_id=users.id AND p.tracks <> '[]') AS n "
              "FROM users WHERE lower(username) LIKE :q ESCAPE '\\' ORDER BY length(username) LIMIT 20", q=pat)
    pls = q(PL_SELECT + "WHERE lower(p.name) LIKE :q ESCAPE '\\' AND p.tracks <> '[]' ORDER BY likes DESC, p.updated DESC LIMIT 24", q=pat)
    cu = current_user()
    lk = liked_set(cu["sub"] if cu else None)
    return jsonify(users=[{"id": r.id, "username": r.username, "color": r.color or 0, "avatar": r.avatar or "", "pic": r.pic or "",
                           "bio": r.bio or "", "playlists": int(r.n or 0), **list_badge(r)} for r in users],
                   playlists=[pl_summary(p, lk) for p in pls])


@app.get("/api/feed")
def feed():
    cu = current_user()
    lk = liked_set(cu["sub"] if cu else None)
    top = q(PL_SELECT + "WHERE p.tracks <> '[]' ORDER BY likes DESC, p.updated DESC LIMIT 12")
    recent = q(PL_SELECT + "WHERE p.tracks <> '[]' ORDER BY p.updated DESC LIMIT 12")
    users = q("SELECT id,username,color,avatar,bio,email,premium_until,gift_until,cosm,(CASE WHEN COALESCE(avatar_img,'')<>'' THEN COALESCE(NULLIF(imgv,''),'1') ELSE '' END) AS pic,"
              "(SELECT COUNT(*) FROM public_playlists p WHERE p.user_id=users.id AND p.tracks <> '[]') AS n "
              "FROM users ORDER BY COALESCE(created,'') DESC LIMIT 12")
    stats = q1("SELECT (SELECT COUNT(*) FROM users) AS u, (SELECT COUNT(*) FROM public_playlists WHERE tracks <> '[]') AS p")
    since = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(time.time() - 7 * 86400))
    hot = q("SELECT * FROM (SELECT p.id,p.name,p.tracks,p.updated,p.user_id,u.username,u.color,u.avatar,u.email,u.premium_until,u.gift_until,u.cosm,"
            "(CASE WHEN COALESCE(u.avatar_img,'')<>'' THEN COALESCE(NULLIF(u.imgv,''),'1') ELSE '' END) AS pic,"
            "(SELECT COUNT(*) FROM playlist_likes l WHERE l.playlist_id=p.id) AS likes,"
            "(SELECT COUNT(*) FROM playlist_likes l WHERE l.playlist_id=p.id AND l.created>=:s) AS week "
            "FROM public_playlists p JOIN users u ON u.id=p.user_id WHERE p.tracks <> '[]' "
            "AND p.id IN (SELECT playlist_id FROM playlist_likes WHERE created>=:s)) t "
            "WHERE week > 0 ORDER BY week DESC, likes DESC LIMIT 8", s=since)
    trend = [dict(pl_summary(p, lk), week=int(p.week or 0)) for p in hot]
    return jsonify(top=[pl_summary(p, lk) for p in top], recent=[pl_summary(p, lk) for p in recent], trend=trend,
                   users=[{"id": r.id, "username": r.username, "color": r.color or 0, "avatar": r.avatar or "", "pic": r.pic or "",
                           "bio": r.bio or "", "playlists": int(r.n or 0), **list_badge(r)} for r in users],
                   stats={"users": int(stats.u or 0), "playlists": int(stats.p or 0)})


@app.get("/api/users/<username>")
def get_user(username):
    row = q1("SELECT id,email,username,color,avatar,bio,created,avatar_img,banner_img,imgv,accent,status,banner_color,cosm,premium_until,gift_until,np,np_at,np_off,pmusic,daily_streak,wish,gb_off FROM users WHERE lower(username)=:u", u=username.lower())
    if not row: return err("Utilisateur introuvable", 404)
    cu = current_user()
    lk = liked_set(cu["sub"] if cu else None)
    pls = q(PL_SELECT + "WHERE p.user_id=:uid ORDER BY p.updated DESC", uid=row.id)
    playlists = []
    for p in pls:
        tr = json.loads(p.tracks or "[]")
        if not tr: continue
        s = pl_summary(p, lk)
        s["tracks"] = [dict(t, cover=live_cover(t.get("cover"))) for t in tr]
        playlists.append(s)
    pub = user_json(row, private=False)
    prow = q(POST_SELECT + "WHERE p.user_id=:uid ORDER BY p.created DESC, p.id DESC LIMIT 60", uid=row.id)
    posts = with_extras([post_json(r, cu, post_likes_of(cu, prow)) for r in prow], cu)
    pm = next((p for p in posts if p["id"] == getattr(row, "pmusic", "")), None)
    if pm:                                        # son épinglé : en tête des sons publiés
        posts = [pm] + [p for p in posts if p is not pm]
    pub.update(playlists=playlists, posts=posts, np=COMMUNITY["np_of"](row), pmusic=pm, likes=sum(p["likes"] for p in playlists), **SOCIAL["counts"](row.id),
               relation=SOCIAL["relation"](cu["sub"] if cu else None, row.id))
    return jsonify(pub)


# ── Playlists publiques ──────────────────────────────────────────────────────
@app.get("/api/me/playlists")
def my_playlists():
    u, e = require_auth()
    if e: return e
    rows = q("SELECT id,name,tracks,updated FROM public_playlists WHERE user_id=:u ORDER BY updated DESC", u=u["sub"])
    return jsonify(playlists=[{"id": r.id, "name": r.name, "tracks": json.loads(r.tracks or "[]")} for r in rows])


@app.post("/api/playlists")
def create_playlist():
    u, e = require_auth()
    if e: return e
    d = body()
    nm = str(d.get("name") or "").strip()[:40]
    if not nm: return err("Nom requis")
    n = q1("SELECT COUNT(*) AS n FROM public_playlists WHERE user_id=:u", u=u["sub"]).n
    if n >= MAX_PUBLIC_PLAYLISTS:
        return err(T("Maximum {n} playlists publiques", n=MAX_PUBLIC_PLAYLISTS), 400)
    tracks = clean_tracks(d.get("tracks"))
    pid = uuid.uuid4().hex
    x("INSERT INTO public_playlists (id,user_id,name,tracks,updated) VALUES (:id,:uid,:n,:t,:up)",
      id=pid, uid=u["sub"], n=nm, t=json.dumps(tracks), up=now_iso())
    return jsonify(id=pid, name=nm, tracks=tracks)


@app.put("/api/playlists/<pid>")
def update_playlist(pid):
    u, e = require_auth()
    if e: return e
    row = q1("SELECT user_id FROM public_playlists WHERE id=:pid", pid=pid)
    if not row: return err("Playlist introuvable", 404)
    if row.user_id != u["sub"]: return err("Interdit", 403)
    d = body()
    fields, params = ["updated=:up"], {"pid": pid, "up": now_iso()}
    if "name" in d:
        nm = str(d["name"] or "").strip()[:40]
        if not nm: return err("Nom requis")
        fields.append("name=:name"); params["name"] = nm
    if "tracks" in d:
        fields.append("tracks=:tracks"); params["tracks"] = json.dumps(clean_tracks(d["tracks"]))
    x(f"UPDATE public_playlists SET {','.join(fields)} WHERE id=:pid", **params)
    return jsonify(ok=True)


@app.delete("/api/playlists/<pid>")
def delete_playlist(pid):
    u, e = require_auth()
    if e: return e
    row = q1("SELECT user_id FROM public_playlists WHERE id=:pid", pid=pid)
    if not row: return err("Playlist introuvable", 404)
    if row.user_id != u["sub"]: return err("Interdit", 403)
    with engine.begin() as c:
        c.execute(text("DELETE FROM playlist_likes WHERE playlist_id=:pid"), {"pid": pid})
        c.execute(text("DELETE FROM playlist_collab WHERE playlist_id=:pid"), {"pid": pid})
        c.execute(text("DELETE FROM playlist_adds WHERE playlist_id=:pid"), {"pid": pid})
        c.execute(text("DELETE FROM public_playlists WHERE id=:pid"), {"pid": pid})
    return jsonify(ok=True)


@app.get("/api/playlists/<pid>")
def get_playlist(pid):
    row = q1(PL_SELECT + "WHERE p.id=:pid", pid=pid)
    if not row: return err("Playlist introuvable", 404)
    cu = current_user()
    s = pl_summary(row, liked_set(cu["sub"] if cu else None))
    tr = json.loads(row.tracks or "[]")
    urls = list({t.get("url") for t in tr if t.get("url")})
    counts, mine_l = {}, set()
    if urls:
        with engine.connect() as c:
            for r in c.execute(text("SELECT url, COUNT(*) AS n FROM track_likes WHERE url IN :us GROUP BY url")
                               .bindparams(bindparam("us", expanding=True)), {"us": urls}):
                counts[r[0]] = int(r[1])
            if cu:
                for r in c.execute(text("SELECT url FROM track_likes WHERE user_id=:u AND url IN :us")
                                   .bindparams(bindparam("us", expanding=True)), {"u": cu["sub"], "us": urls}):
                    mine_l.add(r[0])
    for t in tr:
        t["cover"] = live_cover(t.get("cover"))
        t["likes"] = counts.get(t.get("url"), 0)
        t["liked"] = t.get("url") in mine_l
    s["tracks"] = tr
    s["mine"] = bool(cu and cu["sub"] == row.user_id)
    s.update(COMMUNITY["collab_of"](pid, cu["sub"] if cu else None))
    return jsonify(s)


@app.post("/api/playlists/<pid>/like")
def like_playlist(pid):
    u, e = require_auth()
    if e: return e
    if not q1("SELECT id FROM public_playlists WHERE id=:p", p=pid):
        return err("Playlist introuvable", 404)
    if q1("SELECT user_id FROM playlist_likes WHERE user_id=:u AND playlist_id=:p", u=u["sub"], p=pid):
        x("DELETE FROM playlist_likes WHERE user_id=:u AND playlist_id=:p", u=u["sub"], p=pid)
        liked = False
    else:
        try: x("INSERT INTO playlist_likes (user_id,playlist_id,created) VALUES (:u,:p,:t)", u=u["sub"], p=pid, t=now_iso())
        except Exception: pass
        liked = True
    n = q1("SELECT COUNT(*) AS n FROM playlist_likes WHERE playlist_id=:p", p=pid).n
    return jsonify(liked=liked, likes=int(n))


@app.post("/api/tracks/like")
def like_track():
    u, e = require_auth()
    if e: return e
    url = str(body().get("url") or "")[:500]
    if not ok_url(url):
        return err("Son invalide")
    if limited("tlike:" + u["sub"], 120, 600):
        return err("Trop d'actions, patiente un peu", 429)
    if q1("SELECT 1 AS o FROM track_likes WHERE user_id=:u AND url=:l", u=u["sub"], l=url):
        x("DELETE FROM track_likes WHERE user_id=:u AND url=:l", u=u["sub"], l=url)
        liked = False
    else:
        try: x("INSERT INTO track_likes (user_id,url,created) VALUES (:u,:l,:t)", u=u["sub"], l=url, t=now_iso())
        except Exception: pass
        liked = True
    n = q1("SELECT COUNT(*) AS n FROM track_likes WHERE url=:l", l=url).n
    return jsonify(liked=liked, likes=int(n))


# ── Sons publiés (indépendants, hors playlists) ──────────────────────────────
POST_SELECT = ("SELECT p.id,p.user_id,p.url,p.title,p.author,p.cover,p.duration,p.created,p.edit,u.username,u.color,u.avatar,u.email,u.premium_until,u.gift_until,u.cosm,(CASE WHEN COALESCE(u.avatar_img,'')<>'' THEN COALESCE(NULLIF(u.imgv,''),'1') ELSE '' END) AS pic,"
               "(SELECT COUNT(*) FROM post_likes l WHERE l.post_id=p.id) AS likes "
               "FROM posts p JOIN users u ON u.id=p.user_id ")

def post_likes_of(cu, rows):
    """Les sons de cette page que le membre connecté aime : une seule requête."""
    if not (cu and rows):
        return set()
    with engine.connect() as c:
        return {r[0] for r in c.execute(text("SELECT post_id FROM post_likes WHERE user_id=:u AND post_id IN :ids")
                                       .bindparams(bindparam("ids", expanding=True)), {"u": cu["sub"], "ids": [r.id for r in rows]})}

def with_extras(posts, cu):
    ex = COMMUNITY["extras"]([p["id"] for p in posts], cu["sub"] if cu else None)
    for p in posts:
        p.update(ex.get(p["id"], {}))
    return posts


def post_json(r, cu, mine):
    result = {"id": r.id, "url": r.url, "title": r.title or T("Son TikTok"), "author": r.author or "", "cover": live_cover(r.cover),
              "duration": r.duration or 0, "created": r.created, "username": r.username, "color": r.color or 0, "pic": r.pic or "",
              "likes": int(r.likes or 0), "liked": r.id in mine, "mine": bool(cu and cu["sub"] == r.user_id), **list_badge(r)}
    result.update(published_audio(r.edit))
    return result


def published_audio(raw):
    if not raw:
        return {}
    try:
        edit = json.loads(raw)
    except (TypeError, ValueError):
        return {}
    if not isinstance(edit, dict) or not isinstance(edit.get("fx"), dict):
        return {}
    key = edit.get("key")
    if not isinstance(key, str) or not re.fullmatch(r"audio/[0-9a-f]{40}\.mp3", key):
        return {}
    return {"publishedFx": edit["fx"], "remote": "/api/media/" + key}



@app.get("/api/posts/<pid>")
def get_post(pid):
    rows = q(POST_SELECT + "WHERE p.id=:i", i=pid)
    if not rows:
        return err("Publication introuvable", 404)
    cu = current_user()
    return jsonify(with_extras([post_json(rows[0], cu, post_likes_of(cu, rows))], cu)[0])


@app.get("/api/posts")
def list_posts():
    try: off = max(0, int(request.args.get("offset", 0)))
    except Exception: off = 0
    n = 20
    cu = current_user()
    if request.args.get("following") and cu:
        rows = q(POST_SELECT + "WHERE p.user_id IN (SELECT followee FROM follows WHERE follower=:me) "
                 "ORDER BY p.created DESC, p.id DESC LIMIT :n OFFSET :o", me=cu["sub"], n=n + 1, o=off)
    else:
        rows = q(POST_SELECT + "ORDER BY p.created DESC, p.id DESC LIMIT :n OFFSET :o", n=n + 1, o=off)
    more = len(rows) > n
    rows = rows[:n]
    mine = post_likes_of(cu, rows)
    return jsonify(more=more, posts=with_extras([post_json(r, cu, mine) for r in rows], cu))


REC_N = 20

def _seeds(v, n, lo=2):
    out = []
    for s in (v if isinstance(v, list) else [])[:n * 3]:
        s = str(s or "").strip().lower()[:40] if isinstance(s, str) else ""
        if len(s) >= lo and s not in out:
            out.append(s)
        if len(out) >= n:
            break
    return out

@app.post("/api/recs")
def recs():
    """« Pour toi » et radio : sons publiés et playlists publiques proches des artistes / mots envoyés.
    Rien de ce qui est envoyé n'est enregistré. Sans graine (bibliothèque vide) : score 0 partout = tendances."""
    if limited("recs:" + ip(), 60, 600):
        return err("Trop d'actions, patiente un peu", 429)
    b = body()
    artists, words = _seeds(b.get("artists"), 10), _seeds(b.get("words"), 12, 3)
    raw_ex = b.get("exclude") if isinstance(b.get("exclude"), list) else []
    ex = [""] + [str(u)[:500] for u in raw_ex[:200]]          # "" : jamais de liste vide dans NOT IN (le shim de test en ferait NULL)
    off, n = to_int(b.get("offset"), 0, 0, 1000), to_int(b.get("n"), REC_N, 1, REC_N)
    # shortcut: score recalculé par LIKE sur toute la table posts à chaque appel ; suffisant jusqu'à ~50 000 sons, au-delà précalculer
    parts, p = [], {"ex": ex, "n": n + 1, "o": off}
    for i, a in enumerate(artists):
        p[f"a{i}"], p[f"al{i}"] = a, f"%{like_escape(a)}%"
        parts.append(f"(CASE WHEN lower(COALESCE(t.author,''))=:a{i} THEN 3 "
                     f"WHEN lower(COALESCE(t.title,'')||' '||COALESCE(t.author,'')) LIKE :al{i} ESCAPE '\\' THEN 2 ELSE 0 END)")
    for i, w in enumerate(words):
        p[f"w{i}"] = f"%{like_escape(w)}%"
        parts.append(f"(CASE WHEN lower(COALESCE(t.title,'')) LIKE :w{i} ESCAPE '\\' THEN 1 ELSE 0 END)")
    sql = (f"SELECT t.*, ({' + '.join(parts) or '0'}) AS score FROM (" + POST_SELECT + "WHERE p.url NOT IN :ex) t "
           "ORDER BY score DESC, likes DESC, created DESC, id DESC LIMIT :n OFFSET :o")
    with engine.connect() as c:
        rows = c.execute(text(sql).bindparams(bindparam("ex", expanding=True)), p).fetchall()
    more, rows = len(rows) > n, rows[:n]
    cu = current_user()
    pls = []
    if off == 0 and (artists or words):
        pp, pparts = {"me": cu["sub"] if cu else ""}, []
        for i, a in enumerate(artists):     # morceaux rangés en JSON (json.dumps) : on cherche le champ artiste exact
            pp[f"a{i}"] = f'%"author": "{like_escape(json.dumps(a)[1:-1])}"%'
            pparts.append(f"(CASE WHEN lower(t.tracks) LIKE :a{i} ESCAPE '\\' THEN 2 ELSE 0 END)")
        for i, w in enumerate(words):
            pp[f"w{i}"] = f"%{like_escape(w)}%"
            pparts.append(f"(CASE WHEN lower(t.name) LIKE :w{i} ESCAPE '\\' THEN 2 ELSE 0 END)")
        pls = [r for r in q(f"SELECT t.*, ({' + '.join(pparts)}) AS score FROM (" + PL_SELECT +
                            "WHERE p.tracks <> '[]' AND p.user_id <> :me) t ORDER BY score DESC, likes DESC, updated DESC LIMIT 8", **pp)
               if r.score > 0]
    mine, lk = post_likes_of(cu, rows), (liked_set(cu["sub"]) if cu and pls else set())
    # JSON écrit à la main (post_json / pl_summary) : l'e-mail lu par list_badge ne sort jamais
    return jsonify(mode="match" if rows and rows[0].score > 0 else "trend", more=more,
                   posts=with_extras([post_json(r, cu, mine) for r in rows], cu), playlists=[pl_summary(r, lk) for r in pls])


def editable_audio_key(track_url, remote):
    """Require a stored original for the given source, never a third-party URL."""
    if not R2_OK or not TT_RE.match(track_url):
        return None
    key = "audio/" + hashlib.sha1(track_url.encode()).hexdigest() + ".mp3"
    base_url = os.environ.get("R2_PUBLIC_URL", "").rstrip("/")
    if not base_url or remote != base_url + "/" + key:
        return None
    try:
        meta = s3().head_object(Bucket=os.environ["R2_BUCKET"], Key=key)
        if meta.get("ContentLength", 0) > 0:
            return key
    except Exception:
        log.warning("Source audio indisponible pour une publication modifiée")
    return None


@app.post("/api/posts")
def create_post():
    u, e = require_auth()
    if e: return e
    request_data = body()
    tr = clean_tracks([request_data])
    if not tr:
        return err("Son invalide (lien TikTok requis)")
    t = tr[0]
    old = q1("SELECT id FROM posts WHERE user_id=:u AND url=:l", u=u["sub"], l=t["url"])
    if old:
        return jsonify(id=old.id, already=True)
    if limited("post:" + u["sub"], 60, 3600):
        return err("Trop de publications, réessaie plus tard", 429)
    if q1("SELECT COUNT(*) AS n FROM posts WHERE user_id=:u", u=u["sub"]).n >= 1000:
        return err("Maximum 1000 sons publiés", 400)
    edit = ""
    fx = clean_audio_fx(request_data.get("fx"))
    if fx:
        if request_data.get("edit_authorized") is not True:
            return err("Confirme que tu as le droit de modifier et publier ce son")
        key = editable_audio_key(t["url"], request_data.get("remote"))
        if not key:
            return err("Pour publier un son modifié, ajoute d’abord une source audio autorisée au stockage en ligne")
        edit = json.dumps({"fx": fx, "key": key})
    pid = uuid.uuid4().hex
    x("INSERT INTO posts (id,user_id,url,title,author,cover,duration,created,edit) VALUES (:i,:u,:l,:t,:a,:c,:d,:n,:ed)",
      i=pid, u=u["sub"], l=t["url"], t=t["title"], a=t["author"], c=t["cover"], d=t["duration"], n=now_iso(), ed=edit)
    SOCIAL["notify_post"](u["sub"], pid)
    return jsonify(id=pid)


@app.delete("/api/posts/<pid>")
def delete_post(pid):
    u, e = require_auth()
    if e: return e
    row = q1("SELECT user_id FROM posts WHERE id=:i", i=pid)
    if not row: return err("Introuvable", 404)
    if row.user_id != u["sub"]: return err("Interdit", 403)
    x("DELETE FROM post_likes WHERE post_id=:i", i=pid)
    x("DELETE FROM posts WHERE id=:i", i=pid)
    return jsonify(ok=True)


@app.post("/api/posts/<pid>/like")
def like_post(pid):
    u, e = require_auth()
    if e: return e
    if not q1("SELECT id FROM posts WHERE id=:i", i=pid):
        return err("Introuvable", 404)
    if limited("plike:" + u["sub"], 120, 600):
        return err("Trop d'actions, patiente un peu", 429)
    if q1("SELECT 1 AS o FROM post_likes WHERE user_id=:u AND post_id=:i", u=u["sub"], i=pid):
        x("DELETE FROM post_likes WHERE user_id=:u AND post_id=:i", u=u["sub"], i=pid)
        liked = False
    else:
        try: x("INSERT INTO post_likes (user_id,post_id,created) VALUES (:u,:i,:t)", u=u["sub"], i=pid, t=now_iso())
        except Exception: pass
        liked = True
    n = q1("SELECT COUNT(*) AS n FROM post_likes WHERE post_id=:i", i=pid).n
    return jsonify(liked=liked, likes=int(n))


# ── Bibliothèque synchronisée entre appareils ────────────────────────────────
FX_RATES = {"1", "0.75", "1.25", "1.5", "2", "slowed", "spedup", "uslow", "uspeed", "slowrev", "nightcore", "daycore", "chipmunk", "vapor"}
FX_EQS = {"flat", "bass", "voice", "bassmax", "treble", "warm", "lofi", "night", "water", "concert", "radio", "custom"}


def clean_audio_fx(raw):
    if not isinstance(raw, dict):
        return {}
    fx = {}
    for field, choices in (("rate", FX_RATES), ("eq", FX_EQS)):
        value = raw.get(field)
        if isinstance(value, str) and value in choices:
            fx[field] = value
    modes = raw.get("eqs")
    if isinstance(modes, list):
        valid = list(dict.fromkeys(mode for mode in modes[:32] if isinstance(mode, str) and mode != "flat" and mode in FX_EQS))
        if valid:
            fx["eq"] = valid[-1]
            if len(valid) > 1:
                fx["eqs"] = valid
    if isinstance(raw.get("eqc"), dict):
        fx["eqc"] = {k: to_int(raw["eqc"].get(k), 0, -12, 12) for k in ("b", "m", "t")}
    for field in ("rev", "dist"):
        if field in raw:
            fx[field] = to_int(raw[field], 0, 0, 100)
    if raw.get("d8"):
        fx["d8"] = 1
    return fx


def clean_library(d):
    d = d if isinstance(d, dict) else {}
    r2 = os.environ.get("R2_PUBLIC_URL", "").rstrip("/")
    tracks, seen = [], set()
    raw_t = d.get("tracks") if isinstance(d.get("tracks"), list) else []
    for t in raw_t[:1500]:
        if not isinstance(t, dict):
            continue
        url = str(t.get("url") or "")[:500]
        if not ok_url(url) or url in seen:
            continue
        seen.add(url)
        remote = str(t.get("remote") or "")[:500]
        if not (r2 and remote.startswith(r2 + "/")):
            remote = ""
        try: dur = max(0, min(int(float(t.get("duration") or 0)), 36000))
        except Exception: dur = 0
        try: added = max(0, int(float(t.get("added") or 0)))
        except Exception: added = 0
        item = {"url": url, "title": str(t.get("title") or "Son TikTok")[:120],
                "author": str(t.get("author") or "")[:60], "duration": dur,
                "fav": bool(t.get("fav")), "added": added, "remote": remote}
        cover = t.get("cover")
        if isinstance(cover, str) and cover.startswith("https://"):
            item["cover"] = cover[:500]
        if isinstance(t.get("fx"), dict):
            item["fx"] = clean_audio_fx(t["fx"])
        if t.get("last"):
            item["last"] = to_int(t["last"], 0, 0, int(time.time() * 1000) + 300_000)
            item["plays"] = to_int(t.get("plays"), 1, 0, 1_000_000)
            item["pos"] = to_int(t.get("pos"), 0, 0, dur or 36000)
        tracks.append(item)
    pls = []
    raw_p = d.get("pls") if isinstance(d.get("pls"), list) else []
    for p in raw_p[:200]:
        if not isinstance(p, dict):
            continue
        pid = str(p.get("id") or "")
        if not re.fullmatch(r"[\w-]{1,40}", pid):
            continue
        raw_u = p.get("urls") if isinstance(p.get("urls"), list) else []
        urls = [u for u in raw_u[:1500] if isinstance(u, str) and u in seen]
        pub_id = str(p.get("pubId") or "")
        playlist = {"id": pid, "name": str(p.get("name") or "Playlist")[:40], "urls": urls,
                    "pub": bool(p.get("pub")), "pubId": pub_id if re.fullmatch(r"[0-9a-f]{32}", pub_id) else ""}
        spotify = parse_spotify_url(p.get("spSource"))
        if spotify and p.get("sp") == ":".join(spotify):
            playlist.update(sp=p["sp"], spSource="https://open.spotify.com/" + "/".join(spotify))
            cover = p.get("spCover")
            if isinstance(cover, str) and cover.startswith("https://"):
                playlist["spCover"] = cover[:500]
        pls.append(playlist)
    result = {"tracks": tracks, "pls": pls}
    settings = d.get("settings")
    if isinstance(settings, dict):
        result["settings"] = {"fx": clean_audio_fx(settings.get("fx")),
                              "invertSwipe": settings.get("invertSwipe") is True}
    return result


@app.get("/api/me/library")
def get_library():
    u, e = require_auth()
    if e: return e
    r = q1("SELECT data,updated FROM libraries WHERE user_id=:u", u=u["sub"])
    return jsonify(data=json.loads(r.data) if r else None, updated=r.updated if r else None)


@app.put("/api/me/library")
def put_library():
    u, e = require_auth()
    if e: return e
    if limited("lib:" + u["sub"], 120, 600):
        return err("Trop de synchronisations, patiente un peu", 429)
    b = body()
    d = b.get("data")
    # data absente ou mal formée ne doit jamais vider la bibliothèque (seules des listes vides explicites la vident)
    if not isinstance(d, dict) or not isinstance(d.get("tracks"), list) or not isinstance(d.get("pls", []), list):
        return err("Bibliothèque invalide")
    kept = clean_library(d)
    data = json.dumps(kept)
    cur = q1("SELECT updated FROM libraries WHERE user_id=:u", u=u["sub"])
    if (cur.updated if cur else None) != (b.get("base") or None):
        return err("Bibliothèque modifiée sur un autre appareil", 409)
    ver = uuid.uuid4().hex
    try:
        if cur:
            res = x("UPDATE libraries SET data=:d, updated=:v WHERE user_id=:u AND updated=:o",
                    d=data, v=ver, u=u["sub"], o=cur.updated)
            if res.rowcount == 0:
                return err("Bibliothèque modifiée sur un autre appareil", 409)
        else:
            x("INSERT INTO libraries (user_id,data,updated) VALUES (:u,:d,:v)", u=u["sub"], d=data, v=ver)
    except Exception:
        return err("Bibliothèque modifiée sur un autre appareil", 409)
    return jsonify(ok=True, updated=ver, data=kept)     # ce qui a vraiment été gardé : l'appli s'en sert comme base


# ── Stripe : appels sortants (SDK) ───────────────────────────────────────────
def _stripe():
    import stripe
    stripe.api_key = STRIPE_KEY
    return stripe

def stripe_get_price():
    p = _stripe().Price.retrieve(STRIPE_PRICE)
    rec = getattr(p, "recurring", None)
    return {"amount": int(p.unit_amount or 0), "currency": str(p.currency),
            "interval": str(getattr(rec, "interval", None) or "month")}

_price = {"t": 0.0, "v": None}

def premium_price():
    """Prix de l'abonnement lu chez Stripe, gardé 10 min (1 min après un échec)."""
    if time.time() - _price["t"] < 600:
        return _price["v"]
    try:
        v = stripe_get_price()
        _price.update(t=time.time(), v=v)
    except Exception as e:
        log.warning("Prix Stripe indisponible : %s", e)
        _price.update(t=time.time() - 540, v=None)
    return _price["v"]

@app.get("/api/premium")
def premium_info():
    on = paywall_on()
    return jsonify(enabled=on, price=premium_price() if on else None, publishable_key=STRIPE_PUB if on else None)

def _plain(o):
    """Objet Stripe -> dict Python ordinaire."""
    d = getattr(getattr(o, "last_response", None), "data", None)
    if isinstance(d, dict):
        return d
    return o.to_dict() if hasattr(o, "to_dict") else json.loads(json.dumps(o))

def stripe_create_customer(email, user_id):
    return _stripe().Customer.create(email=email, metadata={"user_id": user_id}).id

class AlreadySubscribed(Exception):
    pass

def stripe_create_checkout(customer_id, user_id, base_url):
    """Session Checkout pour le formulaire intégré (ui_mode "form") : renvoie le client_secret que le navigateur utilise.
    Ferme d'abord les paiements restés ouverts (autre onglet, autre appareil) et refuse si un abonnement vit déjà chez Stripe."""
    st, subs = _stripe(), []
    try:
        for o in _plain(st.checkout.Session.list(customer=customer_id, status="open", limit=20)).get("data") or []:
            try:
                st.checkout.Session.expire(o["id"])
            except Exception as ex:                      # session payée entre-temps, limite Stripe… : on vérifie quand même les abonnements
                log.warning("Stripe : fermeture de la session %s impossible : %s", o.get("id"), ex)
    except Exception as ex:
        log.warning("Stripe : liste des paiements ouverts impossible : %s", ex)
    try:
        subs = _plain(st.Subscription.list(customer=customer_id, status="all", limit=20)).get("data") or []
    except Exception as ex:                              # on ne bloque pas le paiement si cette vérification échoue
        log.warning("Stripe : vérification des abonnements existants impossible : %s", ex)
    if any(str(o.get("status")) in ("active", "trialing", "past_due", "unpaid") for o in subs):
        raise AlreadySubscribed(customer_id)
    s = st.checkout.Session.create(
        ui_mode="form",
        mode="subscription",
        billing_address_collection="auto",
        phone_number_collection={"enabled": False},
        automatic_tax={"enabled": False},
        payment_method_collection="always",
        submit_type="auto",
        integration_identifier="custom_embedded_web_0001",
        line_items=[{"price": STRIPE_PRICE, "quantity": 1}],
        customer=customer_id, client_reference_id=user_id,                # le webhook retrouve l'utilisateur grâce à eux
        subscription_data={"metadata": {"user_id": user_id}},
        return_url=f"{base_url}/?premium=success")
    return s.client_secret

def stripe_create_wave_checkout(sender, recipient, months, amount, currency, message, base_url):
    """Cadeau Wave : paiement unique (mode payment), jamais d'abonnement. Le webhook crée le cadeau grâce aux métadonnées."""
    plural = "s" if months > 1 else ""
    s = _stripe().checkout.Session.create(
        ui_mode="form", mode="payment", submit_type="auto", automatic_tax={"enabled": False},
        integration_identifier="custom_embedded_web_0001",
        line_items=[{"quantity": 1, "price_data": {"currency": currency, "unit_amount": amount,
                     "product_data": {"name": f"TikWave Wave : {months} mois offert{plural}"}}}],
        client_reference_id=sender.id,
        metadata={"kind": "wave_gift", "sender": sender.id, "recipient": recipient.id, "months": str(months),
                  "message": message[:200]},
        return_url=f"{base_url}/?gift=sent")
    return s.client_secret

def stripe_create_portal(customer_id, return_url):
    return _stripe().billing_portal.Session.create(customer=customer_id, return_url=return_url).url

def stripe_get_subscription(sub_id):
    return _plain(_stripe().Subscription.retrieve(sub_id))

def stripe_cancel_subscription(sub_id):
    _stripe().Subscription.cancel(sub_id)

def public_base():
    return PUBLIC_URL or request.host_url.rstrip("/")

def _id(v):
    """Un champ Stripe est tantôt un id, tantôt l'objet développé."""
    return (v.get("id") if isinstance(v, dict) else v) or None

@app.post("/api/stripe/checkout")
def stripe_checkout():
    u, e = require_auth()
    if e: return e
    if not paywall_on() or not STRIPE_WH:     # sans webhook, un paiement n'activerait jamais Wave
        return err("L'abonnement n'est pas disponible pour le moment", 503)
    if limited("checkout:" + u["sub"], 20, 3600):
        return err("Trop d'essais, réessaie plus tard", 429)
    row = q1("SELECT id,email,premium_until,plan_status,stripe_customer_id FROM users WHERE id=:id", id=u["sub"])
    if is_admin(row):
        return err("Tu es administrateur : Wave est déjà actif", 409)
    if (row.plan_status or "") in ("active", "trialing") and int(row.premium_until or 0) + PREMIUM_GRACE > time.time():
        return err("Tu as déjà un abonnement : gère-le depuis ton profil", 409, portal=True)
    # shortcut: verrou en mémoire, valable avec 1 seul processus gunicorn (Procfile, Dockerfile) ; verrou en base s'il y en a plus
    with _CHECKOUT_LOCKS.setdefault(row.id, threading.Lock()):     # deux appareils : un seul client Stripe, une seule session ouverte
        return _checkout(row)

_CHECKOUT_LOCKS = {}

def _checkout(row):
    try:
        cid = q1("SELECT stripe_customer_id FROM users WHERE id=:u", u=row.id).stripe_customer_id or ""
        if not cid:
            cid = stripe_create_customer(row.email, row.id)
            x("UPDATE users SET stripe_customer_id=:c WHERE id=:u", c=cid, u=row.id)
        try:
            secret = stripe_create_checkout(cid, row.id, public_base())
        except Exception as ex:
            # Client inconnu de Stripe : créé en mode test, puis passage au mode réel. On en crée un nouveau.
            if (getattr(ex, "code", ""), getattr(ex, "param", "")) != ("resource_missing", "customer"):
                raise
            cid = stripe_create_customer(row.email, row.id)
            x("UPDATE users SET stripe_customer_id=:c WHERE id=:u", c=cid, u=row.id)
            secret = stripe_create_checkout(cid, row.id, public_base())
        return jsonify(client_secret=secret)
    except AlreadySubscribed:
        return err("Tu as déjà un abonnement : gère-le depuis ton profil", 409, portal=True)
    except Exception as ex:
        log.error("Stripe checkout : %s", ex)
        return err("Le paiement est momentanément indisponible, réessaie dans un instant", 502)

@app.post("/api/stripe/portal")
def stripe_portal():
    u, e = require_auth()
    if e: return e
    row = q1("SELECT * FROM users WHERE id=:id", id=u["sub"])
    if not row.stripe_customer_id:
        return err("Aucun abonnement à gérer", 404)
    if not STRIPE_KEY:
        return err("L'abonnement n'est pas disponible pour le moment", 503)
    try:
        return jsonify(url=stripe_create_portal(row.stripe_customer_id, public_base() + "/#profil"))
    except Exception as ex:
        log.error("Stripe portail : %s", ex)
        return err("Le portail est momentanément indisponible, réessaie dans un instant", 502)

# ── Webhook Stripe ──
def verify_stripe_signature(payload, header, secret, tolerance=300, now=None):
    """Schéma Stripe : en-tête « t=...,v1=... », HMAC-SHA256 de « {t}.{corps} ». Comparaison à temps constant."""
    if not secret or not header or not isinstance(header, str):
        return False
    t, sigs = None, []
    for part in header.split(","):
        k, _, v = part.strip().partition("=")
        if k == "t": t = v
        elif k == "v1": sigs.append(v)
    try:
        ts = int(t)
    except Exception:
        return False
    if abs((time.time() if now is None else now) - ts) > tolerance:
        return False
    good = hmac.new(secret.encode(), t.encode() + b"." + payload, hashlib.sha256).hexdigest().encode()
    return any(hmac.compare_digest(good, s.encode()) for s in sigs)

def sub_id_from(o):
    """Id d'abonnement d'une facture ou d'une session, quelle que soit la version de l'API Stripe."""
    if not isinstance(o, dict): return None
    s = _id(o.get("subscription"))
    if s: return s
    s = _id(((o.get("parent") or {}).get("subscription_details") or {}).get("subscription"))
    if s: return s
    for ln in (o.get("lines") or {}).get("data") or []:
        ln = ln or {}
        s = _id((((ln.get("parent") or {}).get("subscription_item_details")) or {}).get("subscription")) or _id(ln.get("subscription"))
        if s: return s
    return None

def period_end(sub):
    """Fin de période payée : au niveau de l'abonnement (ancienne API) ou de ses lignes (API récentes)."""
    vals = [int(sub.get("current_period_end") or 0)]
    for it in (sub.get("items") or {}).get("data") or []:
        vals.append(int((it or {}).get("current_period_end") or 0))
    return max(vals)

def apply_subscription(c, row, sub):
    """Recopie l'état d'un abonnement Stripe sur l'utilisateur (dans la transaction de l'appelant).
    Ne touche jamais à gift_until : une clé d'accès survit à un abonnement résilié."""
    sid, status = str(sub.get("id") or ""), str(sub.get("status") or "")
    live = status in ("active", "trialing")
    cur = str(getattr(row, "stripe_sub_id", "") or "")
    if cur and sid and cur != sid and not live:
        return False                       # évènement tardif d'un ancien abonnement : on n'écrase pas l'actuel
    until = period_end(sub) if live else 0
    if live and until <= 0:
        raise ValueError(f"abonnement {sid} actif sans fin de période")
    c.execute(text("UPDATE users SET premium_until=:p, plan_status=:s, cancel_at_end=:k, stripe_sub_id=:sid, "
                   "stripe_customer_id=COALESCE(NULLIF(stripe_customer_id,''),:cu) WHERE id=:u"),
              {"p": until, "s": status, "k": 1 if (sub.get("cancel_at_period_end") or sub.get("cancel_at")) else 0,
               "sid": sid, "cu": _id(sub.get("customer")) or "", "u": row.id})
    return True

STRIPE_EVENTS = {"checkout.session.completed", "invoice.paid", "invoice.payment_failed",
                 "customer.subscription.updated", "customer.subscription.deleted"}

@app.post("/api/stripe/webhook")
def stripe_webhook():
    if not STRIPE_WH:
        return err("Webhook non configuré", 503)
    raw = request.get_data()
    if not verify_stripe_signature(raw, request.headers.get("Stripe-Signature"), STRIPE_WH):
        return err("Signature invalide", 400)
    try:
        ev = json.loads(raw)
        eid, etype, obj = str(ev["id"]), str(ev["type"]), ev["data"]["object"]
        assert isinstance(obj, dict)
    except Exception:
        return err("Évènement illisible", 400)
    # paiement différé (virement…) : la session est « completed » impayée, puis « async_payment_succeeded » une fois l'argent reçu ;
    # le cadeau est créé une seule fois par session (id du cadeau = id de la session)
    if etype in ("checkout.session.completed", "checkout.session.async_payment_succeeded") and obj.get("mode") == "payment"             and (obj.get("metadata") or {}).get("kind") == "wave_gift":
        try:
            with engine.begin() as c:
                c.execute(text("INSERT INTO stripe_events (id,type,created) VALUES (:i,:t,:c)"),
                          {"i": eid, "t": etype, "c": now_iso()})
                made = GIFTS["wave_gift_paid"](c, obj)
        except IntegrityError:
            return jsonify(ok=True, duplicate=True)
        except Exception:
            log.exception("Webhook Stripe %s (%s) : cadeau Wave en échec, Stripe réessaiera", etype, eid)
            return err("Traitement impossible", 500)
        if made:
            SOCIAL["notify"](made[0], "gift", made[1], made[2])
        return jsonify(ok=True, gift=bool(made))
    if etype not in STRIPE_EVENTS or (etype == "checkout.session.completed" and obj.get("mode") != "subscription"):
        return jsonify(ok=True, ignored=True)
    if q1("SELECT id FROM stripe_events WHERE id=:i", i=eid):
        return jsonify(ok=True, duplicate=True)
    cust = _id(obj.get("customer"))
    row = q1("SELECT * FROM users WHERE stripe_customer_id=:c", c=cust) if cust else None
    if not row and etype == "checkout.session.completed" and obj.get("client_reference_id"):
        row = q1("SELECT * FROM users WHERE id=:i", i=str(obj["client_reference_id"]))
    if not row:
        log.warning("Webhook Stripe %s (%s) : client %s inconnu", etype, eid, cust)
        return jsonify(ok=True, unknown_user=True)
    own_sub = obj.get("id") if etype.startswith("customer.subscription.") else sub_id_from(obj)
    sub_id = own_sub or row.stripe_sub_id or None           # facture sans abonnement : on relit l'abonnement courant
    granted = False
    if not sub_id:
        return jsonify(ok=True, ignored=True)
    try:
        sub = stripe_get_subscription(sub_id)               # la vérité, quel que soit l'ordre d'arrivée des évènements
        with engine.begin() as c:
            c.execute(text("INSERT INTO stripe_events (id,type,created) VALUES (:i,:t,:c)"),
                      {"i": eid, "t": etype, "c": now_iso()})
            live = apply_subscription(c, row, sub) and str(sub.get("status") or "") in ("active", "trialing")
            # 1 000 crédits Wave par facture vraiment payée (une seule fois par facture, même si Stripe renvoie l'évènement)
            # seulement une facture de l'abonnement lui-même (création ou renouvellement), jamais une facture ponctuelle
            if etype == "invoice.paid" and live and obj.get("id") and int(obj.get("amount_paid") or 0) > 0 and own_sub                     and obj.get("billing_reason") in ("subscription_create", "subscription_cycle"):
                granted = stripe_grant(c, row.id, str(obj["id"]))
                if obj.get("billing_reason") == "subscription_create":   # nouvel abonné : code du partenariat RL Drop
                    partner.give(c, row.id)
    except IntegrityError:
        return jsonify(ok=True, duplicate=True)             # deux envois simultanés du même évènement
    except Exception:
        log.exception("Webhook Stripe %s (%s) : échec, Stripe réessaiera", etype, eid)
        return err("Traitement impossible", 500)
    if granted:
        SOCIAL["notify"](row.id, "wave_credits", row.id, str(obj["id"]))
    return jsonify(ok=True)


# ── Clés d'accès (Wave offert) ────────────────────────────────────────────
KEY_ALPHABET = "23456789ABCDEFGHJKMNPQRSTUVWXYZ"      # sans 0 O 1 I L : pas de confusion à la dictée

def new_access_key():
    return "TKW-" + "-".join("".join(secrets.choice(KEY_ALPHABET) for _ in range(4)) for _ in range(3))

def key_norm(k):
    return re.sub(r"[^A-Z0-9]", "", str(k or "").upper())

def key_hash(k):
    return hmac.new(SECRET.encode(), ("key:" + key_norm(k)).encode(), hashlib.sha256).hexdigest()

def to_int(v, default, lo, hi):
    try: return max(lo, min(hi, int(float(v))))
    except Exception: return default

def require_admin():
    u, e = require_auth()
    if e: return None, e
    row = q1("SELECT id,email FROM users WHERE id=:id", id=u["sub"])
    if not is_admin(row):
        return None, err("Réservé à l'administrateur", 403)
    return row, None

def user_themes(row, active):
    """Thèmes d'hiver avec Wave, plus les thèmes achetés avec des crédits (Sakura, Chaton)."""
    owned = {v for k, v in owned_values(q, row.id) if k == "theme"}
    return theme_access(active, premium=not paywall_on() or premium_state(row)["premium"], owned=owned)

def require_theme_access():
    u, e = require_auth()
    if e: return None, e
    return q1("SELECT id,email,premium_until,gift_until FROM users WHERE id=:id", id=u["sub"]), None

register_theme_shop(app, x=x, body=body, premium_auth=require_theme_access, err=err, access=user_themes)
register_christmas_shop(app, engine=engine, q=q, q1=q1, body=body, err=err,
                        require_auth=require_auth, require_admin=require_admin)
register_quests(app, engine=engine, q1=q1, body=body, err=err, require_auth=require_auth, T=T, limited=limited)

def user_card(r):
    """Une personne dans une liste (amis, abonnés, notifications) : jamais l'e-mail."""
    return {"id": r.id, "username": r.username, "color": r.color or 0, "avatar": getattr(r, "avatar", "") or "",
            "pic": pic_url_ver(r), **list_badge(r)}

SOCIAL = register_social(app, q=q, q1=q1, x=x, err=err, require_auth=require_auth, limited=limited, user_card=user_card)
COMMUNITY = community.register_community(app, engine=engine, q=q, q1=q1, x=x, err=err, require_auth=require_auth, current_user=current_user,
                                         limited=limited, user_card=user_card, card_cols=SOCIAL_CARD, notify=SOCIAL["notify"],
                                         blocked_between=SOCIAL["blocked_between"], ok_url=ok_url, grant=CHRISTMAS_GRANT,
                                         paris_day=paris_day, week_bounds=week_bounds,
                                         premium_of=lambda uid: bool((r := q1("SELECT * FROM users WHERE id=:i", i=uid)) and premium_state(r)["premium"]))


def refund_removed_packs():
    """Packs supprimés (christmas_shop.REMOVED) : chaque acheteur est remboursé une fois et prévenu."""
    try:
        for uid, total in christmas_shop.refund_removed(engine):
            SOCIAL["notify"](uid, "shop_refund", uid, f"removed:{total}")
            log.info("packs retirés : %s crédits rendus à %s", total, uid)
    except Exception as e:
        log.warning("refund_removed: %s", e)


refund_removed_packs()
GIFTS = register_gifts(app, engine=engine, q=q, q1=q1, body=body, err=err, require_auth=require_auth, limited=limited,
                       user_card=user_card, notify=SOCIAL["notify"], blocked_between=SOCIAL["blocked_between"],
                       premium_state=premium_state, paywall_on=lambda: paywall_on() and bool(STRIPE_WH), wave_price=lambda: premium_price(),
                       create_wave_checkout=lambda *a: stripe_create_wave_checkout(*a), public_base=public_base)
partner.register_partner(app, engine=engine, q=q, body=body, err=err, require_admin=lambda: require_admin())
dj.register_dj(app, body=body, err=err, require_auth=require_auth, limited=limited)


def key_json(r, users=()):
    return {"id": r.id, "label": r.label or "", "hint": r.hint or "", "max_uses": int(r.max_uses or 0),
            "uses": int(r.uses or 0), "days": int(r.days or 0), "created": r.created,
            "revoked": bool(r.revoked), "users": list(users)}

@app.post("/api/admin/keys")
def admin_create_key():
    row, e = require_admin()
    if e: return e
    d = body()
    label = str(d.get("label") or "").strip()[:60]
    uses = to_int(d.get("uses", 1), 1, 0, 1000)          # 0 = illimité
    days = to_int(d.get("days", 0), 0, 0, 3650)          # 0 = à vie
    key = new_access_key()
    kid = uuid.uuid4().hex
    x("INSERT INTO access_keys (id,key_hash,label,hint,max_uses,uses,days,created,revoked) "
      "VALUES (:i,:h,:l,:t,:m,0,:d,:c,0)", i=kid, h=key_hash(key), l=label, t=key[-4:], m=uses, d=days, c=now_iso())
    return jsonify(key=key, **key_json(q1("SELECT * FROM access_keys WHERE id=:i", i=kid)))

@app.get("/api/admin/keys")
def admin_list_keys():
    row, e = require_admin()
    if e: return e
    by_key = {}
    for r in q("SELECT gift_key_id AS k, username FROM users WHERE gift_key_id <> '' ORDER BY username"):
        by_key.setdefault(r.k, []).append(r.username)
    rows = q("SELECT * FROM access_keys ORDER BY created DESC, id")
    return jsonify(keys=[key_json(r, by_key.get(r.id, ())) for r in rows])

@app.delete("/api/admin/keys/<kid>")
def admin_revoke_key(kid):
    row, e = require_admin()
    if e: return e
    if not q1("SELECT id FROM access_keys WHERE id=:i", i=kid):
        return err("Clé introuvable", 404)
    with engine.begin() as c:
        c.execute(text("UPDATE access_keys SET revoked=1 WHERE id=:i"), {"i": kid})
        c.execute(text("UPDATE users SET gift_until=0, gift_key_id='' WHERE gift_key_id=:i"), {"i": kid})
    return jsonify(ok=True)

@app.post("/api/premium/redeem")
def redeem_key():
    u, e = require_auth()
    if e: return e
    if limited("redeem:" + ip(), 10, 3600) or limited("redeem:" + u["sub"], 10, 3600):
        return err("Trop d'essais, réessaie plus tard", 429)
    row = q1("SELECT * FROM users WHERE id=:id", id=u["sub"])
    k = key_norm(body().get("key"))
    kr = q1("SELECT * FROM access_keys WHERE key_hash=:h", h=key_hash(k)) if k else None
    if not kr or kr.revoked:
        return err("Clé invalide ou expirée", 404)
    gift_on = int(getattr(row, "gift_until", 0) or 0) > time.time()
    if gift_on and row.gift_key_id == kr.id:
        return jsonify(ok=True, already=True, **user_json(row))
    if is_admin(row):
        return err("Tu es administrateur : Wave est déjà actif", 409)
    if gift_on:
        return err("Tu as déjà un accès Wave offert", 409)
    with engine.begin() as c:
        # verrou sur le compte puis nouvelle lecture : deux appareils du même compte ne consomment pas deux usages
        c.execute(text("UPDATE users SET gift_until=gift_until WHERE id=:u"), {"u": row.id})
        cur = c.execute(text("SELECT gift_until, gift_key_id FROM users WHERE id=:u"), {"u": row.id}).fetchone()
        if int(cur.gift_until or 0) > time.time():
            if cur.gift_key_id != kr.id:
                return err("Tu as déjà un accès Wave offert", 409)
            return jsonify(ok=True, already=True, **user_json(q1("SELECT * FROM users WHERE id=:id", id=row.id)))
        res = c.execute(text("UPDATE access_keys SET uses=uses+1 WHERE id=:i AND revoked=0 "
                             "AND (max_uses=0 OR uses<max_uses)"), {"i": kr.id})
        if res.rowcount != 1:
            return err("Cette clé a déjà été utilisée le nombre maximum de fois", 409)
        until = FOREVER if not kr.days else int(time.time()) + int(kr.days) * 86400
        c.execute(text("UPDATE users SET gift_until=:g, gift_key_id=:k, wave_anchor=:a WHERE id=:u"),
                  {"g": until, "k": kr.id, "a": int(time.time()), "u": row.id})
    return jsonify(ok=True, **user_json(q1("SELECT * FROM users WHERE id=:id", id=row.id)))


# ── Extraction audio ─────────────────────────────────────────────────────────
_index = {"m": None, "h": ""}

try: import brotli                          # arrive avec yt-dlp[default] ; 13 % plus léger que gzip
except ImportError: brotli = None

@lru_cache(maxsize=4)
def compressed_home(modified, tags, enc):
    # Deux pages génériques FR/EN uniquement, jamais les aperçus des profils.
    page = _index["h"].replace("<!--og-->", tags, 1).encode()
    return brotli.compress(page, quality=9) if enc == "br" else gzip.compress(page, compresslevel=9, mtime=0)


def index_html():
    path = os.path.join(app.root_path, "index.html")
    m = os.path.getmtime(path)
    if _index["m"] != m:
        with open(path, encoding="utf-8") as f:
            _index.update(m=m, h=re.sub(r"(?m)^[ \t]*//.*\n", "", f.read()))      # lignes de commentaire : utiles ici, pas sur un téléphone
    return _index["h"]

def og_tags(title, desc, image="", url=""):
    e = lambda s: _html.escape(str(s or ""), quote=True)
    t = [f'<meta property="og:title" content="{e(title)}">', f'<meta property="og:description" content="{e(desc)}">',
         '<meta property="og:type" content="website">', '<meta property="og:site_name" content="TIKWAVE">',
         f'<meta name="twitter:card" content="{"summary_large_image" if image else "summary"}">']
    if image: t.append(f'<meta property="og:image" content="{e(image)}">')
    if url: t.append(f'<meta property="og:url" content="{e(url)}">')
    return "\n".join(t)

def preview_for(args):
    """Aperçu d'un lien partagé (Messages, WhatsApp, Discord… ne lancent pas le JavaScript)."""
    base = public_base()
    pid, uname = str(args.get("pl") or "")[:64], str(args.get("u") or "")[:24]
    if pid:
        p = q1(PL_SELECT + "WHERE p.id=:id", id=pid)
        if p:
            tr = json.loads(p.tracks or "[]")
            cov = next((c for c in (live_cover(t.get("cover")) for t in tr) if c), "")
            desc = (T("Playlist de {n} sons par @{pseudo}. Écoute-la sur TIKWAVE.", n=len(tr), pseudo=p.username) if len(tr) != 1
                    else T("Playlist de 1 son par @{pseudo}. Écoute-la sur TIKWAVE.", pseudo=p.username))
            return og_tags(f"{p.name} · TIKWAVE", desc, cov, f"{base}/?pl={pid}")
    if uname:
        u = q1("SELECT username,bio,avatar_img,imgv FROM users WHERE lower(username)=:u", u=uname.lower())
        if u:
            img = f"{base}/api/img/{u.username}/a" if getattr(u, "avatar_img", "") else ""
            return og_tags(T("@{pseudo} sur TIKWAVE", pseudo=u.username), u.bio or T("Ses playlists de sons TikTok."), img, f"{base}/@{u.username}")
    return og_tags(T("TIKWAVE · les sons TikTok, sans la vidéo"), T("Colle un lien TikTok, garde uniquement le son et écoute-le en playlist, écran éteint."))

@app.get("/@<username>")
def profil_court(username):
    """Lien court d'un profil : tikwave.fr/@pseudo (même page, aperçu du profil)."""
    return accueil(username[:24])


@app.get("/")
def accueil(short_user=None):
    try: tags = preview_for({"u": short_user} if short_user else request.args)
    except Exception:
        log.exception("aperçu de lien"); tags = ""
    html = index_html()
    enc = next((e for e in (("br", "gzip") if brotli else ("gzip",)) if request.accept_encodings[e] > 0), "")
    if enc and not short_user and not request.args:
        r = make_response(compressed_home(_index["m"], tags, enc))
        r.headers["Content-Encoding"] = enc
    else:
        r = make_response(html.replace("<!--og-->", tags, 1))
    r.mimetype = "text/html"
    r.headers["Cache-Control"] = "no-cache"
    r.headers["Vary"] = "Accept-Language, Cookie"
    r.vary.add("Accept-Encoding")
    r.add_etag()
    return r.make_conditional(request)

# Le navigateur choisit la langue de l'appli installée (nom des raccourcis, description)
MANIFEST_EN = {"lang": "en", "description": "Your TikTok sounds in playlists, without the video."}
SHORTCUTS_EN = ["Add a sound", "My sounds", "Explore", "Resume listening", "Shop"]

@app.get("/manifest.webmanifest")
def manifest():
    with open(os.path.join(app.root_path, "manifest.webmanifest"), encoding="utf-8") as f:
        m = json.load(f)
    if lang() == "en":
        m.update(MANIFEST_EN)
        for sc, name in zip(m.get("shortcuts", []), SHORTCUTS_EN):
            sc["name"] = name
    r = make_response(json.dumps(m, ensure_ascii=False, indent=2))
    r.mimetype = "application/manifest+json"
    r.headers["Cache-Control"] = "no-cache"
    r.headers["Vary"] = "Accept-Language, Cookie"
    r.add_etag()
    return r.make_conditional(request)

@app.get("/api/health")
def health():
    # youtube : seulement oui / non (YouTube bloque-t-il le serveur, les cookies sont-ils lus), jamais leur contenu
    return jsonify(ok=True, mail=MAIL_ON, paywall=paywall_on(), dj=dj.enabled(), adsense=adsense_public(),
                   youtube={"blocked": yt_blocked(), "cookies": bool(_cookie_file())})


# ── Pubs rémunérées (Google AdSense) : identifiants dans les variables d'environnement, jamais dans le code ──
ADSENSE_PUB_RE = re.compile(r"(?:ca-)?pub-(\d{10,20})", re.I)
ADSENSE_SLOT_RE = re.compile(r"\d{6,20}")
GOOGLE_ADS_TXT_ID = "f08c47fec0942fa0"        # identifiant d'autorité de certification de Google dans ads.txt
CONTACT_RE = re.compile(r"[A-Za-z0-9._%+\-]{1,64}@[A-Za-z0-9.\-]{1,190}\.[A-Za-z]{2,24}")

def adsense_client():
    """« ca-pub-… » depuis ADSENSE_CLIENT (le préfixe « ca- » est facultatif), ou « » si la valeur est invalide."""
    m = ADSENSE_PUB_RE.fullmatch(os.environ.get("ADSENSE_CLIENT", "").strip())
    return f"ca-pub-{m.group(1)}" if m else ""

def adsense_public():
    """Ce que le navigateur a le droit de savoir : seulement avec l'abonnement actif (sinon on ne peut pas retirer les pubs)."""
    client, slot = adsense_client(), os.environ.get("ADSENSE_SLOT", "").strip()
    if paywall_on() and client and ADSENSE_SLOT_RE.fullmatch(slot):
        return {"client": client, "slot": slot}
    return None

@app.get("/ads.txt")
def ads_txt():
    client = adsense_client()
    if not client:
        return "", 404
    r = make_response(f"google.com, {client[3:]}, DIRECT, {GOOGLE_ADS_TXT_ID}\n")
    r.mimetype = "text/plain"
    r.headers["Cache-Control"] = "public, max-age=300"
    return r

def legal_page(name):
    if lang() == "en":
        name = name.replace(".html", ".en.html")
    with open(os.path.join(app.root_path, name), encoding="utf-8") as f:
        html = f.read()
    mail = os.environ.get("CONTACT_EMAIL", "").strip()
    contact = (f'<a href="mailto:{mail}">{mail}</a>' if CONTACT_RE.fullmatch(mail)
               else T("l'adresse de l'éditeur n'est pas encore renseignée."))
    r = make_response(html.replace("{{CONTACT}}", contact))
    r.mimetype = "text/html"
    r.headers["Cache-Control"] = "no-cache"
    r.headers["Vary"] = "Accept-Language, Cookie"
    r.add_etag()
    return r.make_conditional(request)

@app.get("/confidentialite")
def confidentialite():
    return legal_page("confidentialite.html")

@app.get("/conditions")
def conditions():
    return legal_page("conditions.html")

@app.get("/signalement")
def signalement():
    return legal_page("signalement.html")

URL_RE = re.compile(r"^https?://[^\s<>\"]{3,500}$")

@app.post("/api/report")
def report():
    if limited("rep:" + ip(), 5, 3600):
        return err("Trop de signalements envoyés, réessaie plus tard", 429)
    d = body()
    url, mail = str(d.get("url") or "").strip(), str(d.get("email") or "").strip()[:120]
    if not URL_RE.match(url): return err("Indique le lien du contenu à signaler")
    if not EMAIL_RE.match(mail): return err("Adresse e-mail invalide")
    reason = d.get("reason") if d.get("reason") in ("copyright", "other") else "other"
    rid = uuid.uuid4().hex
    x("INSERT INTO reports (id,created,url,reason,name,email,details,status) VALUES (:i,:c,:u,:r,:n,:e,:d,'new')",
      i=rid, c=now_iso(), u=url, r=reason, n=str(d.get("name") or "").strip()[:120], e=mail, d=str(d.get("details") or "").strip()[:2000])
    log.warning("Nouveau signalement (%s) : %s", reason, url)
    return jsonify(ok=True, id=rid), 201

@app.get("/api/admin/reports")
def admin_reports():
    _, e = require_admin()
    if e: return e
    rows = q("SELECT * FROM reports ORDER BY created DESC LIMIT 100")
    return jsonify(reports=[{"id": r.id, "created": r.created, "url": r.url, "reason": r.reason, "name": r.name or "",
                             "email": r.email, "details": r.details or "", "status": r.status or "new"} for r in rows])

@app.get("/api/admin/stats")
def admin_stats():
    _, e = require_admin()
    if e: return e
    now = int(time.time())
    since = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(now - 7 * 86400))
    r = q1("SELECT (SELECT COUNT(*) FROM users) AS u, (SELECT COUNT(*) FROM users WHERE COALESCE(created,'')>=:s) AS u7,"
           "(SELECT COUNT(*) FROM users WHERE COALESCE(premium_until,0)>:n) AS paid,"
           "(SELECT COUNT(*) FROM users WHERE COALESCE(gift_until,0)>:n) AS gift,"
           "(SELECT COUNT(*) FROM public_playlists WHERE tracks <> '[]') AS pl, (SELECT COUNT(*) FROM posts) AS po,"
           "(SELECT COUNT(*) FROM reports WHERE status='new') AS rep", s=since, n=now)
    return jsonify(users=int(r.u or 0), users_7d=int(r.u7 or 0), premium_paid=int(r.paid or 0), premium_keys=int(r.gift or 0),
                   playlists=int(r.pl or 0), posts=int(r.po or 0), reports_new=int(r.rep or 0))

@app.post("/api/admin/reports/<rid>")
def admin_report_status(rid):
    _, e = require_admin()
    if e: return e
    st = body().get("status")
    if st not in ("new", "done"): return err("Statut invalide")
    x("UPDATE reports SET status=:s WHERE id=:i", s=st, i=rid)
    return jsonify(ok=True)

R2_OK = all(os.environ.get(k) for k in ("R2_ACCOUNT_ID", "R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY", "R2_BUCKET", "R2_PUBLIC_URL"))
_s3 = None
def s3():
    global _s3
    if _s3 is None:
        import boto3
        _s3 = boto3.client("s3", endpoint_url=f"https://{os.environ['R2_ACCOUNT_ID']}.r2.cloudflarestorage.com",
                           aws_access_key_id=os.environ["R2_ACCESS_KEY_ID"],
                           aws_secret_access_key=os.environ["R2_SECRET_ACCESS_KEY"], region_name="auto")
    return _s3

# ── Sons en ligne relayés par le site : même origine, donc le moteur d'effets (bass boost, distorted…) peut les traiter
MEDIA_RE = re.compile(r"^audio/[0-9a-f]{40}\.(mp3|m4a)$")
AUDIO_TYPES = {"mp3": "audio/mpeg", "m4a": "audio/mp4"}
RANGE_RE = re.compile(r"^bytes=(\d*)-(\d*)$")
MEDIA_CHUNK = 1 << 20            # 1 Mo par réponse : le lecteur redemande la suite, aucune connexion ne reste bloquée

def r2_range(key, start, end):
    """(octets, taille totale) d'un morceau d'un fichier R2. KeyError = absent, IndexError = hors du fichier."""
    try:
        o = s3().get_object(Bucket=os.environ["R2_BUCKET"], Key=key, Range=f"bytes={start}-{end}")
    except Exception as e:
        code = str(getattr(e, "response", {}).get("Error", {}).get("Code", ""))
        if code in ("NoSuchKey", "404"): raise KeyError(key)
        if code == "InvalidRange": raise IndexError(start)
        raise
    return o["Body"].read(), int(str(o.get("ContentRange", "")).rsplit("/", 1)[-1] or o["ContentLength"])

def r2_cors():
    """Essaie d'autoriser la lecture directe des sons R2 par le site (CORS). Sans les droits « Admin », on garde le relais."""
    try:
        s3().put_bucket_cors(Bucket=os.environ["R2_BUCKET"], CORSConfiguration={"CORSRules": [{
            "AllowedOrigins": ["*"], "AllowedMethods": ["GET", "HEAD"], "AllowedHeaders": ["*"],
            "ExposeHeaders": ["Content-Length", "Content-Range", "Accept-Ranges"], "MaxAgeSeconds": 86400}]})
        log.info("R2 : lecture directe autorisée (CORS) — les effets marchent sur les sons en ligne sans relais")
    except Exception as e:
        log.info("R2 : CORS non modifiable avec cette clé (%s) — les effets passeront par le relais /api/media", str(e)[:120])

if R2_OK and os.environ.get("R2_AUTO_CORS", "1") != "0":
    threading.Thread(target=r2_cors, daemon=True).start()

@app.get("/api/media/<path:key>")
def media(key):
    if not R2_OK or not MEDIA_RE.match(key):
        return "", 404
    if limited("media:" + ip(), 1500, 600):
        return "", 429
    rng = RANGE_RE.match(request.headers.get("Range", "").strip())
    try:
        if rng and not rng.group(1) and rng.group(2):               # « les N derniers octets »
            _, total = r2_range(key, 0, 0)
            a = max(0, total - int(rng.group(2))); b = total - 1
        else:
            a = int(rng.group(1) or 0) if rng else 0
            b = int(rng.group(2)) if rng and rng.group(2) else a + MEDIA_CHUNK - 1
        b = min(b, a + MEDIA_CHUNK - 1)
        if b < a:
            return "", 416
        data, total = r2_range(key, a, b)
    except KeyError:
        return "", 404
    except IndexError:
        return "", 416
    except Exception as e:
        log.warning("Relais audio R2 échoué (%s) : %s", key, str(e)[:200])
        return "", 502
    if a >= total:
        return "", 416
    r = make_response(data, 206 if rng or len(data) < total else 200)
    r.mimetype = AUDIO_TYPES[key.rsplit(".", 1)[1]]
    r.headers["Accept-Ranges"] = "bytes"
    r.headers["Cache-Control"] = "public, max-age=86400"
    if r.status_code == 206:
        r.headers["Content-Range"] = f"bytes {a}-{a + len(data) - 1}/{total}"
    return r

def nettoyer():
    for f in os.listdir("audio"):
        p = os.path.join("audio", f)
        try:
            if time.time() - os.path.getmtime(p) > 3600:
                os.remove(p)
        except Exception:
            pass

class _Stop(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None

_OP = urllib.request.build_opener(_Stop)

def suivre(url):
    for _ in range(6):
        if not TT_RE.match(url):
            return url                                   # jamais d'appel vers un autre site (adresse interne…)
        try:
            with _OP.open(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=5):
                pass
            return url
        except urllib.error.HTTPError as e:
            loc = e.headers.get("Location")
            if e.code in (301, 302, 303, 307, 308) and loc:
                url = urllib.parse.urljoin(url, loc)
                if re.search(r"/(video|photo)/\d+|/v/\d+", url):
                    return url
                continue
            return url
        except Exception:
            return url
    return url

def trouver_lien(texte):
    m = re.search(r"https?://(?:[a-z0-9-]+\.)*tiktok\.com/[^\s]*", texte or "", re.I)
    if not m: return None
    url = m.group(0).rstrip(".,);!?]»")
    if re.match(r"https?://(?:(?:vm|vt)\.tiktok\.com/|(?:www\.)?tiktok\.com/t/)", url, re.I):
        url = suivre(url)
    if not TT_RE.match(url):
        return ""
    url = re.split(r"[?#]", url, 1)[0].rstrip("/")
    v = re.fullmatch(r"https?://(?:[\w-]+\.)*tiktok\.com/(?:v|share/video|embed(?:/v2)?|video)/(\d+)(?:\.html)?", url, re.I)
    if v:
        return f"https://www.tiktok.com/@_/video/{v.group(1)}"
    return re.sub(r"^https?://(?:www\.|m\.)?tiktok\.com/@", "https://www.tiktok.com/@", url, flags=re.I)


def titre(info):
    t = re.sub(r"#\S+", "", info.get("description") or info.get("title") or "")
    t = re.sub(r"\s+", " ", t).strip()
    if t.lower().startswith("tiktok video"): t = ""
    if not t:
        t = info.get("track") or ""
        if t.lower().startswith(("original sound", "son original", "sonido original")): t = ""
    return t[:80] or T("Son TikTok")

def fetch_thumb(url):
    """Télécharge la miniature (les liens TikTok expirent) pour la stocker côté appareil."""
    if not url or not url.startswith("https://"):
        return ""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Referer": "https://www.tiktok.com/"})
        with urllib.request.urlopen(req, timeout=8) as r:
            ct = (r.headers.get("Content-Type") or "image/jpeg").split(";")[0].strip()
            if ct not in ("image/jpeg", "image/png", "image/webp", "image/gif", "image/avif"):
                return ""
            b = r.read(700_001)
            if len(b) > 700_000:
                return ""
        return f"data:{ct};base64," + base64.b64encode(b).decode()
    except Exception:
        return ""

register_spotify_import(app, x=x, q1=q1, auth=require_auth, user=current_user, body=body,
                        err=err, limited=limited, ip=ip, log=log, allowed=ok_url)


BAD_WORDS = ("cover", "karaoke", "instrumental", "reaction", "nightcore", "sped up", "speed up", "slowed",
             "8d", "remix", "live", "tutorial", "lesson", "piano", "acoustic", "mashup", "bass boosted", "reverb",
             "type beat", "lyric video", "shorts")
STOP = {"the", "a", "an", "of", "and", "feat", "ft", "featuring", "with", "x", "&", "-", "official", "audio", "video"}

def _norm(t):
    t = re.sub(r"\(.*?\)|\[.*?\]", " ", str(t or "").lower())
    t = re.sub(r"\s-\s(remaster(ed)?|\d{4}|live|mono|stereo|single|radio|version|edit|bonus).*$", " ", t)
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", t, flags=re.U)).strip()

def _tokens(t):
    return [w for w in _norm(t).split() if w not in STOP and len(w) > 1]

def no_long_or_live(info, *, incomplete=False):
    """Filtre yt-dlp (match_filter) : rien en direct ni de plus de 20 min n'est téléchargé, quelle que soit la source."""
    if info.get("is_live") or info.get("live_status") == "is_live" or (info.get("duration") or 0) > FIND_MAX_DUR:
        return "trop long ou en direct"
    return None

def search_candidates(prefix, query, n=6):
    """Résultats de recherche sans téléchargement. prefix : ytsearch (YouTube) ou scsearch (SoundCloud)."""
    if prefix == "ytsearch" and yt_blocked():
        return []
    try:
        o = {"quiet": True, "extract_flat": True, "skip_download": True, "socket_timeout": 15}
        o.update(_net_opts())
        with yt_dlp.YoutubeDL(o) as y:
            res = y.extract_info(f"{prefix}{n}:{query}", download=False)
        out = []
        for e in (res or {}).get("entries") or []:
            if not e:
                continue
            u = e.get("webpage_url") or e.get("url") or ""
            if not str(u).startswith("http") and prefix == "ytsearch" and e.get("id"):
                u = f"https://www.youtube.com/watch?v={e['id']}"
            if not str(u).startswith("http"):
                continue
            try: d = int(float(e.get("duration") or 0))
            except Exception: d = 0
            if no_long_or_live(dict(e, duration=d)):
                continue
            out.append({"url": u, "duration": d, "src": prefix, "title": str(e.get("title") or ""),
                        "chan": str(e.get("uploader") or e.get("channel") or "")})
        if not out:
            log.warning("Recherche %s : aucun résultat pour « %s »", prefix, query)
        return out
    except Exception as ex:
        log.warning("Recherche %s échouée pour « %s » : %s", prefix, query, str(ex)[:300])
        return []

# YouTube bloque souvent les serveurs d'hébergement (« confirm you're not a bot », 429, 403).
# Dès qu'il le fait, on passe directement par SoundCloud pendant un moment au lieu de perdre du temps.
_yt_block = {"until": 0}
YT_BLOCK_S = int(os.environ.get("YT_BLOCK_S", "3600"))   # YouTube bloqué : on ne le retente qu'une fois par heure (chaque essai fait attendre)
YT_BLOCK_RE = re.compile(r"not a bot|sign in to confirm|HTTP Error 429|HTTP Error 403|PO Token|Only images are available", re.I)

def yt_blocked():
    return time.time() < _yt_block["until"]

def _note_yt_error(msg):
    if YT_BLOCK_RE.search(str(msg or "")):
        if not yt_blocked():
            log.warning("YouTube bloque le serveur : passage par SoundCloud pendant %d min", YT_BLOCK_S // 60)
        _yt_block["until"] = time.time() + YT_BLOCK_S

def _is_yt(url):
    return bool(re.match(r"^https://(?:[\w-]+\.)?(?:youtube\.com|youtu\.be)/", str(url or "")))

COOKIE_SECRET = "/etc/secrets/cookies.txt"     # « Secret Files » de Render : il suffit d'y déposer cookies.txt
_cookie_copy = {}

def _cookie_file():
    """Cookies YouTube : YTDLP_COOKIES, sinon le fichier secret de Render. Copié dans un dossier modifiable,
    car yt-dlp réécrit le fichier et les fichiers secrets de Render sont en lecture seule."""
    src = os.environ.get("YTDLP_COOKIES") or COOKIE_SECRET
    if not os.path.isfile(src):
        return ""
    if os.access(src, os.W_OK):
        return src
    if src not in _cookie_copy:
        dst = os.path.join(tempfile.gettempdir(), "ytdlp_cookies.txt")
        try:
            shutil.copyfile(src, dst)
            _cookie_copy[src] = dst
        except OSError:
            return ""
    return _cookie_copy[src]

def _net_opts():
    """Options réseau : moteur JavaScript pour YouTube (obligatoire depuis fin 2025), cookies / proxy optionnels."""
    o = {}
    rts = {rt: {} for rt in ("deno", "node", "bun") if shutil.which(rt)}
    if rts:
        o["js_runtimes"] = rts
    ck = _cookie_file()
    if ck:
        o["cookiefile"] = ck
    if os.environ.get("YTDLP_PROXY"):
        o["proxy"] = os.environ["YTDLP_PROXY"]
    if not ck:   # sans cookies : plusieurs façons de demander à YouTube ; avec cookies, la normale suffit (moins de requêtes)
        o["extractor_args"] = {"youtube": {"player_client": ["default", "tv", "web_safari", "mweb"]}}
    return o

def _score(c, title, author, want):
    """Plus c'est haut, plus la version ressemble au titre Spotify. Négatif = à éviter."""
    ct = _norm(c["title"] + " " + c["chan"])
    tk, ak = _tokens(title), _tokens(author.split(",")[0])
    sc = 0.0
    if tk:
        sc += 4.0 * sum(1 for w in tk if w in ct) / len(tk)
    if ak:
        sc += 2.0 * sum(1 for w in ak if w in ct) / len(ak)
    want_bad = _norm(title + " " + author)
    for w in BAD_WORDS:
        if w in ct and w not in want_bad:
            sc -= 2.5
    if "topic" in c["chan"].lower() or "official audio" in c["title"].lower():
        sc += 1.5
    if want and c["duration"]:
        diff = abs(c["duration"] - want)
        if diff <= max(4, want * 0.03): sc += 4.0
        elif diff <= max(8, want * 0.08): sc += 2.0
        elif diff <= max(15, want * 0.2): sc -= 0.5
        else: sc -= 6.0
    elif want and not c["duration"]:
        sc -= 0.5
    return sc

SAME_RECORDING = {"remaster", "edit"}      # même enregistrement, la durée départage

def audio_from_search(opts, title, author, want):
    """Cherche le titre sur YouTube puis SoundCloud avec plusieurs formulations, classe les résultats
    (titre, artiste, durée) et essaie les meilleurs jusqu'à ce qu'un téléchargement réussisse."""
    first = re.split(r",|&| feat\.?| ft\.?", author or "")[0].strip()
    title = song_title(title)
    clean = re.sub(r"\s*[\(\[].*?[\)\]]", "", title).strip() or title
    queries = []
    for qq in (f"{first} {clean}".strip(), f"{first} - {title} audio".strip(" -"),
               f"{clean} {author}".strip(), f"{clean} official audio".strip()):
        if qq and qq.lower() not in [x.lower() for x in queries]:
            queries.append(qq)
    required = set(normalize(clean).split()) - STOP
    if not required:
        required = set(normalize(clean).split())
    artist = set(normalize(first).split()) - STOP
    t0, tried, seen, last = time.time(), 0, set(), None
    tol = max(6, want * 0.05) if want else 0
    base = out_tmpl(opts).split(".%(")[0]
    ext = audio_ext(opts)
    best = None                                  # (écart, info) : la plus proche, gardée de côté si aucune n'a la bonne durée

    def _park(keep):
        """Met de côté (ou efface) le fichier d'une version à la mauvaise durée avant l'essai suivant."""
        f = base + "." + ext
        if base and os.path.exists(f):
            if keep: os.replace(f, base + ".alt." + ext)
            else: os.remove(f)
    for qi_, query in enumerate(queries):
        if time.time() - t0 > 85 or tried >= 7 or (qi_ > 1 and yt_blocked()):      # SoundCloud seul : deux formulations suffisent
            break
        pools = [search_candidates("ytsearch", query, 6)]
        if qi_ == 0 or not pools[0] or yt_blocked():
            pools.append(search_candidates("scsearch", query, 20 if yt_blocked() else 6))
        cands = []
        for p in pools:
            for c in p:
                if c["url"] in seen:
                    continue
                words = set(normalize(c["title"]).split())
                if required and len(required & words) < .75 * len(required):
                    continue
                if artist and not artist.intersection(words | set(normalize(c["chan"]).split())):
                    continue
                if versions(title) - SAME_RECORDING != versions(c["title"]) - SAME_RECORDING or other_version(title, c["title"]):
                    continue
                if wrong_song(required, c["title"]):
                    continue
                if want and c["duration"] and abs(c["duration"] - want) > max(10, want * .08):
                    continue
                extra = extra_words(title, author, c["title"])
                if extra > 1 and c["src"] == "scsearch":
                    continue
                c["score"] = _score(c, title, author, want) - .4 * extra
                cands.append(c)
        cands.sort(key=lambda c: -c["score"])
        for c in cands:
            if c["score"] < 1.5 and tried >= 2:
                continue            # trop éloigné du titre demandé
            if time.time() - t0 > 85 or tried >= 7:
                break
            if c["src"] == "ytsearch" and yt_blocked():
                continue
            seen.add(c["url"]); tried += 1
            try:
                o = dict(opts); o.update(_net_opts())
                with yt_dlp.YoutubeDL(o) as y:
                    info = y.extract_info(c["url"], download=True)
                if info and info.get("entries"):
                    info = info["entries"][0]
                if base and not os.path.exists(base + "." + ext):
                    raise RuntimeError("refusé par le filtre (trop long, en direct ou trop lourd)")
                gap = abs(float(info.get("duration") or 0) - want) if want and info.get("duration") else 0
                if gap > max(10, want * .08):
                    _park(False)
                    continue
                if gap > tol:
                    log.info("Spotify « %s » : %s a la mauvaise durée (écart %.0f s), on continue", query, c["url"], gap)
                    if best is None or gap < best[0]:
                        best = (gap, info); _park(True)
                    else:
                        _park(False)
                    continue
                if base and os.path.exists(base + ".alt." + ext):
                    os.remove(base + ".alt." + ext)
                log.info("Spotify « %s » → %s (%s) score=%.1f", query, c["src"], c["url"], c["score"])
                return info
            except Exception as ex:
                last = str(ex)[:300]
                if DRM_RE.search(last):
                    tried -= 1          # son officiel protégé : refusé en 1 s, ne compte pas comme un essai
                if c["src"] == "ytsearch":
                    _note_yt_error(last)
                log.warning("Téléchargement %s échoué (%s) : %s", c["src"], c["url"], last)
    if best:                                     # aucune version exacte : la plus proche plutôt que rien
        if base and os.path.exists(base + ".alt." + ext):
            os.replace(base + ".alt." + ext, base + "." + ext)
        log.warning("Spotify : « %s - %s » sans version exacte, écart %.0f s", author, title, best[0])
        return best[1]
    log.warning("Spotify : aucune version trouvée pour « %s - %s » (%d essais)", author, title, tried)
    return None


def _loose(t):
    # sans accents (« Privilège » = « Privilege »), minuscules, ponctuation retirée
    return [w for w in normalize(t).split() if w not in STOP and len(w) > 1]

TWIN_NOISE = re.compile(r"[\(\[][^)\]]*[\)\]]|\b(?:official|officiel(?:le)?|music|video|vid[ée]o|clip|audio|lyrics?|paroles?|"
                        r"hd|4k|visualizer|mv|fr|en|sous[- ]titres?)\b", re.I)

def clean_title(title, author=""):
    """« Artiste - Titre (Official Video) » → (titre, artiste) sans le bruit des chaînes YouTube."""
    title = re.sub(r"\s+", " ", TWIN_NOISE.sub(" ", str(title or "").replace("_", " "))).strip(" -|")   # « JUL _-_ La Zone »
    author = re.sub(r"\s*(?:-\s*Topic|VEVO|Official)$", "", str(author or ""), flags=re.I).strip()
    m = re.match(r"^(.+?)\s+[-–—|:~]+\s+(.+)$", title)
    if m:
        author, title = m.group(1).strip(), m.group(2).strip()
    elif TWIN_NOISE.search(author):
        author = ""                                  # « RAP2TESS OFFICIEL » : une chaîne qui republie, pas l'artiste
    return title, author

# Sons officiels de SoundCloud : protégés, yt-dlp ne peut pas les lire (« This video is DRM protected »)
DRM_RE = re.compile(r"DRM", re.I)

# Copies à refuser : instrumentales, beats, karaokés, reprises… (sauf si c'est justement ce qui est demandé)
OTHER_VERSION = re.compile(r"\b(?:[a-z]*beats?|instru(?:mental)?|karaoke|remake|cover|reprise|prod|8d|nightcore|bass ?boost(?:ed)?|"
                           r"edit|(?<!original )mix|bootleg|flip|rework|rearrang\w*|orchestral|piano|guitare?|acapella|medley|reversed|demo|"
                           r"snippet|teaser|amapiano|techno|hardstyle|frenchcore|jersey club|sped|free (?:dl|download))\b", re.I)

def other_version(wanted, candidate):
    """Vrai si la copie est une autre version que le titre demandé (instrumentale, remix, slowed…)."""
    plain_wanted, plain = normalize(wanted), normalize(candidate)
    if versions(candidate) - versions(wanted):
        return True
    return any(m.group(0).lower() not in plain_wanted for m in OTHER_VERSION.finditer(plain))

SUFFIX_RE = re.compile(r"\s+[-–]\s+(?:\d{4}\s+)?(?:(?:digital\s+)?remaster(?:ed)?|radio edit|single version|album version|mono|stereo|"
                       r"bonus track|original version)\b.*$", re.I)

def song_title(title):
    """« Bohemian Rhapsody - Remastered 2011 » (façon Spotify) → « Bohemian Rhapsody » : c'est le même enregistrement."""
    return SUFFIX_RE.sub("", title).strip() or title

def wrong_song(words, candidate):
    """Vrai si le titre cherché n'est qu'entre parenthèses : « Ninho - Mood (Jefe) » est « Mood », de l'album Jefe."""
    main = set(normalize(re.sub(r"[\(\[][^)\]]*[\)\]]", " ", candidate)).split())
    return bool(main) and not main & set(words)

PLAIN_WORDS = {"officiel", "officielle", "music", "musique", "clip", "lyrics", "lyric", "paroles", "parole", "letra", "hd", "hq", "4k", "visualizer",
               "visualiser", "mv", "son", "song", "nouveau", "new", "explicit", "album", "single", "full", "original", "mix", "mp3", "prod", "by"}

def extra_words(title, author, candidate):
    """Mots de la copie qui ne viennent ni du titre ni de l'artiste : à partir de 2, c'est un mélange ou une autre version
    (« … X One Of The Girls », « … (DJ ITZKO) Final »). Les invités (« feat. … ») ne comptent pas."""
    plain = re.sub(r"\b(?:feat|ft|featuring|avec)\b\.?[^()\[\]–-]*", " ", str(candidate or ""), flags=re.I)
    known = set(normalize(title).split()) | set(normalize(author).split()) | PLAIN_WORDS | STOP
    return sum(1 for w in set(normalize(plain).split()) - known if len(w) > 1 and not w.isdigit())

def soundcloud_twin(opts, title, author, want):
    """Le même son sur SoundCloud, quand YouTube refuse de le donner. None si rien ne ressemble assez."""
    asked = title
    title, author = clean_title(title, author)
    tk, artist = _loose(title), set(_loose(author))
    if not tk:
        return None
    cands, seen = [], set()
    for q in dict.fromkeys((f"{author} {title}".strip(), title)):
        for c in search_candidates("scsearch", q, 20):
            if c["url"] in seen:
                continue
            seen.add(c["url"])
            ct = set(_loose(c["title"] + " " + c["chan"]))
            log.info("  SoundCloud « %s » : %s | %s | %ss", q, c["title"][:60], c["chan"][:30], c["duration"])
            match = sum(1 for w in tk if w in ct) / len(tk)
            if other_version(asked, c["title"] + " " + c["chan"]) or versions(asked) - versions(c["title"]) or wrong_song(tk, c["title"]):
                continue                                 # « Ninho Privilege | TECHNOBEAT » : l'instrumentale, pas le morceau
            if artist and not artist & ct:
                continue                                 # artiste connu : jamais « Pretty Privilege » de quelqu'un d'autre
            if match >= 0.6 and not (want and c["duration"] and abs(c["duration"] - want) > max(20, want * 0.15)):
                extra = extra_words(asked, author, c["title"])
                if extra > 1:
                    continue
                cands.append((-match, extra, abs((c["duration"] or 0) - want) if want else 0, c["url"]))
        if cands:
            break
    log.info("Copie SoundCloud de « %s » : %d possible(s) %s", title, len(cands), [c[-1] for c in sorted(cands)[:3]])
    fails = 0
    for *_, u in sorted(cands):
        if fails >= 3:
            break
        try:
            o = dict(opts); o.update(_net_opts())
            if o.get("postprocessors"):                 # SoundCloud donne du mp3 : copié tel quel, sans réencodage
                o["postprocessors"] = [dict(o["postprocessors"][0], preferredcodec="mp3")]
            tmpl, want_ext = out_tmpl(o), audio_ext(o)   # lus avant : yt-dlp réécrit « outtmpl » dans o
            with yt_dlp.YoutubeDL(o) as y:
                info = y.extract_info(u, download=True)
            if not any(os.path.exists(tmpl.replace("%(ext)s", e)) for e in (want_ext, "mp3", "m4a")):
                log.warning("Copie SoundCloud %s : aucun fichier audio produit (%s)", u, glob.glob(tmpl.replace("%(ext)s", "*")))
                fails += 1
                continue                                 # refusé par le filtre : pas de fichier
            log.info("YouTube indisponible : « %s » récupéré sur SoundCloud (%s)", title, u)
            return info
        except Exception as ex:
            log.warning("Téléchargement SoundCloud échoué (%s) : %s", u, str(ex)[:300])
            fails += 0 if DRM_RE.search(str(ex)) else 1
    return None


# ── Recherche de sons et de sources audio compatibles ──
SPOTIFY_ID = os.environ.get("SPOTIFY_CLIENT_ID", "")
SPOTIFY_SECRET = os.environ.get("SPOTIFY_CLIENT_SECRET", "")
FIND_N, FIND_MAX_DUR, FIND_TIMEOUT = 5, 1200, 18
_find_cache, _sp_token = {}, {"t": "", "exp": 0}
_find_live = {}                          # recherches en cours : la 2e demande de l'appli attend celle de la 1re au lieu de la relancer
# Fils partagés par toutes les recherches (8 requêtes × 3 plateformes, comme avant) : des recherches bloquées attendent leur tour
# au lieu de s'empiler sans limite en arrière-plan.
_FIND_POOL = concurrent.futures.ThreadPoolExecutor(24, thread_name_prefix="find")

def _cover(e, src):
    if src == "youtube" and e.get("id"):
        return f"https://i.ytimg.com/vi/{e['id']}/mqdefault.jpg"
    best = ""
    for t in e.get("thumbnails") or []:
        u = str(t.get("url") or "")
        if u.startswith("https://"):
            best = u
            if (t.get("width") or 0) >= 300:
                break
    return best or (str(e.get("thumbnail") or "") if str(e.get("thumbnail") or "").startswith("https://") else "")

def _find_items(entries, src):
    out = []
    for e in entries or []:
        if not e:
            continue
        if src == "youtube":
            url = f"https://www.youtube.com/watch?v={e['id']}" if e.get("id") else str(e.get("url") or "")
        else:
            url = str(e.get("webpage_url") or e.get("url") or "").split("?")[0]
        if not FIND_URL_RE.match(url):
            continue
        try: d = int(float(e.get("duration") or 0))
        except Exception: d = 0
        if not d or d > FIND_MAX_DUR:
            continue                                   # direct, ou mix de plusieurs heures
        author = re.sub(r"\s*-\s*Topic$", "", str(e.get("uploader") or e.get("channel") or ""))[:60]
        out.append({"src": src, "url": url, "title": str(e.get("title") or "")[:120], "author": author,
                    "duration": d, "cover": _cover(e, src)})
        if len(out) >= 30:
            break
    return out

def _rank(q, items):
    return rank_search(q, items)


def find_public(query):
    rows = q("SELECT id,url,title,author,cover,duration,edit FROM posts ORDER BY created DESC LIMIT 250")
    tracks = [dict(id=row.id, src="tikwave", url=row.url, title=row.title or "", author=row.author or "",
                   cover=live_cover(row.cover), duration=row.duration or 0, **published_audio(row.edit)) for row in rows]
    return rank_search(query, tracks, minimum=0.6)[:25]


def find_response(query, pools, page, unavailable=(), pending=()):
    start, end = page * FIND_N, (page + 1) * FIND_N
    results = {source: tracks[start:end] for source, tracks in pools.items() if source != "tikwave" or tracks}
    ordered = _rank(query, [track for tracks in results.values() for track in tracks])
    return jsonify(q=query, sources=list(results), results=results,
                   ordered=[dict(track, versions=sorted(versions(track["title"])), ready=is_ready(track)) for track in ordered],
                   unavailable=list(unavailable), pending=list(pending),
                   more=any(len(tracks) > end for tracks in pools.values()))


def _find_yd(prefix, q, n):
    o = {"quiet": True, "extract_flat": True, "skip_download": True, "socket_timeout": 9, "retries": 0}
    o.update(_net_opts())
    with yt_dlp.YoutubeDL(o) as y:
        return (y.extract_info(f"{prefix}{n}:{q}", download=False) or {}).get("entries") or []

def find_yt(q):
    return _find_items(_find_yd("ytsearch", q, 30), "youtube")

def find_sc(q):
    return _find_items(_find_yd("scsearch", q, 25), "soundcloud")

def find_spotify(q):
    """Métadonnées des titres Spotify via l’API officielle."""
    if time.time() > _sp_token["exp"]:
        tok = base64.b64encode(f"{SPOTIFY_ID}:{SPOTIFY_SECRET}".encode()).decode()
        req = urllib.request.Request("https://accounts.spotify.com/api/token", data=b"grant_type=client_credentials",
                                     headers={"Authorization": "Basic " + tok, "Content-Type": "application/x-www-form-urlencoded"})
        with urllib.request.urlopen(req, timeout=8) as r:
            j = json.loads(r.read())
        _sp_token.update(t=j["access_token"], exp=time.time() + int(j.get("expires_in", 3600)) - 60)
    req = urllib.request.Request("https://api.spotify.com/v1/search?" + urllib.parse.urlencode({"q": q, "type": "track", "limit": FIND_N}),
                                 headers={"Authorization": "Bearer " + _sp_token["t"]})
    with urllib.request.urlopen(req, timeout=8) as r:
        items = json.loads(r.read()).get("tracks", {}).get("items") or []
    out = []
    for it in items:
        imgs = (it.get("album") or {}).get("images") or []
        out.append({"src": "spotify", "url": f"https://open.spotify.com/track/{it.get('id', '')}", "title": str(it.get("name") or "")[:120],
                    "author": ", ".join(a.get("name", "") for a in it.get("artists") or [])[:60],
                    "duration": int((it.get("duration_ms") or 0) / 1000), "cover": (imgs[1] if len(imgs) > 1 else imgs[0])["url"] if imgs else ""})
    return [x for x in out if SPT_RE.match(x["url"])]

@app.get("/api/find")
def find():
    q = re.sub(r"\s+", " ", str(request.args.get("q", ""))).strip()[:100]
    if len(q) < 2:
        return err("Écris au moins 2 lettres")
    _LAST_ASK[0] = time.monotonic()
    if request.args.get("scope") == "tikwave":
        if limited("find-local:" + ip(), 60, 600):
            return err("Trop de recherches d'un coup, patiente un peu", 429)
        return find_response(q, {"tikwave": find_public(q)}, 0)
    jobs = {"youtube": find_yt, "soundcloud": find_sc}
    if SPOTIFY_ID and SPOTIFY_SECRET:
        jobs["spotify"] = find_spotify
    page = to_int(request.args.get("page"), 0, 0, 5)
    key = (q.casefold(), tuple(jobs))
    hit = _find_cache.get(key)
    if hit and time.monotonic() - hit[0] < 900:
        return find_response(q, dict(hit[1], tikwave=find_public(q)), page)
    live = _find_live.get(key)
    if not live:
        if limited("find:" + ip(), 30, 600):
            return err("Trop de recherches d'un coup, patiente un peu", 429)
        for k in [k for k, v in list(_find_live.items()) if time.monotonic() - v[0] > 60]:
            _find_live.pop(k, None)                       # recherches dont la suite n'a jamais été demandée
        live = _find_live[key] = (time.monotonic(), {k: _FIND_POOL.submit(f, q) for k, f in jobs.items()})
    started, futs = live
    end = started + FIND_TIMEOUT                              # un seul délai pour toutes les plateformes

    def ready(f):
        try: return list(distinct_catalog_tracks(_rank(q, f.result(timeout=0))))[:30] if f.done() else []
        except Exception: return []
    if request.args.get("fast") and not page:                 # l'appli montre tout de suite la plateforme la plus rapide,
        left = set(futs.values())                             #  puis redemande sans « fast » pour avoir le reste
        while left and not any(ready(f) for f in futs.values()):
            done, left = concurrent.futures.wait(left, timeout=max(0, end - time.monotonic()),
                                                 return_when=concurrent.futures.FIRST_COMPLETED)
            if not done:
                break
        pending = [k for k, f in futs.items() if not f.done()]
        first = {k: ready(f) for k, f in futs.items() if f.done()}
        if pending and any(first.values()):
            return find_response(q, dict(first, tikwave=find_public(q)), 0, pending=pending)
    out, unavailable = {}, []
    try:
        for k, f in futs.items():
            try:
                ranked = _rank(q, f.result(timeout=max(0, end - time.monotonic())))
                out[k] = list(distinct_catalog_tracks(ranked))[:30]   # recherche plus profonde : jusqu'à 6 pages par plateforme
            except Exception as e:
                unavailable.append(k)
                log.warning("Recherche %s échouée pour « %s » : %s", k, q, str(e)[:200])
                out[k] = []
    finally:
        _find_live.pop(key, None)
        for f in futs.values():
            f.cancel()                                   # pas encore lancée : on l'oublie ; bloquée : elle finit en arrière-plan, la réponse part

    if any(out.values()) and not unavailable:
        if len(_find_cache) >= 300:
            _find_cache.clear()
        _find_cache[key] = (time.monotonic(), out)
    return find_response(q, dict(out, tikwave=find_public(q)), page, unavailable)


PROVIDER_OEMBED = {
    "youtube": "https://www.youtube.com/oembed",
    "soundcloud": "https://soundcloud.com/oembed",
    "spotify": "https://open.spotify.com/oembed",
}


def provider_json(endpoint, params):
    req = urllib.request.Request(endpoint + "?" + urllib.parse.urlencode(params), headers={"User-Agent": UA})
    # The origin is fixed by the caller. Never follow redirects from metadata services.
    with urllib.request.build_opener(_Stop()).open(req, timeout=6) as response:
        return json.loads(response.read(256 * 1024))


def resolve_soundcloud_link(url):
    for _ in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with _OP.open(req, timeout=3):
                return None
        except urllib.error.HTTPError as error:
            target = error.headers.get("Location")
            if error.code not in (301, 302, 303, 307, 308) or not target:
                return None
            link = provider_link(urllib.parse.urljoin(url, target))
            if not link or link[0] != "soundcloud":
                return None
            _, url, _ = link
            if url.startswith("https://soundcloud.com/"):
                return url
        except OSError:
            return None
    return None


@app.post("/api/stream-source")
def stream_source():
    if limited("stream-source:" + ip(), 50, 600):
        return err("Trop de demandes, réessaie dans un instant", 429)
    raw = body().get("url")
    link = provider_link(raw) if isinstance(raw, str) and len(raw) <= 500 else None
    if not link:
        return err("Lien musical invalide")
    kind, url, video = link
    if kind == "soundcloud" and not url.startswith("https://soundcloud.com/"):
        canonical = resolve_soundcloud_link(url)
        if not canonical:
            return err("Ce morceau est indisponible ou privé", 404, open_url=url)
        url = canonical
    key = os.environ.get("YOUTUBE_DATA_API_KEY", "")
    embed = kind == "soundcloud"
    data = {}
    if kind == "youtube" and key:
        try:
            details = provider_json("https://www.googleapis.com/youtube/v3/videos",
                                    {"part": "status,snippet", "id": video, "key": key})
            result = next(iter(details.get("items", [])), {}) if isinstance(details, dict) else {}
            status = result.get("status", {})
            embed = status.get("embeddable") is True and status.get("madeForKids") is False
            snippet = result.get("snippet", {})
            data = {"title": snippet.get("title"), "author_name": snippet.get("channelTitle"),
                    "thumbnail_url": snippet.get("thumbnails", {}).get("high", {}).get("url")}
        except (OSError, ValueError, TypeError):
            log.warning("La vérification YouTube a échoué")
    if not isinstance(data, dict) or not data.get("title"):
        try:
            data = provider_json(PROVIDER_OEMBED[kind], {"url": url, "format": "json"})
        except urllib.error.HTTPError as error:
            log.info("Métadonnées %s indisponibles (HTTP %s)", kind, error.code)
            if error.code in {401, 403, 404, 410}:
                return err("Ce morceau est indisponible ou privé", 404, open_url=url)
            return err("La source ne répond pas pour le moment", 502, open_url=url)
        except (OSError, ValueError, TypeError):
            log.warning("Métadonnées %s indisponibles", kind)
            return err("La source ne répond pas pour le moment", 502, open_url=url)
    if not isinstance(data, dict) or not data.get("title"):
        return err("Ce morceau est indisponible ou privé", 404, open_url=url)
    cover = str(data.get("thumbnail_url") or "")[:500]
    return jsonify(url=url, source=kind, title=str(data["title"])[:120],
                   author=str(data.get("author_name") or "")[:60],
                   cover=cover if cover.startswith("https://") else "", embed=embed)


@app.post("/api/extract")
def extract():
    if limited("extract:" + ip(), 40, 600):
        return err("Trop de conversions d'un coup, patiente un peu", 429)
    _LAST_ASK[0] = time.monotonic()
    nettoyer()
    b = body()
    # Gratuit (ou anonyme) quand l'abonnement est actif : stockage en ligne imposé, jamais de fichier local.
    forced = paywall_on() and not request_premium()
    online = R2_OK and (b.get("store") == "online" or forced)
    return extraire(b, online, forced)


# ── Téléchargement de playlist qui continue appli fermée ──
# L'appli envoie toute sa file : un fil du serveur convertit chaque son et le range sur R2 (clé partagée meta/…),
#  même si la page disparaît. À son retour, /api/extract trouve le son déjà prêt et répond tout de suite.
PREFETCH_MAX, PREFETCH_QUEUE_MAX = 50, 300
# Une conversion à la fois : l'offre gratuite de Render (512 Mo) ne tient pas deux téléchargements YouTube en parallèle
_CONVERSIONS = threading.BoundedSemaphore(1)
_WAITING, _WAITING_LOCK, WAITING_MAX = [0], threading.Lock(), 4      # demandes qui attendent leur tour (sinon elles occupent les 16 fils)
os.environ.setdefault("DENO_V8_FLAGS", "--max-old-space-size=160")   # moteur JavaScript de YouTube : mémoire plafonnée
_pf_q, _pf_lock, _pf_thread = collections.deque(), threading.Lock(), [None]


def _pf_worker():
    while True:
        with _pf_lock:
            if not _pf_q:
                _pf_thread[0] = None
                return
            item = _pf_q.popleft()
        try:
            with app.test_request_context("/api/extract", method="POST"):
                nettoyer()
                extraire(item, True, False)
        except Exception as e:
            log.warning("Préparation en arrière-plan échouée (%s) : %s", item.get("url", "")[:80], str(e)[:200])


@app.post("/api/prefetch")
def prefetch():
    b = body()
    forced = paywall_on() and not request_premium()
    if not R2_OK or not (b.get("store") == "online" or forced):
        return jsonify(ok=True, queued=0)        # stockage sur l'appareil : le fichier doit de toute façon venir jusqu'au téléphone
    if limited("prefetch:" + ip(), 5, 600):
        return err("Trop de conversions d'un coup, patiente un peu", 429)
    items, seen = [], set()
    for it in b.get("items") if isinstance(b.get("items"), list) else []:
        if not isinstance(it, dict) or not isinstance(it.get("url"), str):
            continue
        url = it["url"].strip()[:500]
        source = provider_link(url)
        if source:
            url = source[1]
            if source[0] == "spotify" and not str(it.get("title") or "").strip():
                continue
        elif not TT_RE.match(url):
            continue
        k = (url, str(it.get("title") or "")[:120] if source and source[0] == "spotify" else "")
        if k in seen:
            continue
        seen.add(k)
        try: dur = int(float(it.get("duration") or 0))
        except Exception: dur = 0
        items.append({"url": url, "title": str(it.get("title") or "")[:120], "author": str(it.get("author") or "")[:60],
                      "duration": dur, "store": "online"})
        if len(items) >= PREFETCH_MAX:
            break
    with _pf_lock:
        items = items[:max(0, PREFETCH_QUEUE_MAX - len(_pf_q))]
        _pf_q.extend(items)
        if items and _pf_thread[0] is None:
            _pf_thread[0] = threading.Thread(target=_pf_worker, name="prefetch", daemon=True)
            _pf_thread[0].start()
    return jsonify(ok=True, queued=len(items))


# ── Sons préparés la nuit ──
# Tout ce qui se lance d'un toucher (sons publiés, playlists publiques les plus aimées, ambiances du DJ) est converti d'avance,
#  une fois par nuit après 3 h (heure de Paris) ; si la machine dormait, au premier moment calme de la journée.
DJ_MOODS = ("chill lofi", "workout phonk", "party dance hits", "sad songs", "love songs", "lofi study beats")   # mêmes recherches que DJ_MOODS de l'appli
NIGHT_MAX, NIGHT_QUIET_S, NIGHT_MAX_BYTES = 20, 120, 8 << 30            # peu et espacé : YouTube bloque vite un serveur gourmand ; 8 Go : on s'arrête avant la fin des 10 Go gratuits de R2
night_key = lambda ts: paris_day(ts - 3 * 3600)


def night_state(save=None):
    """{"day", "tried", "end"} gardé sur R2 : une machine endormie ou redémarrée en pleine nuit reprend où elle en était."""
    where = dict(Bucket=os.environ["R2_BUCKET"], Key="night.json")
    if save is not None:
        s3().put_object(**where, Body=json.dumps(save).encode(), ContentType="application/json")
        return save
    try:
        return json.loads(s3().get_object(**where)["Body"].read())
    except Exception:
        return {}


def night_due(now, quiet):
    if quiet < NIGHT_QUIET_S or _pf_q or _WAITING[0]:
        return False
    state = night_state()
    return state.get("day") != night_key(now) or not state.get("end")


def night_targets():
    out = [{"url": r.url, "title": r.title or "", "author": r.author or "", "duration": r.duration or 0}
           for r in q(POST_SELECT + "WHERE COALESCE(p.edit,'')='' ORDER BY likes DESC, p.created DESC LIMIT 25")]
    for r in q(PL_SELECT + "WHERE p.tracks <> '[]' ORDER BY likes DESC, p.updated DESC LIMIT 6"):
        out += [{k: t.get(k) or ("" if k != "duration" else 0) for k in ("url", "title", "author", "duration")} for t in json.loads(r.tracks)[:8]]
    for mood in DJ_MOODS:
        try:
            out += [t for t in list(distinct_catalog_tracks(_rank(mood, find_yt(mood))))[:FIND_N] if 45 <= t["duration"] <= 720]
        except Exception as e:
            log.warning("Préparation de nuit : « %s » introuvable (%s)", mood, str(e)[:120])
    return out


def prepare_night(day, limit=NIGHT_MAX, pause=30):
    state = night_state()
    tried = state["tried"] if state.get("day") == day else []
    for t in night_targets():
        if len(tried) >= limit or _STORED["bytes"] >= NIGHT_MAX_BYTES:
            break
        link = provider_link(t["url"])
        if t["url"] in tried or is_ready(t) or link and link[0] == "youtube" and yt_blocked():
            continue
        while _pf_q or _WAITING[0] or _LAST_ASK[0] and time.monotonic() - _LAST_ASK[0] < NIGHT_QUIET_S:
            time.sleep(10)                                   # quelqu'un cherche ou attend un son : il passe d'abord
        tried.append(t["url"])
        night_state({"day": day, "tried": tried})
        try:
            with app.test_request_context("/api/extract", method="POST"):
                nettoyer()
                extraire({**{k: t[k] for k in ("url", "title", "author", "duration")}, "store": "online"}, True, False)
        except Exception as e:
            log.warning("Préparation de nuit échouée (%s) : %s", t["url"][:80], str(e)[:200])
        time.sleep(pause)
    night_state({"day": day, "tried": tried, "end": True})
    return len(tried)


def _night_loop():
    start, loaded = time.monotonic(), False
    while True:
        try:
            now = time.time()
            if not loaded:                                   # sans la liste, pas de préparation : elle dit aussi la place prise
                load_ready()
                loaded = True
                log.info("%d sons déjà prêts (%d Mo)", len(_READY), _STORED["bytes"] >> 20)
            elif os.environ.get("NIGHT_PREPARE", "1") != "0" and night_due(now, time.monotonic() - max(start, _LAST_ASK[0])):
                log.info("Préparation de nuit : %d sons", prepare_night(night_key(now)))
        except Exception as e:
            log.warning("Sons prêts ou préparation de nuit : %s", str(e)[:200])
        time.sleep(60)


def out_tmpl(opts):
    """Modèle du nom de fichier ; yt-dlp le transforme en dict {"default": …} dès qu'il a servi."""
    v = opts.get("outtmpl", "")
    return str(v.get("default", "")) if isinstance(v, dict) else str(v)


def audio_ext(opts):
    """Extension du fichier final choisie par la conversion (mp3 ou m4a)."""
    return (opts.get("postprocessors") or [{}])[0].get("preferredcodec", "mp3")


def cleanup_conversion(uid, keep_mp3=False):
    for path in glob.glob(f"audio/{uid}.*"):
        if keep_mp3 and path.endswith((".mp3", ".m4a")):
            continue
        try:
            os.remove(path)
        except OSError:
            pass


def twin_key(url, title, author, duration):
    return hashlib.sha1(f"twin|{url}|{title}|{author}|{duration}".encode()).hexdigest()


def sound_keys(kind, url, title, author, want):
    """Noms possibles d'un son sur R2 : le son lui-même, puis la copie trouvée ailleurs quand la plateforme a refusé."""
    # Spotify : le son vient du titre envoyé par l'appli, la clé en dépend (sinon le premier venu choisit le son de tous)
    keys = [hashlib.sha1((f"{url}|{title}|{author}|{want}" if kind == "spotify" else url).encode()).hexdigest()]
    if kind in ("youtube", "soundcloud") and title:
        keys.append(twin_key(url, title, author, want))
    return keys


# ── Sons déjà convertis ──
# La liste des fiches meta/ de R2 est lue au démarrage puis tenue à jour : la recherche sait quels sons démarrent tout de suite
#  sans une seule lecture R2 de plus.
_READY, _STORED, _LAST_ASK = set(), {"bytes": 0}, [0.0]      # _LAST_ASK : dernière recherche ou conversion demandée par quelqu'un


def load_ready():
    bucket = os.environ["R2_BUCKET"]
    for page in s3().get_paginator("list_objects_v2").paginate(Bucket=bucket, Prefix="meta/"):
        _READY.update(o["Key"][5:-5] for o in page.get("Contents", []))
    _STORED["bytes"] = sum(o["Size"] for page in s3().get_paginator("list_objects_v2").paginate(Bucket=bucket, Prefix="audio/")
                           for o in page.get("Contents", []))


def is_ready(track):
    link = provider_link(str(track.get("url") or ""))
    kind, url = (link[0], link[1]) if link else ("tiktok", str(track.get("url") or ""))
    return any(k in _READY for k in sound_keys(kind, url, track.get("title") or "", track.get("author") or "", track.get("duration") or 0))


def local_copy(meta):
    """Son déjà rangé sur R2, demandé par quelqu'un qui garde ses sons sur son appareil : copié ici au lieu d'être reconverti."""
    name = meta["audio_url"].rsplit("/", 1)[1]
    if not MEDIA_RE.match("audio/" + name):
        raise ValueError(name)
    uid = uuid.uuid4().hex
    path = f"audio/{uid}.{name.rsplit('.', 1)[1]}"
    s3().download_file(os.environ["R2_BUCKET"], "audio/" + name, path)
    return dict(meta, id=uid, remote=False, audio_url="/" + path)


def extraire(b, online, forced):
    raw = str(b.get("url", "")).strip()[:500]
    title_in, author_in = str(b.get("title") or "")[:120], str(b.get("author") or "")[:60]
    try: want = max(0, int(float(b.get("duration") or 0)))
    except Exception: want = 0
    provider = provider_link(raw)
    if provider:
        kind, url = provider[0], provider[1]
        if kind == "soundcloud" and not url.startswith("https://soundcloud.com/"):
            url = resolve_soundcloud_link(url)
            if not url:
                return err("Ce morceau est indisponible ou privé", 404)
        if kind == "spotify" and not title_in.strip():
            return err("Lien musical invalide")
    else:
        kind, url = "tiktok", trouver_lien(raw)
        if not url or not TT_RE.match(url):
            return err("Lien TikTok invalide")
    keys = sound_keys(kind, url, title_in, author_in, want)
    key = keys[0]
    def cached():
        for candidate in keys:
            if not online and candidate not in _READY:
                continue
            try:
                m = json.loads(s3().get_object(Bucket=os.environ["R2_BUCKET"], Key=f"meta/{candidate}.json")["Body"].read())
                if kind in ("youtube", "soundcloud"):
                    m.update(title=title_in or m.get("title", ""), author=author_in or m.get("author", ""))
                out = jsonify(**(m if online else local_copy(m)))
                _READY.add(candidate)
                return out
            except Exception:
                _READY.discard(candidate)
        return None

    hit = cached()
    if hit is not None:
        return hit
    waited = not _CONVERSIONS.acquire(blocking=False)
    if waited:
        with _WAITING_LOCK:
            if _WAITING[0] >= WAITING_MAX:         # la file est pleine : refus immédiat, les fils restent libres
                return err("Serveur occupé, réessaie dans un instant", 503, retry=True)
            _WAITING[0] += 1
        try:
            got = _CONVERSIONS.acquire(timeout=75)  # on attend son tour au lieu de refuser tout de suite
        finally:
            with _WAITING_LOCK:
                _WAITING[0] -= 1
        if not got:
            return err("Trop de demandes, réessaie dans un instant", 503, retry=True)
    uid = uuid.uuid4().hex
    try:
        # La file de playlist a pu terminer exactement ce morceau entre-temps.
        if waited:
            hit = cached()
            if hit is not None:
                return hit
        return convert_file(url, key, online, forced, uid, kind=kind, title_in=title_in, author_in=author_in, want=want)
    except Exception:
        cleanup_conversion(uid)
        raise
    finally:
        _CONVERSIONS.release()
        gc.collect()                                  # rend la mémoire du téléchargement avant le suivant


def official_link(kind, url, title, author, want):
    """Conversion impossible : lien que l'appli peut jouer dans le lecteur officiel de la plateforme ("" si aucun)."""
    if kind != "spotify":
        return url
    try:                                      # la recherche YouTube marche même quand YouTube refuse de donner le son
        target = {"title": song_title(title), "author": author, "duration": want}
        hits = recording_matches(target, find_yt(f"{author.split(',')[0]} {song_title(title)}".strip()))
        return next((h["url"] for h in hits if h["status"] != "review"), "")
    except Exception as ex:
        log.warning("Lecteur officiel introuvable pour « %s » : %s", title, str(ex)[:200])
        return ""


def convert_file(url, key, online, forced, uid, *, kind="tiktok", title_in="", author_in="", want=0):
    """TikTok, YouTube, SoundCloud (le lien lui-même) ou Spotify (même titre cherché sur YouTube puis SoundCloud) → MP3."""
    found = kind in ("youtube", "soundcloud")
    opts = {
        # YouTube & co : un fichier audio d'un seul tenant (m4a), pas une vidéo en morceaux qui remplit la mémoire
        # « Go+ » de SoundCloud : sans abonnement, seulement un extrait de 30 s (format « …_preview ») : refusé, on cherche ailleurs
        "format": "bestaudio/best" if kind == "tiktok" else "/".join(f + "[format_id!*=preview]" for f in
                                                                      ("bestaudio[ext=m4a]", "bestaudio[protocol=https]", "bestaudio", "best")),
        "outtmpl": f"audio/{uid}.%(ext)s",
        "quiet": True,
        "noprogress": True,
        "noplaylist": True,
        "socket_timeout": 20 if kind != "tiktok" else 12,
        "retries": 1,
        "extractor_retries": 1,
        "fragment_retries": 1,
        "match_filter": no_long_or_live,
        # TikTok : souvent la vidéo entière ; ailleurs 20 min d'audio tiennent dans 100 Mo
        "max_filesize": 400_000_000 if kind == "tiktok" else 100_000_000,
        # YouTube donne déjà un m4a lisible partout : on le garde tel quel (copie, aucun réencodage, bien plus rapide
        #  sur la petite machine de Render). TikTok et SoundCloud restent en mp3.
        "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "m4a" if kind == "youtube" else "mp3",
                            "preferredquality": "128"}],
    }
    ext = audio_ext(opts)
    info, twin = None, False
    if kind == "spotify":
        opts.update(_net_opts())
        info = audio_from_search(opts, title_in, author_in, want)
        if not info:
            cleanup_conversion(uid)
            return err(T("Aucune version audio trouvée pour « {titre} ».", titre=title_in[:50]), 502, retry=True,
                       official=official_link(kind, url, title_in, author_in, want))
    elif found:
        opts.update(_net_opts())
        yt = kind == "youtube"
        if not (yt and yt_blocked()):
            # 2e essai sans cookies : des cookies périmés font refuser YouTube, alors que les jetons PO (bgutil) peuvent passer
            tries = [opts] + ([{k: v for k, v in opts.items() if k != "cookiefile"}] if yt and opts.get("cookiefile") else [])
            for n, o in enumerate(tries):
                try:
                    with yt_dlp.YoutubeDL(o) as y:
                        pre = y.extract_info(url, download=False)
                        if pre.get("is_live") or (pre.get("duration") or 0) > FIND_MAX_DUR:
                            cleanup_conversion(uid)
                            return err("Ce son est trop long (plus de 20 min) ou en direct.")
                        info = y.process_ie_result(pre, download=True)
                    if n:
                        log.info("YouTube : %s récupéré sans cookies", url)
                    break
                except Exception as ex:
                    log.warning("Téléchargement %s échoué%s : %s", url, " (sans cookies)" if n else "", str(ex)[:300])
                    if yt and n == len(tries) - 1:
                        _note_yt_error(ex)
        fallback = not info
        if not info and yt and not title_in:   # rien d'envoyé par l'appli : le titre public suffit pour chercher ailleurs
            try:
                meta = provider_json(PROVIDER_OEMBED["youtube"], {"url": url, "format": "json"}) or {}
                title_in, author_in = str(meta.get("title") or "")[:120], str(meta.get("author_name") or "")[:60]
            except Exception:
                pass
        if not info and title_in and not yt and not yt_blocked():     # son SoundCloud protégé : la version officielle sur YouTube
            info = audio_from_search(opts, title_in, author_in, want)
        if not info and title_in:
            info = soundcloud_twin(opts, title_in, author_in, want)   # même titre seulement : jamais un autre morceau de l'artiste
        if info and fallback:   # isoler les deux types de copie du cache du fichier original
            key = twin_key(url, title_in, author_in, want)
            twin = True
        if not info:
            cleanup_conversion(uid)
            if yt and yt_blocked():
                return err("YouTube bloque le serveur en ce moment et ce son est introuvable sur SoundCloud. Essaie un résultat SoundCloud.", 502, retry=True, official=url)
            return err("Impossible de récupérer ce son pour le moment. Essaie un autre résultat.", 502, retry=True, official=url)
    else:
        attempts = [url.replace("/photo/", "/video/"), url] if "/photo/" in url else [url]
        for attempt in attempts:
            try:
                with yt_dlp.YoutubeDL(opts) as y:
                    info = y.extract_info(attempt, download=True)
                if info:
                    break
            except Exception as ex:
                log.warning("Extraction TikTok échouée (%s) : %s", attempt, str(ex)[:300])
        if not info:
            cleanup_conversion(uid)
            return err("Impossible de récupérer le son. Vérifie que le lien est public.", 502, retry=True)
    ext = next((e for e in (ext, "mp3", "m4a") if os.path.isfile(f"audio/{uid}.{e}")), ext)   # copie SoundCloud : mp3
    if not os.path.isfile(f"audio/{uid}.{ext}") or os.path.getsize(f"audio/{uid}.{ext}") <= 0:
        cleanup_conversion(uid)
        return err("Ce son est trop long (plus de 20 min) ou en direct.")
    cover = info.get("thumbnail", "") or ""
    try: duration = int(float(info.get("duration") or 0))
    except Exception: duration = 0
    real_title = str(info.get("title") or "")[:120] or titre(info) if found else titre(info)
    real_author = re.sub(r"\s*-\s*Topic$", "", info.get("uploader", "") or "")
    res = dict(id=uid, url=url, title=title_in or real_title if kind != "tiktok" else real_title,
               author=author_in or real_author if kind != "tiktok" else real_author,
               cover=cover, cover_data=fetch_thumb(cover), duration=duration, audio_url=f"/audio/{uid}.{ext}")
    if online:
        try:
            bucket = os.environ["R2_BUCKET"]
            s3().upload_file(f"audio/{uid}.{ext}", bucket, f"audio/{key}.{ext}",
                             ExtraArgs={"ContentType": AUDIO_TYPES[ext], "CacheControl": "public, max-age=31536000"})
            res.update(remote=True, audio_url=os.environ["R2_PUBLIC_URL"].rstrip("/") + f"/audio/{key}.{ext}")
            meta = dict(res, title=real_title, author=real_author) if found and not twin else res   # le cache partagé garde le vrai titre
            s3().put_object(Bucket=bucket, Key=f"meta/{key}.json", Body=json.dumps(meta).encode(),
                            ContentType="application/json")
            _READY.add(key)
            cleanup_conversion(uid)
        except Exception as e:
            if forced:
                log.warning("Envoi R2 échoué (stockage en ligne imposé) : %s", e)
                cleanup_conversion(uid)
                return err("Le stockage en ligne ne répond pas, réessaie dans un instant.", 502, retry=True)
            log.warning("Envoi R2 échoué, repli en local : %s", e)
            res.update(remote=False, audio_url=f"/audio/{uid}.{ext}")
    cleanup_conversion(uid, keep_mp3=not res.get("remote"))
    return jsonify(**res)

@app.get("/ads/<path:f>")
def ads_file(f):
    return send_from_directory(os.path.abspath("ads"), f, max_age=3600, conditional=True)

@app.get("/audio/<path:f>")
def audio(f):
    return send_from_directory(os.path.abspath("audio"), f, max_age=3600, conditional=True)

STATIQUE.update({f: "image/webp" for f in ("turntable.webp", "turntable-arm.webp", "art/crate.webp", "art/cassette.webp", "art/compass.webp", "art/mystery.webp")})
STATIQUE["dj.webp"] = "image/webp"
STATIQUE.update({f"badges/{k}.webp": "image/webp" for k in (
    "beta", "supporter", "ny2027", "fidele", "genereux", "bavard", "populaire", "noel2026")})
STATIQUE.update({f"badges/{k}-t{i}.webp": "image/webp"
                 for k in ("quetes", "createur", "ecoute", "collec") for i in range(1, 4)})
STATIQUE.update({f"badges/wave-t{i}{z}.webp": "image/webp" for i in range(6) for z in ("", "@64")})   # badge Wave 3D (Blender), un par palier d'ancienneté

@app.get("/<path:f>")
def statique(f):
    if f not in STATIQUE: return "", 404
    # sw.js toujours revalidé ; un fichier versionné (?v=N) ne change jamais sous la même adresse ; le reste : 1 jour
    ma = 0 if f == "sw.js" else 31536000 if request.args.get("v") else 86400
    r = send_from_directory(".", f, mimetype=STATIQUE[f], max_age=ma)
    if ma == 31536000:
        r.cache_control.immutable = True
    return r


# Tout à la fin : ce fil part aussitôt et se sert de fonctions définies dans tout le fichier
if R2_OK:
    threading.Thread(target=_night_loop, name="night", daemon=True).start()
