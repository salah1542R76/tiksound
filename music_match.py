"""Classement de résultats et comparaison prudente des versions."""
import re
import unicodedata
from functools import lru_cache


_VERSIONS = {
    "remix": r"remix(?:ed)?|mashup",
    "cover": r"cover|reprise|karaoke",
    "live": r"live|en concert|unplugged",
    "slowed": r"slowed(?: down)?",
    "sped up": r"sped up|speed up|nightcore",
    "reverb": r"reverb",
    "bass boosted": r"bass boost(?:ed)?",
    "instrumental": r"instrumental",
    "acoustic": r"acoustic|acoustique",
    "edit": r"radio edit|extended mix",
    "remaster": r"remaster(?:ed)?",
}
_VERSION_RE = {key: re.compile(r"\b(?:" + pattern + r")\b") for key, pattern in _VERSIONS.items()}
_STOP = {"feat", "ft", "featuring", "official", "officiel", "video", "audio", "lyrics", "lyric", "visualizer", "visualiser", "topic"}


@lru_cache(maxsize=2048)
def normalize(value):
    folded = unicodedata.normalize("NFKD", str(value or "").casefold())
    plain = "".join(char for char in folded if not unicodedata.combining(char))
    return " ".join(re.findall(r"[^\W_]+", plain))


def versions(title):
    normalized = normalize(title)
    return frozenset(key for key, pattern in _VERSION_RE.items() if pattern.search(normalized))


@lru_cache(maxsize=4096)
def _similar(left, right):
    if left == right:
        return 1.0
    if len(left) >= 2 and right.startswith(left):
        return 0.91
    width = max(len(left), len(right))
    if width < 4 or abs(len(left) - len(right)) > 2:
        return 0.0
    previous = list(range(len(right) + 1))
    older = None
    for row, a in enumerate(left, start=1):
        current = [row]
        for column, b in enumerate(right, start=1):
            current.append(min(current[-1] + 1, previous[column] + 1, previous[column - 1] + (a != b)))
            if older is not None and column > 1 and a == right[column - 2] and left[row - 2] == b:
                current[-1] = min(current[-1], older[column - 2] + 1)
        older, previous = previous, current
    distance = previous[-1]
    return 1 - distance / width if distance <= (1 if width < 7 else 2) else 0.0


def _words(value):
    return [part for part in normalize(value).split() if part not in _STOP][:24]


def _coverage(query, candidate):
    if not query or not candidate:
        return 0.0
    return sum(max(_similar(word, other) for other in candidate) for word in query) / len(query)


def _near(wanted, words):
    return len(wanted) == len(words) and all(_similar(a, b) >= 0.8 for a, b in zip(wanted, words))


def rank_search(query, items, *, minimum=0):
    wanted, desired = _words(query), versions(query)
    requested_lyrics = bool({"lyrics", "paroles"} & set(normalize(query).split()))
    ranked = []
    for item in {(item["url"], item.get("id") if item.get("publishedFx") else None): item for item in items}.values():
        name, artist = item.get("title") or "", item.get("author") or ""
        title, artist_words = _words(name), _words(artist)
        relevance = _coverage(wanted, title + artist_words)
        if relevance < minimum:
            continue
        actual = versions(name)
        main_title = _title(name, artist)
        score = (relevance * 4 + _coverage(wanted, title) * 1.2 + (wanted == title)
                 + len(actual & desired) * 0.8 - len(actual - desired) * 1.1 - len(desired - actual) * 1.6)
        bare = _title(re.sub(r"\s*[\(\[][^)\]]*[\)\]]", "", name), artist)      # sans « (Official Music Video) »
        if wanted and any(_near(wanted, words) for words in (main_title, artist_words + main_title, main_title + artist_words,
                                                             bare, artist_words + bare)):
            score += 1.3
        if artist_words and title[:len(artist_words)] == artist_words:
            score += 1.6                                 # « Artiste - Titre » publié par l'artiste : la vraie version, pas une copie
        words = set(normalize(name).split())
        if words & {"lyrics", "paroles"}:
            score += 0.5 if requested_lyrics else -0.75
        elif {"official", "audio"} <= words:
            score += 0.28
        if item.get("remote") or item.get("src") == "tikwave":
            score += 0.25
        ranked.append((score, item))
    ranked.sort(key=lambda pair: pair[0], reverse=True)
    return [item for _, item in ranked]


def distinct_catalog_tracks(items):
    seen = {}
    for item in items:
        title = item.get("title") or ""
        artist = "" if re.search(r"\s[-–—]\s", title) else normalize(item.get("author"))
        key = (tuple(_words(title)), artist)
        durations = seen.setdefault(key, [])
        duration = item.get("duration") or 0
        if duration and any(abs(duration - other) <= 3 for other in durations):
            continue
        if duration:
            durations.append(duration)
        yield item


def _title(title, artist):
    primary = re.split(r"\s+(?:feat\.?|ft\.?|featuring)\s+", title, maxsplit=1, flags=re.I)[0]
    words, artist = _words(primary), _words(artist)
    if artist and len(words) > len(artist) and words[:len(artist)] == artist:
        return words[len(artist):]
    return words


def recording_matches(target, candidates):
    title = str(target.get("title") or "")
    artist = str(target.get("author") or "").split(",")[0]
    duration = target.get("duration") or 0
    wanted, source_title = versions(title), _title(title, artist)
    out = []
    for item in {item["url"]: item for item in candidates}.values():
        other_title, other_artist = str(item.get("title") or ""), str(item.get("author") or "")
        offered = versions(other_title)
        candidate_title = min(_title(other_title, other_artist), _title(other_title, artist), key=len)   # « Artiste - Titre » publié par une autre chaîne
        same_version = wanted == offered
        match_title = min(_coverage(source_title, candidate_title), _coverage(candidate_title, source_title))
        match_artist = max(_coverage(_words(artist), _words(other_artist)), _coverage(_words(artist), _words(other_title)))
        candidate_duration = item.get("duration") or 0
        gap = abs(candidate_duration - duration) if duration and candidate_duration else None
        match_duration = max(0, 1 - gap / max(15, duration * 0.12)) if gap is not None else 0
        ids = bool(target.get("isrc") and item.get("isrc"))
        same_id = ids and str(target["isrc"]).upper() == str(item["isrc"]).upper()
        score = 0.56 * match_title + 0.28 * match_artist + 0.16 * match_duration
        if not same_version:
            score *= 0.66
        elif same_id:
            score = 1.0
        elif ids:
            score *= 0.75
        high = same_version and (same_id or not ids and source_title and source_title == candidate_title
                                 and match_artist == 1 and gap is not None and gap <= max(5, duration * 0.035))
        if score >= 0.38:
            status = "high" if high else "similar" if score >= 0.75 else "review"
            out.append(dict(item, confidence=round(score, 3), status=status))
    return sorted(out, key=lambda item: (item["status"] == "high", item["confidence"]), reverse=True)[:4]
