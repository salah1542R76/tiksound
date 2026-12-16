"""Sons déjà convertis : repérés dans la recherche, rendus tout de suite, et préparés d'avance la nuit."""
import io
import json

import pytest

YT = "https://www.youtube.com/watch?v=abcdefghij{}"


class Store:
    """Petit R2 en mémoire."""
    def __init__(self):
        self.files = {}

    def put_object(self, Key, Body, **kw):
        self.files[Key] = Body if isinstance(Body, bytes) else Body.encode()

    def get_object(self, Key, **kw):
        return {"Body": io.BytesIO(self.files[Key])}

    def download_file(self, bucket, key, path):
        with open(path, "wb") as f:
            f.write(self.files[key])

    def get_paginator(self, name):
        files = self.files

        class Pages:
            def paginate(self, Bucket, Prefix):
                yield {"Contents": [{"Key": k, "Size": len(v)} for k, v in files.items() if k.startswith(Prefix)]}
                yield {}
        return Pages()


@pytest.fixture
def store(app, monkeypatch):
    s = Store()
    monkeypatch.setenv("R2_BUCKET", "b")
    monkeypatch.setattr(app, "s3", lambda: s)
    monkeypatch.setattr(app, "R2_OK", True)
    monkeypatch.setattr(app, "_READY", set())
    return s


def found(n, title="Jul - Tchikita", author="Jul"):
    return {"src": "youtube", "url": YT.format(n), "title": title, "author": author, "duration": 200, "cover": ""}


def put(app, store, t, ext="m4a"):
    key = app.sound_keys("youtube", t["url"], t["title"], t["author"], t["duration"])[0]
    store.files[f"audio/{key}.{ext}"] = b"son"
    store.files[f"meta/{key}.json"] = json.dumps({"url": t["url"], "title": t["title"], "author": t["author"], "cover": "", "duration": 200,
                                                  "remote": True, "audio_url": f"https://cdn.example/audio/{key}.{ext}"}).encode()
    return key


def test_search_marks_the_sounds_that_start_right_away(app, make_client, store, monkeypatch):
    a, b = found(1), found(2, "Jul - Sousou")
    put(app, store, b)
    app.load_ready()
    monkeypatch.setattr(app, "find_yt", lambda q: [a, b])
    monkeypatch.setattr(app, "find_sc", lambda q: [])
    got = {t["title"]: t["ready"] for t in make_client().get("/api/find?q=jul").get_json()["ordered"]}
    assert got == {"Jul - Tchikita": False, "Jul - Sousou": True}


def test_a_copy_found_elsewhere_is_ready_too(app, store):
    t = found(3)
    store.files[f"meta/{app.twin_key(t['url'], t['title'], t['author'], t['duration'])}.json"] = b"{}"
    app.load_ready()
    assert app.is_ready(t) and not app.is_ready(found(4))


def test_sounds_kept_on_the_phone_reuse_the_ready_copy(app, make_client, store, monkeypatch):
    t = found(5)
    put(app, store, t)
    app.load_ready()
    monkeypatch.setattr(app, "paywall_on", lambda: False)
    monkeypatch.setattr(app, "convert_file", lambda *a, **k: pytest.fail("déjà converti"))
    c = make_client()
    d = c.post("/api/extract", json={**t, "store": "local"}).get_json()
    assert d["remote"] is False and d["title"] == t["title"]
    assert c.get(d["audio_url"]).data == b"son"


def test_a_missing_ready_copy_is_converted_again(app, make_client, store, monkeypatch):
    t = found(6)
    app._READY.add(app.sound_keys("youtube", t["url"], t["title"], t["author"], 200)[0])     # annoncé, mais le fichier a disparu
    monkeypatch.setattr(app, "paywall_on", lambda: False)
    monkeypatch.setattr(app, "convert_file", lambda *a, **k: app.jsonify(ok="converti"))
    assert make_client().post("/api/extract", json={**t, "store": "local"}).get_json() == {"ok": "converti"}


def night(app, monkeypatch, targets):
    calls = []
    monkeypatch.setattr(app, "night_targets", lambda: targets)
    monkeypatch.setattr(app, "extraire", lambda b, online, forced: calls.append((b["title"], online)))
    return calls


def test_the_night_prepares_only_what_is_missing_and_stops_at_its_limit(app, store, monkeypatch):
    ready = found(1)
    put(app, store, ready)
    app.load_ready()
    calls = night(app, monkeypatch, [ready] + [found(i, f"Son {i}") for i in range(2, 9)])
    assert app.prepare_night("jour 1", limit=3, pause=0) == 3
    assert calls == [("Son 2", True), ("Son 3", True), ("Son 4", True)]


def test_the_night_leaves_youtube_alone_while_it_blocks_the_server(app, store, monkeypatch):
    sc = dict(found(2, "Son SC"), url="https://soundcloud.com/x/son-sc")
    calls = night(app, monkeypatch, [found(1), sc])
    monkeypatch.setattr(app, "yt_blocked", lambda: True)
    assert app.prepare_night("jour 1", pause=0) == 1 and calls == [("Son SC", True)]


def test_a_machine_that_fell_asleep_resumes_where_it_stopped(app, store, monkeypatch):
    calls = night(app, monkeypatch, [found(i, f"Son {i}") for i in range(1, 4)])
    app.night_state({"day": "jour 1", "tried": [YT.format(1), YT.format(2)]})      # deux essais, puis la machine s'est endormie
    assert app.prepare_night("jour 1", pause=0) == 3 and calls == [("Son 3", True)]
    app.prepare_night("jour 2", pause=0)
    assert [c[0] for c in calls] == ["Son 3", "Son 1", "Son 2", "Son 3"]           # nouvelle nuit : ce qui avait échoué est retenté


def test_the_night_stops_before_filling_the_storage(app, store, monkeypatch):
    calls = night(app, monkeypatch, [found(1)])
    monkeypatch.setitem(app._STORED, "bytes", app.NIGHT_MAX_BYTES)
    assert app.prepare_night("jour 1", pause=0) == 0 and calls == []


def test_the_night_runs_once_a_day_after_3am_and_never_in_front_of_someone(app, store, monkeypatch):
    noon = 1_797_418_800                                    # 16 décembre 2026, midi à Paris
    three = noon - (noon + app.paris_offset(noon)) % 86400 + 3 * 3600
    assert app.night_due(three + 60, quiet=600)
    assert not app.night_due(three + 60, quiet=5)           # quelqu'un vient de chercher un son : on attend
    app.night_state({"day": app.night_key(three + 60), "tried": []})
    assert app.night_due(three + 3600, quiet=600)           # commencée mais pas finie : on continue
    app.night_state({"day": app.night_key(three + 60), "tried": [], "end": True})
    assert not app.night_due(three + 3600, quiet=600)
    assert not app.night_due(three + 23 * 3600, quiet=600)  # 2 h du matin : encore la même nuit
    assert app.night_due(three + 24 * 3600, quiet=600)


def test_the_night_targets_are_published_sounds_public_playlists_and_dj_moods(app, make_client, monkeypatch):
    monkeypatch.setattr(app, "find_yt", lambda q: [found(1, q), dict(found(2, q + " mix"), duration=1100)])
    moods = app.night_targets()
    assert [t["title"] for t in moods] == list(app.DJ_MOODS)   # les longs mix sont laissés de côté, comme dans le DJ


def test_a_real_start_of_the_server_reads_the_ready_list(tmp_path):
    """Démarrage complet avec R2 : la liste est lue par un fil lancé au chargement, qui ne doit rien utiliser de pas encore défini."""
    import os, subprocess, sys
    from conftest import HERE, ROOT
    code = """
import sys, time, types
sys.path[:0] = [%r, %r]
import _shims; _shims.install()
sys.setswitchinterval(1e-6)
class R2:
    tries = 0
    def get_paginator(self, name): return self
    def paginate(self, Bucket, Prefix):
        R2.tries += 1
        if R2.tries == 1: raise OSError('R2 ne repond pas')
        return [{"Contents": [{"Key": Prefix + "abc.json", "Size": 7}]}]
sys.modules["boto3"] = types.SimpleNamespace(client=lambda *a, **k: R2())
real = time.sleep; time.sleep = lambda s: real(min(s, .05))
import server
for _ in range(100):
    if server._READY and server._STORED["bytes"]: break
    real(.05)
print("PRETS", sorted(server._READY), server._STORED["bytes"])
""" % (HERE, ROOT)
    env = {k: v for k, v in os.environ.items() if k not in ("DATABASE_URL", "NIGHT_PREPARE")}
    env.update(JWT_SECRET="x", R2_AUTO_CORS="0", PYTHONUTF8="1", **{k: "x" for k in ("R2_ACCOUNT_ID", "R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY", "R2_BUCKET", "R2_PUBLIC_URL")})
    r = subprocess.run([sys.executable, "-c", code], cwd=tmp_path, env=env, capture_output=True, text=True, encoding="utf-8", timeout=90)
    assert "PRETS ['abc'] 7" in r.stdout, r.stdout + r.stderr[-2000:]


def test_a_sound_found_on_r2_is_remembered_as_ready(app, store, signup, make_client):
    """Liste incomplète : un son servi depuis R2 est noté prêt pour les recherches suivantes."""
    t = found(1)
    put(app, store, t)
    app._READY.clear()
    c = make_client()
    signup(c, "a@example.com", "alice")
    r = c.post("/api/extract", json={k: t[k] for k in ("url", "title", "author", "duration")} | {"store": "online"})
    assert r.status_code == 200 and app.is_ready(t)
