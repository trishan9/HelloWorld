import json
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from helloworld import cli, models, sandbox, serve
from helloworld.adapter import Adapter
from helloworld.cards import Library
from helloworld.chat import Chat
from helloworld.models import ModelError, Ollama, OpenAICompatible, choose, connect

ANSWER = "Here:\n\n```python\nprint('hi')\n```\n"


def fake(names):
    """A model server that lists these models and always gives the same answer."""

    class Handler(BaseHTTPRequestHandler):
        asked = []
        keys = []
        seen = []

        def log_message(self, *args):
            pass

        def reply(self, data):
            self.send_response(200)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            self.keys.append(self.headers["Authorization"])
            self.seen.append((self.headers["X-Token"], self.path.partition("?")[2]))
            self.reply(json.dumps({"data": [{"id": name} for name in names]}).encode())

        def do_POST(self):
            self.keys.append(self.headers["Authorization"])
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            self.asked.append(body)
            chunks = [{"choices": [{"delta": {"content": c}}]} for c in ANSWER]
            lines = [f"data: {json.dumps(c)}\n\n" for c in chunks]
            self.reply("".join([*lines, "data: [DONE]\n\n"]).encode())

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_port}"


@pytest.fixture
def places(monkeypatch):
    """One Ollama and one LM Studio, both fake, and none of this computer's own settings."""
    for name in ("HELLOWORLD_URL", "HELLOWORLD_MODEL", "HELLOWORLD_API_KEY"):
        monkeypatch.delenv(name, raising=False)
    ollama, first = fake(["tiny:latest", "nomic-embed-text"])
    studio, second = fake(["org/big"])
    monkeypatch.setenv("HELLOWORLD_OLLAMA_URL", first)
    monkeypatch.setattr(models, "PORTS", {"LM Studio": second, "Nothing": "http://127.0.0.1:9"})
    yield (
        first,
        second,
        studio.RequestHandlerClass.asked,
        studio.RequestHandlerClass.keys,
        studio.RequestHandlerClass.seen,
    )
    ollama.shutdown()
    studio.shutdown()


def test_a_model_is_found_wherever_it_runs(places, monkeypatch):
    first, second, *_ = places
    assert connect("tiny") == Ollama("tiny", first)
    assert connect("org/big") == OpenAICompatible("org/big", f"{second}/v1", named=False)
    monkeypatch.setenv("HELLOWORLD_MODEL", "org/big")
    assert connect() == OpenAICompatible("org/big", f"{second}/v1", named=False)
    assert connect("tiny").model == "tiny"  # what you type wins over the default


def test_it_asks_instead_of_guessing_between_models(places):
    with pytest.raises(ModelError, match="Which model.*tiny:latest, org/big$"):
        choose()  # embedding models cannot chat, so they are not offered
    with pytest.raises(ModelError, match="No model named 'missing'"):
        choose("missing")
    assert choose(url=places[1])[0] == "org/big"  # only one, so nothing to ask


@pytest.mark.parametrize("ending", ["", "/", "/v1", "/v1/"])
def test_an_address_works_with_or_without_v1(places, ending):
    assert choose("org/big", places[1] + ending)[1].url == places[1]
    assert connect("any", places[1] + ending).url.rstrip("/") == f"{places[1]}/v1"


def test_no_server_gives_advice(places, monkeypatch):
    monkeypatch.setenv("HELLOWORLD_URL", "http://127.0.0.1:9")
    with pytest.raises(ModelError, match="No model server is running at http://127.0.0.1:9"):
        choose("tiny")


def test_the_models_command_and_the_adapter_pick_a_server(places, capsys):
    assert cli.main(["models"]) == 0
    out = capsys.readouterr().out
    assert "tiny:latest" in out and "org/big" in out and "HELLOWORLD_MODEL" in out
    assert cli.upstream(None) == (places[0], False)
    assert cli.upstream("http://localhost:1234/v1") == ("http://localhost:1234", True)


@pytest.fixture
def chat(places):
    chat = Chat(Adapter(Library()), places[1], "org/big", vote=False)
    yield chat, places[2]
    chat.close()


def test_chat_streams_and_remembers(chat):
    chat, asked = chat
    assert "".join(chat.ask("Say hi")) == ANSWER
    assert chat.note().startswith("cards: none")
    list(chat.ask("Again"))
    assert [m["role"] for m in asked[-1]["messages"]] == ["user", "assistant", "user"]
    chat.command("/new")
    assert chat.messages == []


def test_chat_can_run_and_save_the_last_code(chat, tmp_path, monkeypatch):
    chat, _ = chat
    with pytest.raises(ValueError, match="no code"):
        chat.command("/run")
    list(chat.ask("Say hi"))
    assert chat.code() == ("python", "print('hi')\n")
    ran = []
    result = sandbox.ExecutionResult("hi\n", "", 0, 5)
    monkeypatch.setattr(sandbox, "run", lambda guide, files: ran.append(files) or result)
    assert chat.command("/run") == "hi"
    assert ran == [{"main.py": "print('hi')\n"}]
    path = tmp_path / "answer.py"
    chat.command(f"/save {path}")
    assert path.read_text(encoding="utf-8") == "print('hi')\n"
    with pytest.raises(FileExistsError):
        chat.command(f"/save {path}")


def test_a_failed_answer_is_not_remembered(places):
    chat = Chat(Adapter(Library()), "http://127.0.0.1:9", "tiny", vote=False)
    with pytest.raises(ModelError, match="failed"):
        list(chat.ask("Hello"))
    assert chat.messages == []
    chat.close()


@pytest.mark.parametrize("named", [False, True])
def test_the_key_goes_only_to_an_address_the_user_gave(places, monkeypatch, named):
    _, second, _, keys, _ = places
    monkeypatch.setenv("HELLOWORLD_API_KEY", "secret")
    monkeypatch.setattr(cli, "Monitor", lambda: None)
    monkeypatch.setattr(cli, "talk", lambda chat, server: list(chat.ask("Hi")))
    if named:
        monkeypatch.setenv("HELLOWORLD_URL", second)
    assert cli.main(["chat", "-m", "org/big", "--no-vote"]) == 0  # looks, then asks
    try:
        connect("org/big").chat([{"role": "user", "content": "Hi"}])
    except ModelError:
        pass
    assert len(keys) >= 3 and set(keys) == {"Bearer secret" if named else None}


@pytest.mark.parametrize("named", [False, True])
def test_the_adapter_passes_keys_on_only_to_an_address_the_user_gave(places, named):
    _, second, _, keys, seen = places
    server = serve.build(Adapter(Library()), second, say=lambda line: None, named=named)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}/v1/models?key=hidden"
    request = urllib.request.Request(
        url, headers={"Authorization": "Bearer secret", "X-Token": "t"}
    )
    urllib.request.urlopen(request, timeout=10).read()
    server.shutdown()
    server.server_close()
    assert keys == ["Bearer secret" if named else None]
    assert seen == [("t", "key=hidden") if named else (None, "")]


def test_a_model_cannot_control_the_terminal(monkeypatch):
    text = "a\x1b]52;c;eA==\x07b\x9b2Jc\rd\n\té"
    assert models.plain(text) == text  # a file or pipe gets the text as it is
    monkeypatch.setattr("sys.stdout.isatty", lambda: True, raising=False)
    assert models.plain(text) == "a]52;c;eA==b2Jcd\n\té"
