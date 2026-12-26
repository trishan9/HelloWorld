import json
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from helloworld import serve
from helloworld.adapter import Adapter
from helloworld.cards import Library
from helloworld.monitor import Monitor, report


class Fake(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        self.rfile.read(int(self.headers["Content-Length"]))
        data = json.dumps({"choices": [{"message": {"content": "SECRET ANSWER"}}]}).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


@pytest.fixture
def running(tmp_path):
    upstream = ThreadingHTTPServer(("127.0.0.1", 0), Fake)
    monitor = Monitor(tmp_path / "usage.jsonl")
    url = f"http://127.0.0.1:{upstream.server_port}"
    server = serve.build(Adapter(Library()), url, monitor=monitor)
    for s in (upstream, server):
        threading.Thread(target=s.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}", tmp_path / "usage.jsonl"
    server.shutdown()
    upstream.shutdown()


def post(base):
    body = {"model": "tiny", "messages": [{"role": "user", "content": "SECRET QUESTION"}]}
    request = urllib.request.Request(f"{base}/v1/chat/completions", json.dumps(body).encode())
    return urllib.request.urlopen(request, timeout=10).read()


def test_requests_are_counted_without_their_content(running):
    base, path = running
    post(base)
    with urllib.request.urlopen(f"{base}/helloworld/stats.json", timeout=10) as response:
        stats = json.load(response)
    assert stats["requests"] == 1 and stats["models"] == [["tiny", 1]] and stats["errors"] == 0
    assert "SECRET" not in path.read_text(encoding="utf-8")
    with urllib.request.urlopen(f"{base}/helloworld", timeout=10) as response:
        assert b"HelloWorld monitor" in response.read()


def test_numbers_survive_a_restart_and_a_damaged_line(tmp_path):
    path = tmp_path / "usage.jsonl"
    Monitor(path).record(model="m", how="vote", ok=True, seconds=2.0, agreement=0.9, answers=4)
    with path.open("a", encoding="utf-8") as file:
        file.write('{"at": "2026-\n')
    summary = Monitor(path).summary()
    assert summary["requests"] == 1 and summary["agreement"] == 0.9
    assert "1 by voting" in report(summary)


def test_nothing_is_written_when_the_log_is_off(tmp_path, monkeypatch):
    monkeypatch.setenv("HELLOWORLD_HOME", str(tmp_path))
    Monitor(keep_file=False).record(model="m", how="pass", ok=True)
    assert not list(tmp_path.iterdir())
