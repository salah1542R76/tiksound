import hashlib
from types import SimpleNamespace


URL = "https://www.tiktok.com/@creator/video/123456789"


def test_audio_preferences_and_stream_library_sync_across_sessions(app, make_client, signup):
    device1, device2 = make_client(), make_client()
    signup(device1, "sync@example.com", "synctest")
    login = device2.post("/api/auth/login", json={"email": "sync@example.com", "password": "motdepasse1"})
    assert login.status_code == 200, login.json
    track = {"url": "https://soundcloud.com/artist/song", "cover": "https://i1.sndcdn.com/art.jpg", "title": "Song",
             "fx": {"eq": "voice", "dist": -5}, "last": 123, "pos": 4, "local": True}
    snap = {"tracks": [track], "settings": {"fx": {
        "eq": "bass", "eqs": ["bass", "voice", "warm", "bass", "flat", {}, "unknown"], "eqc": {"b": 99},
    }, "invertSwipe": True}}
    save = device1.put("/api/me/library", json={"data": snap})
    assert save.status_code == 200
    other = device2.get("/api/me/library").json
    assert other["updated"] == save.json["updated"]
    assert other["data"]["settings"] == {"fx": {
        "eq": "warm", "eqs": ["bass", "voice", "warm"], "eqc": {"b": 12, "m": 0, "t": 0},
    }, "invertSwipe": True}
    stored = other["data"]["tracks"][0]
    assert stored["fx"] == {"eq": "voice", "dist": 0} and stored["cover"] == track["cover"]
    assert stored["pos"] == 4 and "local" not in stored
    assert device2.put("/api/me/library", json={"data": snap}).status_code == 409


def test_publish_edits_requires_permission_and_preserves_settings(app, make_client, signup, monkeypatch):
    c = make_client()
    signup(c, "editor@example.com", "soundeditor")
    payload = {"url": URL, "title": "Authorized original", "fx": {"eq": "bass", "rev": 30, "rate": "slowed"}}
    assert c.post("/api/posts", json=payload).status_code == 400
    assert c.post("/api/posts", json={**payload, "edit_authorized": True, "remote": "https://other.example/a.mp3"}).status_code == 400
    app.R2_OK = True
    monkeypatch.setenv("R2_PUBLIC_URL", "https://bucket.example")
    monkeypatch.setenv("R2_BUCKET", "bucket")
    key = "audio/" + hashlib.sha1(URL.encode()).hexdigest() + ".mp3"
    monkeypatch.setattr(app, "s3", lambda: SimpleNamespace(head_object=lambda **k: {"ContentLength": 1024}))
    published = c.post("/api/posts", json={**payload, "edit_authorized": True, "remote": "https://bucket.example/" + key})
    assert published.status_code == 200, published.json
    row = next(p for p in make_client().get("/api/posts").json["posts"] if p["id"] == published.json["id"])
    assert row["publishedFx"] == payload["fx"] and row["remote"] == "/api/media/" + key
    assert row["username"] == "soundeditor" and "email" not in row
    monkeypatch.setattr(app, "find_yt", lambda _: [])
    monkeypatch.setattr(app, "find_sc", lambda _: [])
    search = make_client().get("/api/find?q=authorized+original").json["ordered"][0]
    assert search["id"] == row["id"] and search["remote"] == row["remote"]
    assert search["publishedFx"] == row["publishedFx"]
