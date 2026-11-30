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
_STOP = {"feat", "ft", "featuring", "official", "officiel", "video", "audio", "lyrics", "topic"}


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
    for row, a in enumerate(left, start=1):
        current = [row]
        for column, b in enumerate(right, start=1):
            current.append(min(current[-1] + 1, previous[column] + 1, previous[column - 1] + (a != b)))
        previous = current
    distance = previous[-1]
    return 1 - distance / width if distance <= (1 if width < 7 else 2) else 0.0


def _words(value):
    return [part for part in normalize(value).split() if part not in _STOP][:24]


def _coverage(query, candidate):
    if not query or not candidate:
        return 0.0
    return sum(max(_similar(word, other) for other in candidate) for word in query) / len(query)


def rank_search(query, items, *, minimum=0):
    wanted, desired = _words(query), versions(query)
    ranked = []
    for item in {item["url"]: item for item in items}.values():
        title = _words(item.get("title"))
        relevance = _coverage(wanted, title + _words(item.get("author")))
        if relevance < minimum:
            continue
        actual = versions(item.get("title"))
        score = (relevance * 4 + _coverage(wanted, title) * 1.2 + (wanted == title)
                 + len(actual & desired) * 0.8 - len(actual - desired) * 1.1 - len(desired - actual) * 1.6)
        ranked.append((score, item))
    ranked.sort(key=lambda pair: pair[0], reverse=True)
    return [item for _, item in ranked]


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
        offered, candidate_title = versions(other_title), _title(other_title, other_artist)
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
