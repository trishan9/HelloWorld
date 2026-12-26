import http.client
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
import yaml

from helloworld import adapter as adapters
from helloworld import public, serve
from helloworld.adapter import Adapter, Settings, detect_guide, examples
from helloworld.cards import Library
from helloworld.checks import Check
from helloworld.models import Reply
from helloworld.search import Index

QUESTIONS = yaml.safe_load((Path(__file__).parent / "retrieval.yaml").read_text())
SORT = "Write a Python function that returns a build order from dependencies, or finds a cycle."


@pytest.fixture(scope="module")
def library():
    return Library()


def test_search_finds_the_right_card_and_knows_when_to_stay_quiet(library):
    index = Index(library)
    right = quiet = 0
    for q in QUESTIONS:
        found = index.context(q["ask"], q["guide"])
        if q["card"]:
            assert q["card"] in library.cards
            right += bool(found) and found[0].id == q["card"]
        else:
            quiet += not found
    wanted = sum(bool(q["card"]) for q in QUESTIONS)
    assert right >= 0.9 * wanted
    assert quiet >= 0.8 * (len(QUESTIONS) - wanted)


@pytest.mark.parametrize(
    ("text", "guide"),
    [
        ("Fix this:\n```rust\nfn main() {}\n```", "rust"),
        ("write a TypeScript function", "typescript"),
        ("Write a JavaScript function", "javascript"),
        ("Add an endpoint to my Python FastAPI service", "fastapi"),
        ("How do I read a file in Go?", "go"),
        ("Implement a C++ class", "cpp"),
        ("Where did they go? Write a function that tells me", "python"),
        ("Write a function that reverses a string", "python"),
        ("What should I cook tonight?", None),
    ],
)
def test_detects_the_language(library, text, guide):
    found = detect_guide(text, library)
    assert (found.id if found else None) == guide


def test_reads_only_usable_examples_from_a_request():
    text = "def f(x):\n    >>> f(2)\n    4\n    >>> f(y)\n    1\n"
    text += "    f([1]) == [1]\n    round(2) == 2\n"
    tests = examples(text)
    assert "assert f(2) == 4" in tests and "assert f([1]) == [1]" in tests
    assert "f(y)" not in tests and "round" not in tests
    assert examples("no examples here") == ""


def test_notes_go_into_the_latest_user_message_only(library):
    asked = [
        {"role": "user", "content": SORT},
        {"role": "assistant", "content": "ok"},
        {"role": "user", "content": [{"type": "text", "text": SORT}]},
    ]
    sent, cards = Adapter(library).prepare(asked)
    assert [c.id for c in cards][0] == "algorithms/topological-sort"
    assert sent[0]["content"] == SORT
    assert "Reference notes" in sent[2]["content"][0]["text"]
    assert asked[2]["content"] == [{"type": "text", "text": SORT}], "the request must not change"


def test_chat_about_other_things_passes_through(library):
    asked = [{"role": "user", "content": "What should I cook tonight?"}]
    assert Adapter(library).prepare(asked) == (asked, [])


def test_settings_can_skip_cards_and_survive_a_round_trip(library, tmp_path):
    settings = Settings(model="m", skip=["algorithms/topological-sort"])
    settings.save(tmp_path / "a" / "m.json")
    loaded = Settings.load(tmp_path / "a" / "m.json")
    assert loaded == settings
    cards = Adapter(library, loaded).choose(SORT, library.guide("python"))
    assert "algorithms/topological-sort" not in [c.id for c in cards]
    (tmp_path / "bad.json").write_text('{"surprise": 1}')
    with pytest.raises(ValueError, match="surprise"):
        Settings.load(tmp_path / "bad.json")


def test_a_gain_must_be_larger_than_chance():
    assert adapters.clear_gain([0.2] * 10, [0.5] * 10)
    assert not adapters.clear_gain([0.5] * 10, [0.5] * 10)
    lucky = [0.9, 0.1, 0.6, 0.4, 0.5, 0.5, 0.7, 0.5]
    assert not adapters.clear_gain([0.5] * 8, lucky)


class Practice:
    guide = "python"
    hidden = "tests"

    def __init__(self, name, question):
        self.id, self.question = name, question

    def statement(self):
        return self.question

    def finish(self, code):
        return code


@pytest.mark.parametrize("helps", [True, False])
def test_tuning_keeps_cards_only_if_they_help(library, monkeypatch, helps):
    class Model:
        model = "fake"

        def chat(self, messages, seed=0):
            noted = "Reference notes" in messages[0]["content"]
            return Reply("good" if noted == helps else "bad", 10 + 100 * noted, 5, 0.1)

    monkeypatch.setattr(
        adapters,
        "python_tests",
        lambda *a: lambda code: Check("good" in code, share="good" in code),
    )
    tasks = [Practice("a", SORT), Practice("b", "Detect a cycle in a linked list")]
    settings = adapters.tune(Model(), tasks, library, repeats=1, log=lambda s: None)
    assert (settings.cards > 0) == helps
    assert bool(settings.skip) != helps


@pytest.fixture
def upstream():
    """A model server that records requests and answers from a script."""

    class Fake(BaseHTTPRequestHandler):
        seen: list = []
        answers: list = []

        def log_message(self, *args):
            pass

        def do_GET(self):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'{"data": []}')

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            self.seen.append((self.path, body, dict(self.headers)))
            self.send_response(200)
            if body.get("stream"):
                self.send_header("Content-Type", "text/event-stream")
                self.end_headers()
                self.wfile.write(b"data: one\n\ndata: [DONE]\n\n")
                return
            message = {"role": "assistant", "content": self.answers.pop(0)}
            self.end_headers()
            self.wfile.write(json.dumps({"id": "x", "choices": [{"message": message}]}).encode())

    Fake.seen, Fake.answers = [], []
    server = ThreadingHTTPServer(("127.0.0.1", 0), Fake)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield server
    server.shutdown()


@pytest.fixture
def proxy(library, upstream):
    servers = []

    def start(check=False):
        url = f"http://127.0.0.1:{upstream.server_port}"
        server = serve.build(Adapter(library), url, check=check)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        servers.append(server)
        return server.server_port

    yield start
    for server in servers:
        server.shutdown()


def call(port, body=None, path="/v1/chat/completions", host=None):
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=20)
    headers = {"Host": host} if host else {}
    data = json.dumps(body) if body is not None else None
    connection.request("POST" if body is not None else "GET", path, data, headers)
    response = connection.getresponse()
    return response, response.read()


def test_proxy_adds_notes_and_keeps_streaming(upstream, proxy):
    port = proxy()
    body = {"model": "m", "stream": True, "messages": [{"role": "user", "content": SORT}]}
    response, data = call(port, body)
    assert data == b"data: one\n\ndata: [DONE]\n\n"
    assert "algorithms/topological-sort" in response.getheader("X-HelloWorld-Cards")
    path, sent, _ = upstream.RequestHandlerClass.seen[0]
    assert path == "/v1/chat/completions" and sent["model"] == "m"
    assert sent["messages"][0]["content"].startswith("Reference notes")
    response, data = call(port, path="/v1/models")
    assert (response.status, data) == (200, b'{"data": []}')


def test_proxy_refuses_other_hosts_and_bad_requests(upstream, proxy):
    port = proxy()
    assert call(port, {"messages": []}, host="evil.example")[0].status == 403
    assert call(port, {"model": "m"})[0].status == 400
    assert not upstream.RequestHandlerClass.seen


@pytest.mark.parametrize("stream", [True, False])
def test_proxy_can_check_and_repair(upstream, proxy, monkeypatch, stream):
    monkeypatch.setattr(
        serve,
        "python_tests",
        lambda guide, tests: lambda code: Check("n * 2" in code, "expected 4", 0.0),
    )
    fake = upstream.RequestHandlerClass
    fake.answers += ["```python\ndef f(n): return n\n```", "```python\ndef f(n): return n * 2\n```"]
    question = "Write a function f that doubles.\n>>> f(2)\n4\n"
    body = {"model": "m", "stream": stream, "temperature": 0}
    body["messages"] = [{"role": "user", "content": question}]
    _, data = call(proxy(check=True), body)
    assert len(fake.seen) == 2, "one answer, one more try"
    first, second = (sent for _, sent, _ in fake.seen)
    assert first["messages"] == second["messages"], "a fresh try does not see the error"
    assert "seed" not in first and second["seed"] == 1
    assert (first["temperature"], second["temperature"]) == (0, 0.2), "or it would repeat itself"
    assert b"n * 2" in data
    assert data.endswith(b"data: [DONE]\n\n") == stream


def test_ollama_tries_and_shown_errors(library, upstream, monkeypatch):
    monkeypatch.setattr(
        serve, "python_tests", lambda *a: lambda code: Check("n * 2" in code, "expected 4", 0.0)
    )
    fake = upstream.RequestHandlerClass
    fake.answers += ["```python\ndef f(n): return n\n```", "```python\ndef f(n): return n * 2\n```"]
    adapter = Adapter(library, Settings(show_errors=True))
    server = serve.build(adapter, f"http://127.0.0.1:{upstream.server_port}", check=True)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    question = "Write a function f that doubles.\n>>> f(2)\n4\n"
    body = {"model": "m", "options": {"num_ctx": 9, "seed": 5}}
    body["messages"] = [{"role": "user", "content": question}]
    call(server.server_port, body, path="/api/chat")
    server.shutdown()
    second = fake.seen[1][1]
    assert "expected 4" in second["messages"][-1]["content"]
    assert second["options"] == {"num_ctx": 9, "seed": 6}, "other options survive"


def test_proxy_reports_a_missing_model_server(library):
    server = serve.build(Adapter(library), "http://127.0.0.1:9")
    threading.Thread(target=server.serve_forever, daemon=True).start()
    response, data = call(server.server_port, {"messages": [{"role": "user", "content": "hi"}]})
    server.shutdown()
    assert response.status == 502 and b"failed" in data


def test_humaneval_file_is_read_like_our_own_tasks(tmp_path):
    row = {
        "task_id": "T/0",
        "prompt": 'import math\n\ndef twice(n):\n    """\n    >>> twice(2)\n    4\n    """\n',
        "entry_point": "twice",
        "canonical_solution": "    return n * 2\n",
        "test": "def check(candidate):\n    assert candidate(3) == 6\n",
    }
    path = tmp_path / "h.jsonl"
    path.write_text(json.dumps(row))
    (task,) = public.load(path)
    assert "assert twice(2) == 4" in task.visible
    assert "candidate(3)" not in task.statement(), "official tests must stay hidden"
    assert task.finish("def twice(n): return n * 2").startswith("import math")
    path.write_text("{}")
    with pytest.raises(ValueError, match="not a HumanEval or MBPP"):
        public.load(path)


def test_assert_lines_are_used_as_they_are():
    text = "Write a function.\nassert set(shared((1, 2), (2, 3))) == set((2,))\nassert not odd(2)"
    tests = examples(text)
    assert "from solution import odd, shared" in tests
    assert "assert set(shared((1, 2), (2, 3))) == set((2,))" in tests
    assert "assert not odd(2)" in tests


def test_public_answers_are_cleaned_the_same_way_for_everyone():
    code = "import math\ndef f(x):\n    return x\n\nassert f(1) == 2\nprint(f(1))"
    assert public.tidy(code) == "import math\n\ndef f(x):\n    return x\n"
    assert public.tidy("Here it is:\ndef f(x):\n    return x\nHope this helps!").startswith("def f")
    assert public.tidy("nothing here") == "nothing here"
