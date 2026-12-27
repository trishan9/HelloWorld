"""A local proxy: point any app at it instead of the model server, and change nothing else."""

from __future__ import annotations

import http.client
import json
import time
from collections.abc import Callable
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

from .adapter import Adapter, _text, detect_guide, examples
from .checks import python_tests
from .loop import solve
from .models import ModelError, Reply
from .monitor import PAGE, Monitor
from .sandbox import SandboxError
from .vote import MOST, agree, functions

LOCAL = {"localhost", "127.0.0.1", "::1"}
HOP = {"connection", "keep-alive", "transfer-encoding", "content-length", "te", "upgrade", "host"}
PLAIN = {"content-type", "accept", "user-agent"}  # headers that never hold a key
MAX_BODY = 32 * 1024 * 1024
ATTEMPTS = 4
WARMTH = 0.2  # the temperature used in our benchmark


class Upstream:
    """The real server, used as a model by the repair loop."""

    def __init__(self, handler: Handler, body: dict):
        self.handler, self.body = handler, body
        self.answers: dict[str, dict] = {}
        self.tokens = 0

    def chat(self, messages: list[dict], seed: int = 0, temperature: float | None = None) -> Reply:
        body = {**self.body, "messages": messages, "stream": False}
        if seed:  # a new try needs a new seed and some randomness, or it repeats the last answer
            ollama = self.handler.path.split("?")[0].endswith("/api/chat")
            knobs = dict(body.get("options") or {}) if ollama else body
            knobs["seed"] = (knobs.get("seed") or 0) + seed
            if temperature is not None:
                knobs["temperature"] = max(knobs.get("temperature") or 0, temperature)
            elif knobs.get("temperature") is not None:
                knobs["temperature"] = max(knobs["temperature"], WARMTH)
            if ollama:
                body["options"] = knobs
        payload = json.dumps(body).encode()
        response = self.handler.ask(payload)
        data = response.read()
        if response.status != 200:
            raise ModelError(data.decode("utf-8", "replace")[:500])
        answer = json.loads(data)
        message = answer["choices"][0]["message"] if "choices" in answer else answer["message"]
        text = message.get("content") or ""
        usage = answer.get("usage") or {}
        self.tokens += usage.get("total_tokens") or (
            (answer.get("prompt_eval_count") or 0) + (answer.get("eval_count") or 0)
        )
        self.answers[text] = answer
        return Reply(text, 0, 0, 0.0)


class Handler(BaseHTTPRequestHandler):
    adapter: Adapter
    upstream: str
    named: bool
    check: bool
    vote: bool
    tries: int
    public: bool
    monitor: Monitor
    say: Callable[[str], None]

    def log_message(self, *args) -> None:
        pass

    def ask(self, body: bytes | None) -> http.client.HTTPResponse:
        target = urlsplit(self.upstream)
        kind = http.client.HTTPSConnection if target.scheme == "https" else None
        connection = (kind or http.client.HTTPConnection)(target.netloc, timeout=900)
        headers = {k: v for k, v in self.headers.items() if k.lower() not in HOP}
        headers.pop("Accept-Encoding", None)
        path = self.path
        if not self.named:  # any program could be behind an address we guessed
            headers = {k: v for k, v in headers.items() if k.lower() in PLAIN}
            path = path.split("?")[0]
        connection.request(self.command, target.path.rstrip("/") + path, body, headers)
        return connection.getresponse()

    def reply(self, status: int, data: bytes, kind: str, cards: str = "") -> None:
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        if cards:
            self.send_header("X-HelloWorld-Cards", cards)
        self.end_headers()
        self.wfile.write(data)

    def fail(self, status: int, text: str) -> None:
        self.reply(status, json.dumps({"error": {"message": text}}).encode(), "application/json")

    def handle_any(self) -> None:
        # A web page can point a hostname of its own at this machine. Refuse those requests.
        host = urlsplit(f"//{self.headers.get('Host', '')}").hostname
        if not self.public and host not in LOCAL:
            return self.fail(403, "This server only answers requests from this computer.")
        if self.command == "GET" and self.path.split("?")[0].rstrip("/").startswith("/helloworld"):
            return self.dashboard()
        try:
            size = int(self.headers.get("Content-Length") or 0)
            if size > MAX_BODY:
                return self.fail(413, "Request too large.")
            body = self.rfile.read(size) if size else None
            if body and self.path.split("?")[0].endswith(("/chat/completions", "/api/chat")):
                return self.chat(json.loads(body))
            return self.relay(self.ask(body))
        except (BrokenPipeError, ConnectionResetError):
            return None
        except (json.JSONDecodeError, KeyError, TypeError, AttributeError) as exc:
            return self.fail(400, f"Could not read the request: {exc}")
        except (OSError, http.client.HTTPException, ModelError) as exc:
            self.monitor.record(how="error", ok=False)
            return self.fail(502, f"The model server at {self.upstream} failed: {exc}")

    do_GET = do_POST = do_DELETE = do_HEAD = do_OPTIONS = handle_any

    def dashboard(self) -> None:
        """Usage numbers, for this computer only, even if the adapter is shared."""
        if self.client_address[0] not in LOCAL:
            return self.fail(403, "The dashboard is only available on the computer running this.")
        path = self.path.split("?")[0].rstrip("/")
        if path == "/helloworld/stats.json":
            data = {**self.monitor.summary(), "upstream": self.upstream}
            data |= {"checks": self.check, "votes": self.vote}
            return self.reply(200, json.dumps(data).encode(), "application/json")
        if path == "/helloworld":
            return self.reply(200, PAGE.read_bytes(), "text/html; charset=utf-8")
        return self.fail(404, "Nothing here.")

    def chat(self, body: dict) -> None:
        start = time.monotonic()
        asked = body["messages"]
        messages, cards = self.adapter.prepare(asked)
        names = ",".join(c.id for c in cards)
        seen = {"model": str(body.get("model") or ""), "cards": [c.id for c in cards], "ok": True}
        tests, function = "", False
        if (
            (self.check or self.vote)
            and asked
            and asked[-1].get("role") == "user"
            and not body.get("tools")
        ):
            text = _text(asked[-1].get("content"))
            guide = detect_guide(text, self.adapter.library)
            if guide and guide.fence == "python":
                tests = examples(text)
                function = self.vote and bool(tests or functions(text))
        note = f"cards: {names or 'none'}"
        if tests or function:
            model = Upstream(self, body)
            check = python_tests(guide, tests) if tests else None
            try:
                if function:
                    outcome = agree(model, messages, text, guide, check, tests, most=self.tries)
                else:
                    outcome = solve(
                        model,
                        messages,
                        check,
                        ATTEMPTS,
                        feedback=self.adapter.settings.show_errors,
                    )
            except SandboxError as exc:
                note += f", not checked ({exc})"
            else:
                if outcome.agreement is not None:
                    note += f", {len(outcome.attempts)} answers, {outcome.agreement:.0%} agree"
                elif tests:
                    state = "passed" if outcome.passed else "did not pass"
                    note += f", examples {state} on try {len(outcome.attempts)}"
                self.finish_checked(body, model.answers[outcome.best.reply.text], names)
                self.monitor.record(
                    **seen,
                    how="vote" if function else "check",
                    answers=len(outcome.attempts),
                    agreement=outcome.agreement,
                    passed=bool(outcome.passed) if tests else None,
                    tokens=model.tokens,
                    seconds=round(time.monotonic() - start, 2),
                )
                self.say(f"{note}, {time.monotonic() - start:.1f}s")
                return
        response = self.ask(json.dumps({**body, "messages": messages}).encode())
        self.relay(response, names)
        seen["ok"] = response.status < 400
        self.monitor.record(**seen, how="pass", seconds=round(time.monotonic() - start, 2))
        self.say(f"{note}, {time.monotonic() - start:.1f}s")

    def finish_checked(self, body: dict, answer: dict, cards: str) -> None:
        """Send a finished answer in the format the client asked for."""
        if "choices" not in answer or not body.get("stream"):
            kind = "application/json" if "choices" in answer else "application/x-ndjson"
            return self.reply(200, json.dumps(answer).encode() + b"\n", kind, cards)
        choice = answer["choices"][0]
        shared = {k: answer.get(k) for k in ("id", "created", "model")}
        chunk = {**shared, "object": "chat.completion.chunk"}
        parts = [
            {"index": 0, "delta": choice["message"], "finish_reason": None},
            {"index": 0, "delta": {}, "finish_reason": choice.get("finish_reason") or "stop"},
        ]
        lines = [f"data: {json.dumps({**chunk, 'choices': [p]})}\n\n" for p in parts]
        data = "".join([*lines, "data: [DONE]\n\n"]).encode()
        return self.reply(200, data, "text/event-stream", cards)

    def relay(self, response: http.client.HTTPResponse, cards: str = "") -> None:
        """Copy the answer as it arrives, so streaming keeps working."""
        self.send_response(response.status)
        for name, value in response.getheaders():
            if name.lower() not in HOP:
                self.send_header(name, value)
        if cards:
            self.send_header("X-HelloWorld-Cards", cards)
        self.send_header("Connection", "close")
        self.end_headers()
        while chunk := response.read1(65536):
            self.wfile.write(chunk)
            self.wfile.flush()


def build(
    adapter: Adapter,
    upstream: str,
    host: str = "127.0.0.1",
    port: int = 0,
    check: bool = False,
    vote: bool = False,
    monitor: Monitor | None = None,
    tries: int = MOST,
    say: Callable[[str], None] = lambda line: print(line, flush=True),
    named: bool = False,
) -> ThreadingHTTPServer:
    settings = {
        "adapter": adapter,
        "upstream": upstream.rstrip("/"),
        "named": named,
        "check": check,
        "vote": vote,
        "tries": tries,
        "public": host not in LOCAL,
        "monitor": monitor or Monitor(keep_file=False),
        "say": staticmethod(say),
    }
    return ThreadingHTTPServer((host, port), type("Bound", (Handler,), settings))


def serve(
    adapter: Adapter,
    upstream: str,
    host: str,
    port: int,
    check: bool,
    vote: bool = False,
    log: bool = True,
    tries: int = MOST,
    named: bool = False,
) -> None:
    monitor = Monitor(keep_file=log)
    with build(adapter, upstream, host, port, check, vote, monitor, tries, named=named) as server:
        print(f"Adapter ready. Point your app at http://{host}:{port}/v1", flush=True)
        print(f"Watch it work at http://127.0.0.1:{port}/helloworld", flush=True)
        if host not in LOCAL:
            print("Warning: other computers can reach this server.", flush=True)
        server.serve_forever()
