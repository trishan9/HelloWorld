"""Talk to local models: Ollama, or any OpenAI-compatible server (llama.cpp, vLLM, LM Studio)."""

from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field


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
    url: str = field(
        default_factory=lambda: os.environ.get("HELLOWORLD_OLLAMA_URL", "http://localhost:11434")
    )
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

    def chat(self, messages: list[dict], seed: int = 0, temperature: float | None = None) -> Reply:
        start = time.monotonic()
        key = os.environ.get("HELLOWORLD_API_KEY")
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


def connect(model: str, url: str | None = None) -> Model:
    """An OpenAI-compatible server if a URL is given, otherwise local Ollama."""
    return OpenAICompatible(model, url) if url else Ollama(model)


def extract_code(text: str) -> str:
    """The longest fenced block, or the whole reply if there is none."""
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    blocks = re.findall(r"```[^\n]*\n(.*?)(?:```|\Z)", text, re.S)
    code = max(blocks, key=len) if blocks else text.strip() + "\n"
    # Small models sometimes put the language on its own line inside the block.
    return re.sub(r"\A\s*(?:python3?|py)[ \t]*\n", "", code)
