import io
import json
from urllib.parse import parse_qs, urlsplit

import pytest

import spotify_import as spotify

PLAYLIST = "a" * 22
ORIGINAL = "b" * 22
SECOND = "c" * 22
HIGH = "https://soundcloud.com/artist/song"
REMIX = "https://soundcloud.com/artist/song-remix"


@pytest.fixture
def configured(monkeypatch):
    monkeypatch.setenv("SPOTIFY_CLIENT_ID", "test-client")
    monkeypatch.setenv("SPOTIFY_CLIENT_SECRET", "test-secret")
    monkeypatch.setenv("PUBLIC_URL", "https://tikwave.example")


def item(track_id, name, isrc=""):
    return {"id": track_id, "type": "track", "name": name, "artists": [{"name": "Beyoncé"}],
            "duration_ms": 200000, "external_ids": {"isrc": isrc}}


def test_spotify_oauth_playlist_order_match_and_account_scope(app, configured, make_client, signup, monkeypatch):
    client, other = make_client(), make_client()
    signup(client,"spotify@example.com","spot_owner")
    signup(other,"other@example.com","spot_other")
    url = f"https://open.spotify.com/playlist/{PLAYLIST}"
    monkeypatch.setattr(spotify,"read_embed",lambda *a: (_ for _ in ()).throw(ValueError("privée")))
    assert client.post("/api/spotify",json={"url":url}).json["spotify_connect"]
    requested = []
    monkeypatch.setattr(spotify,"spotify_request",lambda *args: {"access_token":"fixture-access","refresh_token":"fixture-refresh"})
    started = client.get("/api/spotify/connect")
    params = parse_qs(urlsplit(started.location).query)
    assert "playlist-read-collaborative" in params["scope"][0]
    assert params["redirect_uri"] == ["https://tikwave.example/api/spotify/callback"]
    bad = other.get("/api/spotify/callback",query_string={"state":params["state"][0],"code":"test"})
    assert "spotify=denied" in bad.location
    result = client.get("/api/spotify/callback", query_string={"state":params["state"][0],"code":"test"})
    assert "spotify=connected" in result.location
    assert other.post("/api/spotify",json={"url":url}).status_code == 401
    def music(path, token):
        assert token == "fixture-access"
        requested.append(path)
        if "offset=0" in path:
            return {"items":[{"item":item(ORIGINAL,"Déjà Vu","USAAA0100001")},{"item":None}],"next":"page2"}
        if "offset=2" in path:
            return {"items":[{"track":item(SECOND,"Halo")}]}
        return {"name":"Original name","images":[{"url":"https://i.scdn.co/image/a"}]}
    monkeypatch.setattr(spotify,"api_request",music)
    input_data = {"url":url,"library":[{"url":HIGH,"title":"Deja Vu","author":"Beyonce","duration":200},
                                       {"url":REMIX,"title":"Déjà Vu (Remix)","author":"Beyoncé","duration":200}]}
    imported = client.post("/api/spotify",json=input_data)
    assert imported.status_code == 200, imported.json
    data = imported.json
    assert data["source_url"] == url and data["name"] == "Original name"
    assert data["cover"] == "https://i.scdn.co/image/a" and data["unavailable"] == 1
    assert [t["title"] for t in data["tracks"]] == ["Déjà Vu","Halo"]
    first = data["tracks"][0]
    assert first["isrc"] == "USAAA0100001"
    assert [t["url"] for t in first["matches"] if t["status"] == "high"] == [HIGH]
    assert requested[-1].endswith("items?limit=50&offset=2")


def test_public_playlist_link_imports_without_keys(make_client, monkeypatch):
    for name in ("SPOTIFY_CLIENT_ID", "SPOTIFY_CLIENT_SECRET"):
        monkeypatch.delenv(name, raising=False)
    entity = {"name": "Ma playlist", "coverArt": {"sources": [{"url": "https://i.scdn.co/image/c"}]}, "trackList": [
        {"uri": f"spotify:track:{ORIGINAL}", "title": "Déjà Vu", "subtitle": "Beyoncé", "duration": 200500},
        {"uri": "spotify:local:x", "title": "Fichier local"}]}
    page = '<script id="__NEXT_DATA__" type="application/json">' + json.dumps({"props": {"state": {"data": {"entity": entity}}}}) + "</script>"
    asked = []

    class Opener:
        def open(self, req, timeout):
            asked.append(req.full_url)
            return io.BytesIO(page.encode())
    monkeypatch.setattr(spotify, "build_opener", lambda *a: Opener())
    data = make_client().post("/api/spotify", json={"url": f"https://open.spotify.com/playlist/{PLAYLIST}"}).json
    assert asked == [f"https://open.spotify.com/embed/playlist/{PLAYLIST}"]
    assert data["name"] == "Ma playlist" and data["unavailable"] == 1 and data["cover"] == "https://i.scdn.co/image/c"
    assert data["tracks"][0]["url"] == f"https://open.spotify.com/track/{ORIGINAL}"
    assert (data["tracks"][0]["author"], data["tracks"][0]["duration"]) == ("Beyoncé", 200)


@pytest.mark.parametrize("url",["https://open.spotify.com.evil.example/playlist/" + PLAYLIST,
                                "https://open.spotify.com@evil.example/playlist/" + PLAYLIST,
                                "http://open.spotify.com/playlist/" + PLAYLIST])
def test_import_rejects_untrusted_urls(make_client, configured, url):
    assert make_client().post("/api/spotify",json={"url":url}).status_code == 400


def test_share_links_and_uris_are_understood(monkeypatch):
    assert spotify.parse_spotify_url("spotify:playlist:" + PLAYLIST) == ("playlist", PLAYLIST)
    assert spotify.parse_spotify_url("https://open.spotify.com/intl-fr/album/" + PLAYLIST + "?si=x") == ("album", PLAYLIST)
    assert spotify.parse_spotify_url("spotify:user:" + PLAYLIST) is None

    class Opener:
        def open(self, req, timeout):
            assert req.full_url == "https://spotify.link/abc"
            raise spotify.HTTPError(req.full_url, 307, "", {"Location": "https://open.spotify.com/playlist/" + PLAYLIST}, None)
    monkeypatch.setattr(spotify, "build_opener", lambda *a: Opener())
    assert spotify.resolve_short("https://spotify.link/abc") == "https://open.spotify.com/playlist/" + PLAYLIST
    assert spotify.resolve_short("https://evil.example/abc") == "https://evil.example/abc"
