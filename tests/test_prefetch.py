"""Téléchargement de playlist qui continue appli fermée : le serveur prépare les sons de la file en arrière-plan."""
import time

TT = "https://www.tiktok.com/@someone/video/72345678901234567{:02d}"


def items(n):
    return [{"url": TT.format(i), "title": f"Son {i}", "author": "A", "duration": 60} for i in range(n)]


def fake_extraire(app, monkeypatch):
    calls = []
    monkeypatch.setattr(app, "extraire", lambda b, online, forced: calls.append((b, online)) or ("", 200))
    return calls


def wait_for(cond, s=3):
    end = time.time() + s
    while time.time() < end:
        if cond():
            return True
        time.sleep(0.02)
    return cond()


def test_server_prepares_every_sound_of_the_queue_in_the_background(app, make_client, monkeypatch):
    app.R2_OK = True
    calls = fake_extraire(app, monkeypatch)
    r = make_client().post("/api/prefetch", json={"store": "online", "items": items(3)})
    assert r.status_code == 200 and r.get_json()["queued"] == 3
    assert wait_for(lambda: len(calls) == 3)
    assert [b["url"] for b, _ in calls] == [TT.format(i) for i in range(3)]
    assert all(online for _, online in calls)                  # rangé sur R2 : l'appli le récupère d'un coup à son retour
    assert calls[0][0]["title"] == "Son 0" and calls[0][0]["duration"] == 60


def test_nothing_is_prepared_without_online_storage(app, make_client, monkeypatch):
    calls = fake_extraire(app, monkeypatch)
    app.R2_OK = False
    assert make_client().post("/api/prefetch", json={"store": "online", "items": items(2)}).get_json()["queued"] == 0
    app.R2_OK = True
    monkeypatch.setattr(app, "paywall_on", lambda: False)
    assert make_client().post("/api/prefetch", json={"store": "local", "items": items(2)}).get_json()["queued"] == 0
    time.sleep(0.2)
    assert calls == []


def test_queue_is_capped_and_cleaned(app, make_client, monkeypatch):
    app.R2_OK = True
    calls = fake_extraire(app, monkeypatch)
    bad = [{"url": 5}, "x", {"url": ""}, {"url": "https://evil.example/a"}] + items(60) + items(3)   # doublons à la fin
    r = make_client().post("/api/prefetch", json={"store": "online", "items": bad})
    assert r.get_json()["queued"] == 50
    assert wait_for(lambda: len(calls) == 50)
    assert all(isinstance(b["url"], str) and b["url"].startswith("https://www.tiktok.com/") for b, _ in calls)


def test_prefetch_is_rate_limited_per_ip(app, make_client, monkeypatch):
    app.R2_OK = True
    fake_extraire(app, monkeypatch)
    c = make_client()
    codes = [c.post("/api/prefetch", json={"store": "online", "items": items(1)}).status_code for _ in range(8)]
    assert codes[:5] == [200] * 5 and codes[-1] == 429


def test_extract_still_works_after_the_split(app, make_client, monkeypatch):
    seen = []
    monkeypatch.setattr(app, "extraire", lambda b, online, forced: seen.append((b["url"], online)) or app.jsonify(ok=1))
    r = make_client().post("/api/extract", json={"url": TT.format(1)})
    assert r.status_code == 200 and seen == [(TT.format(1), False)]
