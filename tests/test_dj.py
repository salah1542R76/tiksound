"""DJ en ligne : le vrai SDK parle à un faux serveur local, aucun test ne touche Internet."""
import http.server
import json
import threading

import pytest

PLAN = {"reply": "C'est parti !", "name": "Rap du soir", "library": [1, 1, 99, -2, 0], "rate": "slowed",
        "songs": [{"title": "Bande organisée", "author": "13 Organisé"}, {"title": " ", "author": "x"}]}


@pytest.fixture()
def claude(monkeypatch):
    pytest.importorskip("anthropic")
    seen, answer = [], {"stop_reason": "end_turn"}

    class H(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            seen.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            out = json.dumps({"id": "msg_1", "type": "message", "role": "assistant", "model": "m", "stop_sequence": None,
                              "content": [{"type": "thinking", "thinking": "", "signature": "s"}, {"type": "text", "text": json.dumps(PLAN)}],
                              "usage": {"input_tokens": 1, "output_tokens": 1}, **answer}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(out)))
            self.end_headers()
            self.wfile.write(out)

        def log_message(self, *a): pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test")
    monkeypatch.setenv("ANTHROPIC_BASE_URL", f"http://127.0.0.1:{srv.server_port}")
    yield seen, answer
    srv.shutdown()


def test_dj_is_off_without_a_key(app, make_client, signup, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    c = make_client(); signup(c, "zoe.q@t.fr", "zoequiz")
    assert c.get("/api/health").json["dj"] is False
    assert c.post("/api/dj", json={"q": "du rap"}).status_code == 404


def test_dj_keeps_only_usable_songs_and_never_sends_who_asks(app, make_client, signup, claude):
    seen, answer = claude
    assert make_client().post("/api/dj", json={"q": "du rap"}).status_code == 401
    c = make_client(); signup(c, "zoe.q@t.fr", "zoequiz")
    d = c.post("/api/dj", json={"q": "du rap pour ce soir", "library": ["A - B", "C - D"]}).json
    assert d["library"] == [1, 0] and d["rate"] == "slowed"
    assert d["songs"] == [{"title": "Bande organisée", "author": "13 Organisé"}]
    sent = json.dumps(seen[0], ensure_ascii=False)
    assert "du rap pour ce soir" in sent and "1. C - D" in sent and "zoe" not in sent
    answer["stop_reason"] = "refusal"
    assert c.post("/api/dj", json={"q": "du rap"}).status_code == 502


def test_dj_daily_limit_protects_the_bill(app, make_client, signup, claude, monkeypatch):
    import dj
    monkeypatch.setattr(dj, "DAILY", 1); monkeypatch.setattr(dj, "_used", [0, 0])
    c = make_client(); signup(c, "zoe.q@t.fr", "zoequiz")
    assert [c.post("/api/dj", json={"q": "du rap"}).status_code for _ in range(2)] == [200, 429]
    assert len(claude[0]) == 1
