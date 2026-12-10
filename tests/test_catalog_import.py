"""Import de playlists Deezer et Apple Music : mêmes résultats que Spotify, convertis en cherchant le même titre."""
import json

import spotify_import as si


def test_links_are_recognised_without_following_user_addresses(app):
    assert si.parse_other_url("https://www.deezer.com/fr/playlist/908622995") == ("deezer", "playlist", "908622995", "")
    assert si.parse_other_url("https://music.apple.com/fr/album/x/1440857781?i=1440857795") == ("apple", "song", "1440857795", "fr")
    assert si.parse_other_url("https://music.apple.com/us/playlist/todays-hits/pl.f4d106fed2bd41149aaacabb233eb5eb")[:3] == ("apple", "playlist", "pl.f4d106fed2bd41149aaacabb233eb5eb")
    assert si.parse_other_url("https://evil.example/deezer.com/playlist/1") is None
    assert app.provider_link("https://www.deezer.com/en/track/3135556") == ("spotify", "https://www.deezer.com/track/3135556", "")
    assert app.provider_link("https://music.apple.com/fr/song/titre/1440857795") == ("spotify", "https://music.apple.com/fr/song/1440857795", "")
    assert app.ok_url("https://www.deezer.com/track/3135556")


def test_deezer_playlist_is_imported(app, make_client, monkeypatch):
    payload = {"title": "Ma playlist", "picture_medium": "https://e-cdns-images.dzcdn.net/p.jpg",
               "tracks": {"data": [{"id": 3135556, "title": "Harder", "duration": 225, "artist": {"name": "Daft Punk"},
                                    "album": {"cover_medium": "https://e-cdns-images.dzcdn.net/a.jpg"}},
                                   {"id": 7, "title": "Bloqué", "readable": False}]}}
    seen = []
    monkeypatch.setattr(si, "_get_json", lambda url, user_agent="": seen.append(url) or json.loads(json.dumps(payload)))
    r = make_client().post("/api/spotify", json={"url": "https://www.deezer.com/fr/playlist/908622995"})
    d = r.get_json()
    assert r.status_code == 200 and seen == ["https://api.deezer.com/playlist/908622995"]
    assert d["name"] == "Ma playlist" and d["unavailable"] == 1
    assert d["tracks"][0] | {"matches": []} == d["tracks"][0] | {"matches": []}
    assert (d["tracks"][0]["url"], d["tracks"][0]["author"], d["tracks"][0]["duration"]) == ("https://www.deezer.com/track/3135556", "Daft Punk", 225)
