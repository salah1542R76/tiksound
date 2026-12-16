"""Import metadata from Spotify's official Web API using the account's consent."""
import base64
from collections import Counter, defaultdict
import hmac
import json
import os
import re
import secrets
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit, urljoin
from urllib.request import HTTPRedirectHandler, Request, build_opener

from flask import jsonify, redirect, request

from music_match import normalize, recording_matches

ID = r"[A-Za-z0-9]{22}"
PATH = re.compile(rf"/(?:intl-[a-zA-Z-]+/)?(?:embed/)?(playlist|album|track)/({ID})/?")
TRACK_LIMIT = 300
DDL = """CREATE TABLE IF NOT EXISTS spotify_import_tokens (
    user_id TEXT PRIMARY KEY, token TEXT NOT NULL, refresh TEXT NOT NULL, expires BIGINT NOT NULL)"""


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def spotify_request(url, headers, params=None):
    data = urlencode(params).encode() if params is not None else None
    req = Request(url, headers=headers, data=data)
    with build_opener(NoRedirect()).open(req, timeout=5) as response:
        return json.loads(response.read(2_000_000))


def api_request(path, token):
    return spotify_request("https://api.spotify.com/v1/" + path, {"Authorization": "Bearer " + token})


SHORT = ("spotify.link", "spotify.app.link")


def resolve_short(raw):
    """Lien court de partage (spotify.link/…) : on lit seulement où il mène, sans suivre la redirection."""
    current = raw.strip()
    for _ in range(3):
        try:
            url = urlsplit(current)
            if url.scheme != "https" or url.netloc not in SHORT:
                break
            with build_opener(NoRedirect()).open(Request(current, headers={"User-Agent": "Mozilla/5.0"}), timeout=4):
                break
        except HTTPError as error:
            location = error.headers.get("Location")
            if error.code not in (301,302,303,307,308) or not location:
                break
            try:
                current = urljoin(current, location)
            except ValueError:
                break
            if parse_spotify_url(current):
                return current
        except (URLError, OSError, ValueError):
            break
    return raw


def parse_spotify_url(raw):
    if not isinstance(raw, str) or len(raw) > 600:
        return None
    uri = re.fullmatch(rf"spotify:(playlist|album|track):({ID})", raw.strip())
    if uri:
        return uri.groups()
    try:
        url = urlsplit(raw.strip())
        if url.scheme == "https" and url.netloc == "open.spotify.com":
            match = PATH.fullmatch(url.path)
            return match.groups() if match else None
    except ValueError:
        pass
    return None


def image_url(images):
    for image in images or []:
        url = image.get("url") if isinstance(image, dict) else None
        if isinstance(url, str) and url.startswith("https://"):
            return url[:500]
    return ""


def track_metadata(item):
    if not isinstance(item, dict):
        return None
    # Development Mode uses item; the older public Web API returns track.
    track = item.get("item", item.get("track", item))
    if not isinstance(track, dict) or track.get("type") not in (None, "track") or track.get("is_local"):
        return None
    ident = track.get("id")
    title = track.get("name")
    if not isinstance(ident, str) or not re.fullmatch(ID, ident) or not isinstance(title, str) or not title:
        return None
    author = ", ".join(a.get("name", "") for a in track.get("artists", []) if isinstance(a, dict))[:60]
    album = track.get("album") or {}
    isrc = (track.get("external_ids") or {}).get("isrc", "")
    return {"url": "https://open.spotify.com/track/" + ident, "title": title[:120], "author": author,
            "cover": image_url(album.get("images")), "duration": max(0, min(36000, int(track.get("duration_ms") or 0) // 1000)),
            "isrc": isrc if isinstance(isrc, str) and re.fullmatch(r"[A-Z]{2}[A-Z0-9]{3}[0-9]{7}", isrc) else ""}


def read_import(kind, ident, token):
    base = f"{kind}s/{ident}"
    details = api_request(base, token)
    if kind == "track":
        items, truncated = [details], False
    else:
        resource = "items" if kind == "playlist" else "tracks"
        items, offset, truncated = [], 0, False
        while offset < TRACK_LIMIT:
            page = api_request(f"{base}/{resource}?limit=50&offset={offset}", token)
            batch = page.get("items") or []
            items.extend(batch[:TRACK_LIMIT - offset])
            offset += len(batch)
            if not batch or not page.get("next"):
                break
            truncated = offset >= TRACK_LIMIT
    tracks = [track_metadata(item) for item in items]
    return {
        "name": str(details.get("name") or "Spotify")[:40],
        "sid": f"{kind}:{ident}",
        "source_url": f"https://open.spotify.com/{kind}/{ident}",
        "cover": image_url(details.get("images")),
        "tracks": [track for track in tracks if track],
        "unavailable": sum(track is None for track in tracks),
        "truncated": truncated,
    }


def _entity(node):
    if isinstance(node, dict):
        if isinstance(node.get("entity"), dict):
            return node["entity"]
        node = list(node.values())
    if isinstance(node, list):
        for value in node:
            found = _entity(value)
            if found:
                return found
    return None


# ── Deezer et Apple Music : mêmes résultats que Spotify (titres à vérifier, convertis en cherchant le même titre) ──
DZ_PATH = re.compile(r"/(?:[a-z]{2}(?:-[a-z]{2})?/)?(playlist|album|track)/(\d{1,15})/?")
AM_PATH = re.compile(r"/([a-z]{2})/(playlist|album|song)/(?:[^/]+/)?((?:pl\.)?[A-Za-z0-9.\-]{1,64})/?")


def parse_other_url(raw):
    """Lien Deezer ou Apple Music → (service, type, identifiant, pays) ; jamais d'adresse choisie par l'utilisateur."""
    if not isinstance(raw, str) or len(raw) > 600:
        return None
    try:
        url = urlsplit(raw.strip())
    except ValueError:
        return None
    if url.scheme != "https":
        return None
    if url.netloc in ("www.deezer.com", "deezer.com"):
        m = DZ_PATH.fullmatch(url.path)
        return ("deezer", m.group(1), m.group(2), "") if m else None
    if url.netloc == "music.apple.com":
        m = AM_PATH.fullmatch(url.path)
        if not m:
            return None
        cc, kind, ident = m.groups()
        track = re.search(r"(?:^|&)i=(\d{1,15})(?:&|$)", url.query or "")
        if kind == "album" and track:
            return "apple", "song", track.group(1), cc
        if kind in ("album", "song") and not ident.isdigit():
            return None
        return "apple", kind, ident, cc
    return None


def _get_json(url, user_agent="Mozilla/5.0"):
    req = Request(url, headers={"User-Agent": user_agent, "Accept": "application/json"})
    with build_opener(NoRedirect()).open(req, timeout=12) as response:
        return json.loads(response.read(4_000_000).decode("utf8", "ignore"))


def _dz_track(t, cover=""):
    if not isinstance(t, dict) or not t.get("id") or not t.get("title") or t.get("readable") is False:
        return None
    album = t.get("album") or {}
    return {"url": f"https://www.deezer.com/track/{int(t['id'])}", "title": str(t.get("title") or "")[:120],
            "author": str((t.get("artist") or {}).get("name") or "")[:60], "cover": str(album.get("cover_medium") or cover or "")[:500],
            "duration": max(0, min(36000, int(t.get("duration") or 0))), "isrc": str(t.get("isrc") or "")[:12]}


def read_deezer(kind, ident):
    d = _get_json(f"https://api.deezer.com/{kind}/{ident}")
    if not isinstance(d, dict) or d.get("error"):
        raise ValueError("Deezer : contenu introuvable")
    if kind == "track":
        items, name, cover = [d], d.get("title"), (d.get("album") or {}).get("cover_medium")
    else:
        items = ((d.get("tracks") or {}).get("data") or [])
        name, cover = d.get("title"), d.get("picture_medium") or d.get("cover_medium")
    tracks = [x for x in (_dz_track(t, cover if kind == "album" else "") for t in items[:TRACK_LIMIT]) if x]
    if not tracks:
        raise ValueError("Deezer : aucun titre lisible")
    return {"name": str(name or "Deezer")[:40], "sid": f"deezer:{kind}:{ident}", "source_url": f"https://www.deezer.com/{kind}/{ident}",
            "cover": str(cover or "")[:500], "tracks": tracks, "unavailable": len(items) - len(tracks), "truncated": len(items) > TRACK_LIMIT or bool((d.get("tracks") or {}).get("next"))}


def _iso_seconds(v):
    m = re.fullmatch(r"P(?:T)?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", str(v or ""))
    return sum(int(x or 0) * k for x, k in zip(m.groups(), (3600, 60, 1))) if m else 0


def read_apple(kind, ident, cc):
    cc = cc if re.fullmatch(r"[a-z]{2}", cc or "") else "us"
    if kind in ("album", "song"):
        d = _get_json(f"https://itunes.apple.com/lookup?id={ident}&entity=song&country={cc}&limit=300")
        rows = [r for r in d.get("results") or [] if isinstance(r, dict)]
        head = next((r for r in rows if r.get("wrapperType") == "collection"), rows[0] if rows else {})
        songs = [r for r in rows if r.get("wrapperType") == "track" and r.get("kind") == "song"]
        tracks = [{"url": f"https://music.apple.com/{cc}/song/{int(r['trackId'])}", "title": str(r.get("trackName") or "")[:120],
                   "author": str(r.get("artistName") or "")[:60], "cover": str(r.get("artworkUrl100") or "").replace("100x100", "300x300")[:500],
                   "duration": max(0, min(36000, int(r.get("trackTimeMillis") or 0) // 1000)), "isrc": ""}
                  for r in songs[:TRACK_LIMIT] if r.get("trackId") and r.get("trackName")]
        name = head.get("collectionName") or head.get("trackName") or "Apple Music"
        cover = str(head.get("artworkUrl100") or "").replace("100x100", "300x300")
    else:                                             # playlist : les titres sont dans les données structurées de la page publique
        req = Request(f"https://music.apple.com/{cc}/playlist/{ident}", headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "fr,en;q=0.8"})
        with build_opener(NoRedirect()).open(req, timeout=12) as response:
            html = response.read(4_000_000).decode("utf8", "ignore")
        data = None
        for block in re.findall(r'<script[^>]+type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S):
            try:
                j = json.loads(block)
            except ValueError:
                continue
            if isinstance(j, dict) and j.get("@type") == "MusicPlaylist":
                data = j
                break
        if not data:
            raise ValueError("Apple Music : playlist illisible")
        items = data.get("track") or []
        tracks = []
        for t in items[:TRACK_LIMIT]:
            m = re.search(r"/song/(?:[^/]+/)?(\d{1,15})", str(t.get("url") or ""))
            if not m or not t.get("name"):
                continue
            by = t.get("byArtist") or {}
            author = by.get("name") if isinstance(by, dict) else ", ".join(a.get("name", "") for a in by if isinstance(a, dict)) if isinstance(by, list) else ""
            tracks.append({"url": f"https://music.apple.com/{cc}/song/{m.group(1)}", "title": str(t["name"])[:120], "author": str(author or "")[:60],
                           "cover": "", "duration": _iso_seconds(t.get("duration")), "isrc": ""})
        name, cover = data.get("name") or "Apple Music", (data.get("image") if isinstance(data.get("image"), str) else "")
    if not tracks:
        raise ValueError("Apple Music : aucun titre")
    return {"name": str(name)[:40], "sid": f"apple:{kind}:{ident}", "source_url": f"https://music.apple.com/{cc}/{kind}/{ident}",
            "cover": cover[:500] if str(cover).startswith("https://") else "", "tracks": tracks, "unavailable": 0, "truncated": False}


def read_embed(kind, ident, user_agent="Mozilla/5.0"):
    """Titres d'un contenu public lus sur la page d'intégration Spotify, sans clé développeur.
    shortcut: la page ne liste qu'une partie des grandes playlists (~100 titres), les clés officielles lèvent cette limite."""
    req = Request(f"https://open.spotify.com/embed/{kind}/{ident}", headers={"User-Agent": user_agent, "Accept-Language": "fr,en;q=0.8"})
    with build_opener(NoRedirect()).open(req, timeout=10) as response:
        html = response.read(3_000_000).decode("utf8", "ignore")
    raw = re.search(r'''<script\b[^>]*\bid=["']__NEXT_DATA__["'][^>]*>(.*?)</script>''', html, re.S)
    entity = _entity(json.loads(raw.group(1))) if raw else None
    if not entity:
        raise ValueError("page Spotify sans titres")
    items = entity.get("trackList") or ([entity] if kind == "track" else [])
    tracks = []
    for item in items[:TRACK_LIMIT]:
        if not isinstance(item, dict):
            continue
        tid = str(item.get("uri") or "").split(":")[-1]
        title = str(item.get("title") or item.get("name") or "")
        if not title or not str(item.get("uri")).startswith("spotify:track:") or not re.fullmatch(ID, tid):
            continue
        author = item.get("subtitle") or ", ".join(a.get("name", "") for a in item.get("artists") or [] if isinstance(a, dict))
        try:
            duration = max(0, min(36000, int(float(item.get("duration") or 0)) // 1000))
        except (TypeError, ValueError):
            duration = 0
        tracks.append({"url": "https://open.spotify.com/track/" + tid, "title": title[:120],
                       "author": str(author or "").replace("\xa0", " ")[:60], "cover": "", "duration": duration, "isrc": ""})
    if not tracks:
        raise ValueError("page Spotify sans titres")
    sources = (entity.get("coverArt") or {}).get("sources") or sorted(          # titres et albums : pochette rangée ailleurs, 300 px d'abord
        (i for i in (entity.get("visualIdentity") or {}).get("image") or [] if isinstance(i, dict)),
        key=lambda i: abs((i.get("maxWidth") or 0) - 300))
    if kind in ("track", "album"):
        for track in tracks:
            track["cover"] = image_url(sources)
    return {"name": str(entity.get("name") or entity.get("title") or "Spotify")[:40], "sid": f"{kind}:{ident}",
            "source_url": f"https://open.spotify.com/{kind}/{ident}", "cover": image_url(sources),
            "tracks": tracks, "unavailable": len(items) - len(tracks), "truncated": len(items) > TRACK_LIMIT or (kind == "playlist" and len(items) >= 50)}


def match_input(value, allowed):
    if not isinstance(value, dict):
        return None
    url = value.get("url", "")
    if not isinstance(url, str) or len(url) > 500 or not allowed(url):
        return None
    try:
        duration = max(0, min(36000, int(value.get("duration") or 0)))
    except (TypeError, ValueError, OverflowError):
        duration = 0
    return {"url": url, "title": str(value.get("title") or "")[:120], "author": str(value.get("author") or "")[:60],
            "duration": duration, "cover": image_url([{"url": value.get("cover")}]),
            "isrc": str(value.get("isrc") or "")[:12]}


def candidate_list(values, allowed, limit):
    if not isinstance(values, list):
        return []
    return [item for value in values[:limit] if (item := match_input(value, allowed))]


def offered_matches(track, candidates):
    return recording_matches(track, [item for item in candidates if item["url"] != track["url"]])


def library_matches(tracks, candidates):
    index = defaultdict(list)
    stop = {"les", "the", "with", "and", "feat", "official", "audio", "video"}

    def terms(track):
        words = {word for word in normalize(track["title"]).split() if len(word) >= 2 and word not in stop}
        if track.get("isrc"):
            words.add("isrc:" + track["isrc"].upper())
        return words

    for position, item in enumerate(candidates):
        for word in terms(item):
            index[word].append(position)
    known = {}
    for track in tracks:
        if track["url"] not in known:
            overlap = Counter(position for word in sorted(terms(track)) for position in index[word])
            positions = [position for position, _ in sorted(overlap.items(), key=lambda entry: (-entry[1], entry[0]))[:48]]
            known[track["url"]] = offered_matches(track, [candidates[position] for position in positions])
        track["matches"] = known[track["url"]]


def register_spotify_import(app, *, x, q1, auth, user, body, err, limited, ip, log, allowed):
    def config():
        return (os.environ.get("SPOTIFY_CLIENT_ID", "").strip(),
                os.environ.get("SPOTIFY_CLIENT_SECRET", "").strip(),
                os.environ.get("PUBLIC_URL", "").strip().rstrip("/"))

    def exchange(params):
        ident, secret, _ = config()
        basic = base64.b64encode(f"{ident}:{secret}".encode()).decode()
        return spotify_request("https://accounts.spotify.com/api/token",
                               {"Authorization": "Basic " + basic, "Content-Type": "application/x-www-form-urlencoded"}, params)

    def save_token(uid, data, old_refresh=""):
        token = data["access_token"]
        expires = int(time.time()) + max(60, int(data.get("expires_in", 3600)))
        x("""INSERT INTO spotify_import_tokens (user_id,token,refresh,expires) VALUES (:u,:t,:r,:e)
             ON CONFLICT (user_id) DO UPDATE SET token=:t,refresh=:r,expires=:e""",
          u=uid, t=token, r=data.get("refresh_token") or old_refresh, e=expires)
        return token

    def account_token(uid):
        row = q1("SELECT token,refresh,expires FROM spotify_import_tokens WHERE user_id=:u", u=uid)
        if row and row.expires > time.time() + 30:
            return row.token
        if row and row.refresh:
            try:
                data = exchange({"grant_type": "refresh_token", "refresh_token": row.refresh})
                return save_token(uid, data, row.refresh)
            except HTTPError as error:
                if error.code not in (400, 401):
                    raise
        return None

    @app.get("/api/spotify/connect")
    def spotify_connect():
        account, failure = auth()
        if failure:
            return failure
        ident, secret, base = config()
        if not ident or not secret or not base.startswith("https://"):
            return err("L’import Spotify doit être configuré sur le serveur", 503)
        state = secrets.token_urlsafe(32)
        params = {"client_id": ident, "redirect_uri": base + "/api/spotify/callback",
                  "response_type": "code", "scope": "playlist-read-private playlist-read-collaborative", "state": state}
        response = redirect("https://accounts.spotify.com/authorize?" + urlencode(params))
        response.set_cookie("tk_spotify_state", account["sub"] + ":" + state, max_age=600,
                            secure=True, httponly=True, samesite="Lax", path="/api/spotify/callback")
        return response

    @app.get("/api/spotify/callback")
    def spotify_callback():
        account, failure = auth()
        state = request.args.get("state", "")
        expected = request.cookies.get("tk_spotify_state", "")
        valid = (not failure and bool(state) and bool(re.fullmatch(r"[A-Za-z0-9_-]{43}", state))
                 and hmac.compare_digest(expected.encode(), (account["sub"] + ":" + state).encode()))
        result = "denied"
        if valid and request.args.get("code"):
            try:
                data = exchange({"grant_type": "authorization_code", "code": request.args["code"],
                                 "redirect_uri": config()[2] + "/api/spotify/callback"})
                save_token(account["sub"], data)
                result = "connected"
            except (OSError, ValueError, KeyError, TypeError):
                log.warning("Spotify n’a pas confirmé la connexion")
        response = redirect(f"/?spotify={result}#ajouter", code=303)
        response.delete_cookie("tk_spotify_state", path="/api/spotify/callback", secure=True, httponly=True, samesite="Lax")
        return response

    @app.post("/api/spotify")
    def spotify_import():
        if limited("spotify:" + ip(), 15, 600):
            return err("Trop d'imports d'un coup, patiente un peu", 429)
        data = body()
        raw = data.get("url")
        other = parse_other_url(raw)
        if other:
            service, okind, oid, cc = other
            try:
                result = read_deezer(okind, oid) if service == "deezer" else read_apple(okind, oid, cc)
            except HTTPError as error:
                return err("Trop d'imports d'un coup, patiente un peu", 429) if error.code == 429 else err("Impossible de lire ce lien. Vérifie qu'il est public.", 502)
            except (URLError, OSError, ValueError, KeyError, TypeError, AttributeError):
                return err("Impossible de lire ce lien. Vérifie qu'il est public.", 502)
            library_matches(result["tracks"], candidate_list(data.get("library"), allowed, 500))
            return jsonify(result)
        target = parse_spotify_url(resolve_short(raw) if isinstance(raw, str) and len(raw) <= 600 else raw)
        if not target:
            return err("Lien Spotify invalide (playlist, album ou titre)")
        kind, ident = target
        client, secret, base = config()
        keys = bool(client and secret and (kind != "playlist" or base.startswith("https://")))
        account = user()
        try:
            token = account_token(account["sub"]) if account and keys else None
            if token:
                result = read_import(kind, ident, token)
            else:
                try:
                    result = read_embed(kind, ident)      # contenu public : marche sans clé ni connexion
                except (URLError, OSError, ValueError, KeyError, TypeError, AttributeError):
                    if keys and kind == "playlist":
                        return err("Connecte ton compte Spotify pour importer cette playlist", 401, spotify_connect=True)
                    if not keys:
                        return err("Impossible de lire ce lien Spotify. Vérifie que la playlist est publique.", 502)
                    result = read_import(kind, ident, exchange({"grant_type": "client_credentials"})["access_token"])
            candidates = candidate_list(data.get("library"), allowed, 500)
            library_matches(result["tracks"], candidates)
            return jsonify(result)
        except HTTPError as error:
            if error.code == 401 and account and kind == "playlist":
                return err("Connecte ton compte Spotify pour importer cette playlist", 401, spotify_connect=True)
            if error.code in (403, 404):
                return err("Spotify ne donne pas accès à ce contenu avec ce compte", 403)
            if error.code == 429:
                return err("Trop d'imports d'un coup, patiente un peu", 429)
            log.warning("Métadonnées Spotify indisponibles : HTTP %s", error.code)
            return err("La source ne répond pas pour le moment", 502)
        except (URLError, OSError, ValueError, KeyError, TypeError):
            log.warning("Métadonnées Spotify indisponibles")
            return err("La source ne répond pas pour le moment", 502)


    @app.post("/api/spotify/match")
    def spotify_match():
        if limited("spotify-match:" + ip(), 60, 600):
            return err("Trop de recherches d'un coup, patiente un peu", 429)
        data = body()
        target = match_input(data.get("track"), allowed)
        if not target or not parse_spotify_url(target["url"]):
            return err("Lien Spotify invalide (playlist, album ou titre)")
        candidates = candidate_list(data.get("candidates"), allowed, 40)
        return jsonify(matches=offered_matches(target, candidates))
