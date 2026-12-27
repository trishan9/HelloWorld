"""`helloworld chat`: talk to a local model in the terminal, with the adapter in between."""

from __future__ import annotations

import http.client
import json
import queue
import re
import sys
import threading
from collections.abc import Iterator
from pathlib import Path

from . import sandbox
from .adapter import Adapter
from .cards import Library
from .models import ModelError, extract_code, plain
from .monitor import Monitor
from .serve import build
from .vote import MOST

HELP = """/run         run the last code in the sandbox
/save FILE   save the last code
/new         forget the conversation
/exit        leave"""


class Chat:
    """One conversation. It uses the same adapter as `helloworld serve`, on a private port."""

    def __init__(
        self,
        adapter: Adapter,
        upstream: str,
        model: str,
        vote: bool = True,
        tries: int = MOST,
        monitor: Monitor | None = None,
        key: str | None = None,
    ):
        self.library: Library = adapter.library
        self.model = model
        self.key = key
        self.messages: list[dict] = []
        self.notes: queue.Queue[str] = queue.Queue()
        self.server = build(
            adapter,
            upstream,
            check=True,
            vote=vote,
            monitor=monitor,
            tries=tries,
            say=self.notes.put,
            named=key is not None,  # a key comes only with an address the user gave
        )
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self) -> None:
        self.server.shutdown()
        self.server.server_close()

    def ask(self, text: str) -> Iterator[str]:
        """The answer, piece by piece. The conversation remembers it only once it is complete."""
        messages = [*self.messages, {"role": "user", "content": text}]
        headers = {"Content-Type": "application/json"}
        if self.key:
            headers["Authorization"] = f"Bearer {self.key}"
        connection = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=900)
        answer = ""
        try:
            body = {"model": self.model, "messages": messages, "stream": True}
            connection.request("POST", "/v1/chat/completions", json.dumps(body), headers)
            response = connection.getresponse()
            if response.status != 200:
                raise ModelError(response.read().decode("utf-8", "replace")[:500])
            for line in response:
                data = line.decode("utf-8", "replace").removeprefix("data:").strip()
                if not data.startswith("{"):
                    continue  # blank lines, comments and [DONE]
                choices = json.loads(data).get("choices") or [{}]
                if piece := (choices[0].get("delta") or {}).get("content"):
                    answer += piece
                    yield piece
        except (OSError, http.client.HTTPException) as exc:
            raise ModelError(f"The answer stopped early: {exc}") from exc
        finally:
            connection.close()
        self.messages = [*messages, {"role": "assistant", "content": answer}]

    def note(self) -> str:
        """What the adapter did for the last answer, such as how many answers agreed."""
        try:
            return self.notes.get(timeout=2)
        except queue.Empty:
            return ""

    def code(self) -> tuple[str, str]:
        """The language and text of the last code in the conversation."""
        for message in reversed(self.messages):
            if message["role"] == "assistant" and "```" in message["content"]:
                code = extract_code(message["content"])
                tag = re.search(r"```([\w+#-]*)[^\n]*\n" + re.escape(code), message["content"])
                return (tag[1].lower() if tag else ""), code
        raise ValueError("There is no code in this conversation yet.")

    def run(self) -> str:
        language, code = self.code()
        guide = self.library.guide(language or "python")
        result = sandbox.run(guide, {guide.file: code})
        output = (result.stdout + result.stderr).rstrip()
        if result.timed_out:
            output += f"\nStopped after {guide.timeout} seconds."
        return output or "It ran and printed nothing."

    def save(self, name: str) -> str:
        if not name:
            raise ValueError("Give a file name: /save answer.py")
        path = Path(name).expanduser()
        with path.open("x", encoding="utf-8") as file:  # never replaces a file
            file.write(self.code()[1])
        return f"Saved {path}"

    def command(self, line: str) -> str:
        word, _, rest = line.partition(" ")
        if word == "/run":
            return self.run()
        if word == "/save":
            return self.save(rest.strip())
        if word == "/new":
            self.messages = []
            return "New conversation."
        return HELP


def talk(chat: Chat, server: str) -> None:
    """The loop that people see."""
    screen = sys.stdout.isatty()

    def quiet(text: str) -> str:
        return f"\033[2m{text}\033[0m" if screen else text

    print(f"{chat.model} on {server}. Type /help for commands.")
    while True:
        try:
            line = input("\n› " if screen else "").strip()
        except (EOFError, KeyboardInterrupt):
            return print()
        if not line:
            continue
        if line in ("/exit", "/quit"):
            return None
        try:
            if line.startswith("/"):
                print(plain(chat.command(line)))
                continue
            if screen:
                print(quiet("working..."), end="", flush=True)
            first = True
            for piece in chat.ask(line):
                if first and screen:
                    print("\r\033[K", end="")
                first = False
                print(plain(piece), end="", flush=True)
            print()
            if note := chat.note():
                print(quiet(f"[{plain(note)}]"))
        except KeyboardInterrupt:
            print("\nStopped.")
        except KeyError as exc:
            print(plain(f"error: {exc.args[0]}"))
        except FileExistsError as exc:
            print(f"error: {exc.filename} already exists")
        except (ModelError, sandbox.SandboxError, ValueError, OSError) as exc:
            print(plain(f"error: {exc}"))
