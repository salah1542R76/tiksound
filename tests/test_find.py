"""Recherche de sons (YouTube, SoundCloud, Spotify si configuré) et téléchargement d'un résultat."""
import os

import pytest

YT = [{"id": f"vid{i:08d}", "title": f"Marshmello - Alone {i}", "uploader": "Marshmello", "duration": 200 + i,
       "url": f"https://www.youtube.com/watch?v=vid{i:08d}"} for i in range(8)]
YT[1]["duration"] = None            # direct : écarté
YT[2]["duration"] = 3 * 3600        # mix de 3 h : écarté
SC = [{"title": f"Alone sc {i}", "uploader": "dj", "duration": 180, "webpage_url": f"https://soundcloud.com/dj/alone-{i}",
       "url": f"https://api.soundcloud.com/tracks/{i}", "thumbnails": [{"url": "https://i1.sndcdn.com/a-t50x50.jpg", "width": 50},
                                                                       {"url": f"https://i1.sndcdn.com/a{i}-t300x300.jpg", "width": 300}]}
      for i in range(5)]


class SearchYDL:
    calls = []

    def __init__(self, opts=None):
        self.opts = opts or {}

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def extract_info(self, q, download=False):
        SearchYDL.calls.append(q)
        if q.startswith("ytsearch"):
            return {"entries": [dict(e) for e in YT]}
        if q.startswith("scsearch"):
            return {"entries": [dict(e) for e in SC]}
        raise RuntimeError(q)


@pytest.fixture
def ydl(app, monkeypatch):
    SearchYDL.calls = []
    monkeypatch.setattr(app.yt_dlp, "YoutubeDL", SearchYDL)
    return SearchYDL


def test_search_returns_five_results_per_platform(app, make_client, ydl):
    d = make_client().get("/api/find?q=marshmello alone").get_json()
    assert d["sources"] == ["youtube", "soundcloud"]
    yt, sc = d["results"]["youtube"], d["results"]["soundcloud"]
    assert len(yt) == 5 and len(sc) == 5
    assert yt[0] == {"src": "youtube", "url": "https://www.youtube.com/watch?v=vid00000000", "title": "Marshmello - Alone 0",
                     "author": "Marshmello", "duration": 200, "cover": "https://i.ytimg.com/vi/vid00000000/mqdefault.jpg"}
    assert all(r["duration"] and r["duration"] <= 1200 for r in yt)          # ni direct ni mix de 3 h
    assert sc[0]["url"] == "https://soundcloud.com/dj/alone-0" and sc[0]["cover"] == "https://i1.sndcdn.com/a0-t300x300.jpg"


def test_search_is_cached_and_validated(app, make_client, ydl):
    c = make_client()
    assert c.get("/api/find?q=a").status_code == 400
    c.get("/api/find?q=Marshmello  Alone"); n = len(ydl.calls)
    c.get("/api/find?q=marshmello alone")
    assert len(ydl.calls) == n                                                # même recherche : réponse en cache


def test_one_platform_failing_does_not_break_the_others(app, make_client, monkeypatch):
    class Half(SearchYDL):
        def extract_info(self, q, download=False):
            if q.startswith("ytsearch"):
                raise RuntimeError("Sign in to confirm you're not a bot")
            return super().extract_info(q, download)
    monkeypatch.setattr(app.yt_dlp, "YoutubeDL", Half)
    d = make_client().get("/api/find?q=alone").get_json()
    assert d["results"]["youtube"] == [] and len(d["results"]["soundcloud"]) == 5
    assert d["unavailable"] == ["youtube"]


def test_spotify_results_only_when_keys_are_set(app, make_client, ydl, monkeypatch):
    monkeypatch.setattr(app, "find_spotify", lambda q: [{"src": "spotify", "url": "https://open.spotify.com/track/" + "a" * 22,
                                                          "title": "Alone", "author": "Marshmello", "duration": 200, "cover": ""}])
    assert "spotify" not in make_client().get("/api/find?q=alone").get_json()["sources"]
    app.SPOTIFY_ID, app.SPOTIFY_SECRET = "id", "secret"
    d = make_client().get("/api/find?q=alone spotify").get_json()
    assert d["sources"] == ["youtube", "soundcloud", "spotify"] and d["results"]["spotify"][0]["title"] == "Alone"


def test_found_links_are_accepted_everywhere(app):
    for u in ("https://www.youtube.com/watch?v=dQw4w9WgXcQ", "https://youtu.be/dQw4w9WgXcQ", "https://music.youtube.com/watch?v=dQw4w9WgXcQ",
              "https://soundcloud.com/dj/alone-0"):
        assert app.ok_url(u), u
    for u in ("https://soundcloud.com/dj/sets/album", "https://www.youtube.com/playlist?list=PL1", "https://evil.com/watch?v=dQw4w9WgXcQ",
              "https://www.youtube.com.evil.com/watch?v=dQw4w9WgXcQ"):
        assert not app.ok_url(u), u




@pytest.mark.parametrize("url,source", [
    ("https://www.youtube.com/shorts/dQw4w9WgXcQ", "youtube"),
    ("https://m.soundcloud.com/artist/song?utm_source=copy", "soundcloud"),
])
def test_source_metadata_is_returned_without_converting(app, make_client, monkeypatch, url, source):
    calls = []
    def metadata(endpoint, params):
        calls.append((endpoint, params))
        return {"title": "Track", "author_name": "Artist", "thumbnail_url": "https://example.com/cover.jpg",
                "html": "<script>not needed</script>"}
    monkeypatch.delenv("YOUTUBE_DATA_API_KEY", raising=False)
    monkeypatch.setattr(app, "provider_json", metadata)
    r = make_client().post("/api/stream-source", json={"url": url})
    assert r.status_code == 200 and r.json["source"] == source
    assert r.json["title"] == "Track" and r.json["author"] == "Artist"
    assert r.json["embed"] == (source == "soundcloud")
    assert "html" not in r.json and "utm_source" not in r.json["url"]
    assert calls[0][0] == app.PROVIDER_OEMBED[source]
    assert not os.listdir("audio")


def test_youtube_embedding_requires_video_status(app, make_client, monkeypatch):
    monkeypatch.setenv("YOUTUBE_DATA_API_KEY", "fake")
    monkeypatch.setattr(app, "provider_json", lambda *args: {"items": [
        {"status": {"embeddable": True, "madeForKids": False}, "snippet": {"title": "Song"}}
    ]})
    r = make_client().post("/api/stream-source", json={"url": "https://youtu.be/dQw4w9WgXcQ"})
    assert r.status_code == 200 and r.json["embed"] is True


@pytest.mark.parametrize("url", ["https://localhost/music", "https://youtu.be.evil.test/dQw4w9WgXcQ",
                                     "https://user@soundcloud.com/artist/song",
                                     "https://www.youtube.com:444/watch?v=dQw4w9WgXcQ"])
def test_invalid_stream_url_is_rejected_before_network_access(app, make_client, monkeypatch, url):
    monkeypatch.setattr(app, "provider_json", lambda *args: pytest.fail("Unexpected provider request"))
    assert make_client().post("/api/stream-source", json={"url": url}).status_code == 400


def test_provider_restriction_has_clear_error_and_original_link(app, make_client, monkeypatch):
    url = "https://soundcloud.com/artist/private"
    def unavailable(*args):
        raise app.urllib.error.HTTPError(url, 403, "Forbidden", {}, None)
    monkeypatch.setattr(app, "provider_json", unavailable)
    r = make_client().post("/api/stream-source", json={"url": url})
    assert r.status_code == 404 and r.json["open_url"] == url


def test_youtube_gets_a_javascript_runtime(app, monkeypatch):
    monkeypatch.setattr(app.shutil, "which", lambda n: "/usr/bin/" + n if n in ("deno", "node") else None)
    o = app._net_opts()
    assert o["js_runtimes"] == {"deno": {}, "node": {}}


def test_quick_search_answers_before_the_slow_platform(app, make_client, monkeypatch):
    """YouTube répond en 1 s, SoundCloud parfois en 15 s : la 1re réponse part sans l'attendre, la 2e complète sans relancer la recherche."""
    import threading
    gate, calls = threading.Event(), []
    item = lambda src, url: [{"src": src, "url": url, "title": "Marshmello - Alone", "author": "Marshmello", "duration": 200, "cover": ""}]
    monkeypatch.setattr(app, "find_yt", lambda q: calls.append("yt") or item("youtube", "https://www.youtube.com/watch?v=vid00000000"))
    monkeypatch.setattr(app, "find_sc", lambda q: calls.append("sc") or gate.wait(10) and item("soundcloud", "https://soundcloud.com/dj/alone"))
    c = make_client()
    d = c.get("/api/find?fast=1&q=marshmello alone").get_json()
    assert d["pending"] == ["soundcloud"] and d["sources"] == ["youtube"] and len(d["ordered"]) == 1
    gate.set()
    full = c.get("/api/find?q=marshmello alone").get_json()
    assert not full["pending"] and len(full["ordered"]) == 2 and sorted(calls) == ["sc", "yt"]
    again = c.get("/api/find?fast=1&q=marshmello alone").get_json()              # gardé en mémoire : complet tout de suite
    assert not again["pending"] and len(again["ordered"]) == 2 and len(calls) == 2
