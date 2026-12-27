"""Find and talk to local models: Ollama, LM Studio, or any OpenAI-compatible server."""

from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import TextIO
from urllib.parse import urlsplit


class ModelError(RuntimeError):
    """The model server could not answer."""


@dataclass(frozen=True)
class Reply:
    text: str
    prompt_tokens: int
    completion_tokens: int
    seconds: float


def _request(url: str, payload: dict | None = None, headers: dict | None = None) -> dict:
    data = json.dumps(payload).encode() if payload is not None else None
    request = urllib.request.Request(
        url, data, {"Content-Type": "application/json", **(headers or {})}
    )
    try:
        with urllib.request.urlopen(request, timeout=900) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:500]
        raise ModelError(f"{url} answered {exc.code}: {detail}") from exc
    except (OSError, json.JSONDecodeError) as exc:
        raise ModelError(f"Could not reach a model at {url}: {exc}") from exc


@dataclass
class Ollama:
    model: str
    url: str = field(default_factory=lambda: os.environ.get("HELLOWORLD_OLLAMA_URL", OLLAMA))
    temperature: float = 0.2
    context: int = 8192
    max_tokens: int = 1024

    def chat(self, messages: list[dict], seed: int = 0, temperature: float | None = None) -> Reply:
        start = time.monotonic()
        try:
            data = self._ask(messages, seed, temperature)
        except ModelError as exc:
            if "token repeat limit" not in str(exc):
                raise
            # The model got stuck in a loop. That is a bad answer, not a broken server.
            return Reply("", 0, self.max_tokens, time.monotonic() - start)
        return Reply(
            text=data["message"]["content"],
            prompt_tokens=data.get("prompt_eval_count", 0),
            completion_tokens=data.get("eval_count", 0),
            seconds=time.monotonic() - start,
        )

    def _ask(self, messages: list[dict], seed: int, temperature: float | None) -> dict:
        return _request(
            f"{self.url}/api/chat",
            {
                "model": self.model,
                "messages": messages,
                "stream": False,
                "think": False,
                "options": {
                    "temperature": self.temperature if temperature is None else temperature,
                    "seed": seed,
                    "num_ctx": self.context,
                    "num_predict": self.max_tokens,
                },
            },
        )

    def info(self) -> dict:
        """Everything needed to reproduce a run with this exact model."""
        tags = _request(f"{self.url}/api/tags")["models"]
        names = (self.model, f"{self.model}:latest")
        entry = next((m for m in tags if m["name"] in names), None)
        if entry is None:
            raise ModelError(f"Ollama has no model '{self.model}'. Try: ollama pull {self.model}")
        return {
            "backend": "ollama",
            "backend_version": _request(f"{self.url}/api/version")["version"],
            "model": self.model,
            "digest": entry["digest"],
            "parameters": entry["details"].get("parameter_size"),
            "quantization": entry["details"].get("quantization_level"),
            "temperature": self.temperature,
            "context": self.context,
            "max_tokens": self.max_tokens,
        }


@dataclass
class OpenAICompatible:
    model: str
    url: str
    temperature: float = 0.2
    max_tokens: int = 1024
    named: bool = False  # only an address the user gave may see their key

    def chat(self, messages: list[dict], seed: int = 0, temperature: float | None = None) -> Reply:
        start = time.monotonic()
        key = api_key(self.named)
        data = _request(
            f"{self.url.rstrip('/')}/chat/completions",
            {
                "model": self.model,
                "messages": messages,
                "temperature": self.temperature if temperature is None else temperature,
                "max_tokens": self.max_tokens,
                "seed": seed,
            },
            {"Authorization": f"Bearer {key}"} if key else None,
        )
        usage = data.get("usage") or {}
        return Reply(
            text=data["choices"][0]["message"].get("content") or "",
            prompt_tokens=usage.get("prompt_tokens", 0),
            completion_tokens=usage.get("completion_tokens", 0),
            seconds=time.monotonic() - start,
        )

    def info(self) -> dict:
        return {
            "backend": "openai-compatible",
            "model": self.model,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }


Model = Ollama | OpenAICompatible
OLLAMA = "http://localhost:11434"
# Where each app listens unless its owner changed it. The first one that has the model is used.
PORTS = {
    "LM Studio": "http://localhost:1234",
    "llama.cpp": "http://localhost:8080",
    "vLLM": "http://localhost:8000",
}


@dataclass(frozen=True)
class Server:
    name: str
    url: str  # without /v1
    models: tuple[str, ...]
    named: bool = False  # the user gave this address; it was not found by looking around

    def has(self, model: str) -> bool:
        """Ollama lets people leave out ":latest"."""
        return model in self.models or f"{model}:latest" in self.models


def root(url: str) -> str:
    """People paste the address with or without /v1, and both should work."""
    return url.rstrip("/").removesuffix("/v1")


CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f-\x9f]")


def plain(text: str, stream: TextIO | None = None) -> str:
    """Text from a model or its code, without the characters that can control a terminal."""
    return CONTROL.sub("", text) if (stream or sys.stdout).isatty() else text


def api_key(named: bool) -> str | None:
    """The key is only for an address the user gave. Any program could be behind a guessed one."""
    return os.environ.get("HELLOWORLD_API_KEY") if named else None


def _look(name: str, url: str, named: bool) -> Server | None:
    key = api_key(named)
    headers = {"Authorization": f"Bearer {key}"} if key else {}
    try:
        request = urllib.request.Request(f"{url}/v1/models", headers=headers)
        with urllib.request.urlopen(request, timeout=2 if name in PORTS else 5) as response:
            found = [str(m["id"]) for m in json.load(response)["data"] or []]
    except (OSError, ValueError, KeyError, TypeError):
        return None  # nothing there, or something that is not a model server
    return Server(
        name,
        url,
        tuple(m for m in found if "embed" not in m.lower() and not CONTROL.search(m)),
        named,
    )


def servers(url: str | None = None) -> list[Server]:
    """The model servers that answer. A given address, or HELLOWORLD_URL, is the only one asked."""
    url = url or os.environ.get("HELLOWORLD_URL")
    if url:
        places = {urlsplit(url).netloc or url: root(url)}
    else:
        places = {"Ollama": root(os.environ.get("HELLOWORLD_OLLAMA_URL", OLLAMA)), **PORTS}
    with ThreadPoolExecutor(len(places)) as pool:
        return [s for s in pool.map(_look, places, places.values(), [bool(url)] * len(places)) if s]


def choose(model: str | None = None, url: str | None = None) -> tuple[str, Server]:
    """The model to use, and where it runs. Guesses only when there is nothing to choose."""
    found = servers(url)
    if not found:
        given = url or os.environ.get("HELLOWORLD_URL")
        raise ModelError(
            f"No model server is running {f'at {given}' if given else 'on this computer'}. "
            "Start Ollama, LM Studio, llama.cpp or vLLM, or give an address with HELLOWORLD_URL."
        )
    model = model or os.environ.get("HELLOWORLD_MODEL")
    if model:
        for server in found:
            if server.has(model):
                return model, server
        have = ", ".join(m for s in found for m in s.models) or "none"
        raise ModelError(f"No model named '{model}'. Available: {have}")
    everything = [(m, s) for s in found for m in s.models]
    if len(everything) == 1:
        return everything[0]
    if not everything:
        raise ModelError(f"{found[0].name} is running but has no models yet.")
    raise ModelError(
        "Which model? Add -m NAME, or set HELLOWORLD_MODEL. Available: "
        + ", ".join(m for m, _ in everything)
    )


def connect(model: str | None = None, url: str | None = None) -> Model:
    """The chosen model, on the given server or on the one where it is found."""
    url = url or os.environ.get("HELLOWORLD_URL")
    model = model or os.environ.get("HELLOWORLD_MODEL")
    if url and model:  # nothing to look up; some servers do not list their models
        address = url if urlsplit(url).path.strip("/") else f"{root(url)}/v1"
        return OpenAICompatible(model, address, named=True)
    name, server = choose(model, url)
    if server.name == "Ollama":
        return Ollama(name, server.url)
    return OpenAICompatible(name, f"{server.url}/v1", named=server.named)


def extract_code(text: str) -> str:
    """The longest fenced block, or the whole reply if there is none."""
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    blocks = re.findall(r"```[^\n]*\n(.*?)(?:```|\Z)", text, re.S)
    code = max(blocks, key=len) if blocks else text.strip() + "\n"
    # Small models sometimes put the language on its own line inside the block.
    return re.sub(r"\A\s*(?:python3?|py)[ \t]*\n", "", code)
