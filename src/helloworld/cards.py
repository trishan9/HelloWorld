"""Load guides from disk.

A guide is a folder in knowledge/ holding a guide.yaml (how to run code) and one
Markdown card per idea. Cards are the source of truth; nothing is generated.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path

import yaml

KINDS = ("step", "api", "recipe", "pitfall")
MAX_CARD_TOKENS = 550
FENCE = re.compile(r"^```([\w+#-]*)[^\n]*\n(.*?)^```\s*$", re.M | re.S)


class CardError(ValueError):
    """A knowledge file is malformed."""


def estimate_tokens(text: str) -> int:
    """Rough count (4 characters per token), used only for budgeting."""
    return (len(text) + 3) // 4


def knowledge_dir() -> Path:
    if override := os.environ.get("HELLOWORLD_KNOWLEDGE"):
        return Path(override)
    here = Path(__file__).resolve()
    checkout = here.parents[2] / "knowledge"
    return checkout if checkout.is_dir() else here.parent / "_knowledge"


@dataclass(frozen=True)
class Guide:
    """A language or framework, and how to run its code in the sandbox."""

    id: str
    name: str
    image: str
    file: str
    run: str
    fence: str
    kind: str = "language"
    aliases: tuple[str, ...] = ()
    setup: str = ""
    timeout: int = 30
    memory: str = "512m"


@dataclass(frozen=True)
class Card:
    id: str
    title: str
    guide: str
    kind: str
    body: str
    source: str
    path: Path
    step: int | None = None
    when: str | None = None
    since: str | None = None
    tags: tuple[str, ...] = field(default=())

    @cached_property
    def blocks(self) -> list[tuple[str, str]]:
        return FENCE.findall(self.body)

    @property
    def example(self) -> str:
        return next((code for lang, code in self.blocks if lang != "output"), "")

    @property
    def expected(self) -> str | None:
        return next((code for lang, code in self.blocks if lang == "output"), None)

    @property
    def digest(self) -> str:
        return hashlib.sha256(self.body.encode()).hexdigest()[:16]

    def render(self) -> str:
        since = f" (since {self.since})" if self.since else ""
        when = f"Use when: {self.when}.\n" if self.when else ""
        body = self.body.replace("```output", "Output:\n```").strip()
        return f"## {self.title}{since}\n{when}{body}\n"

    @property
    def tokens(self) -> int:
        return estimate_tokens(self.render())


def parse_card(path: Path, guide: str) -> Card:
    text = path.read_text(encoding="utf-8")
    parts = text.split("---\n", 2)
    if len(parts) != 3 or parts[0].strip():
        raise CardError(f"{path}: must start with a '---' front matter block")
    try:
        meta = yaml.safe_load(parts[1]) or {}
    except yaml.YAMLError as exc:
        raise CardError(f"{path}: invalid front matter: {exc}") from exc
    unknown = set(meta) - {"title", "kind", "step", "since", "tags", "source", "when"}
    if unknown:
        raise CardError(f"{path}: unknown fields {sorted(unknown)}")
    for key in ("title", "kind", "source"):
        if not meta.get(key):
            raise CardError(f"{path}: missing '{key}'")
    if meta["kind"] not in KINDS:
        raise CardError(f"{path}: kind must be one of {', '.join(KINDS)}")
    if (meta["kind"] == "step") != isinstance(meta.get("step"), int):
        raise CardError(f"{path}: 'step' number is required for kind: step, and only there")
    return Card(
        id=f"{guide}/{re.sub(r'^[0-9]+-', '', path.stem)}",
        title=str(meta["title"]),
        guide=guide,
        kind=meta["kind"],
        body=parts[2].strip() + "\n",
        source=str(meta["source"]),
        path=path,
        step=meta.get("step"),
        when=str(meta["when"]) if meta.get("when") else None,
        since=str(meta["since"]) if meta.get("since") else None,
        tags=tuple(map(str, meta.get("tags") or ())),
    )


class Library:
    """Every guide and card, loaded once."""

    def __init__(self, root: Path | None = None):
        self.root = root or knowledge_dir()
        self.guides: dict[str, Guide] = {}
        self.cards: dict[str, Card] = {}
        for config in sorted(self.root.glob("*/guide.yaml")):
            gid = config.parent.name
            data = yaml.safe_load(config.read_text(encoding="utf-8"))
            data["aliases"] = tuple(data.get("aliases", ()))
            try:
                self.guides[gid] = Guide(id=gid, **data)
            except TypeError as exc:
                raise CardError(f"{config}: {exc}") from exc
            for path in sorted(config.parent.glob("*.md")):
                card = parse_card(path, gid)
                if card.id in self.cards:
                    raise CardError(f"{path}: duplicate card id {card.id}")
                self.cards[card.id] = card
        ledger = self.root / "verified.json"
        self.verified: dict[str, dict] = (
            json.loads(ledger.read_text(encoding="utf-8")) if ledger.exists() else {}
        )

    def guide(self, name: str) -> Guide:
        wanted = name.strip().lower()
        for guide in self.guides.values():
            if wanted in (guide.id, guide.name.lower(), *guide.aliases):
                return guide
        raise KeyError(f"No guide for '{name}'. Available: {', '.join(self.guides)}")

    def is_verified(self, card: Card) -> bool:
        """True only if this exact text was executed and printed what it claims."""
        return self.verified.get(card.id, {}).get("digest") == card.digest

    def steps(self, guide: str) -> list[Card]:
        found = [c for c in self.cards.values() if c.guide == guide and c.kind == "step"]
        return sorted(found, key=lambda c: c.step or 0)

    def related(self, guide: Guide) -> list[str]:
        """The guide itself plus topics, such as algorithms, that apply to any language."""
        topics = [g.id for g in self.guides.values() if g.kind == "topic"]
        return list(dict.fromkeys([guide.id, *topics]))

    def playbook(self, name: str) -> str:
        """One line per technique: when to use it. The details stay in the cards."""
        guide = self.guide(name)
        lines = [
            f"- {c.when} -> {c.title} [{c.id}]"
            for c in self.cards.values()
            if c.guide == guide.id and c.when
        ]
        if not lines:
            raise KeyError(f"{guide.name} has no playbook. Try 'algorithms'.")
        return f"# {guide.name}: when to use what\n" + "\n".join(lines) + "\n"

    def learn(self, name: str, step: int | None = None, budget: int = 2000) -> str:
        """A short course: one step, or as many steps as fit in the token budget."""
        guide = self.guide(name)
        steps = self.steps(guide.id)
        if not steps:
            return self.playbook(guide.id)
        if step is not None:
            card = next((c for c in steps if c.step == step), None)
            if card is None:
                raise KeyError(f"{guide.name} has steps 1 to {len(steps)}")
            following = next((c for c in steps if c.step == step + 1), None)
            tail = f"Next: step {step + 1}, {following.title}" if following else "Last step."
            return f"# {guide.name}, step {step} of {len(steps)}\n\n{card.render()}\n{tail}\n"
        out = f"# {guide.name} in {len(steps)} short steps\n"
        for card in steps:
            piece = "\n" + card.render()
            if estimate_tokens(out + piece) > budget:
                out += f"\n(Stopped at {budget} tokens. Continue with step {card.step}.)\n"
                break
            out += piece
        return out


def lint(library: Library) -> list[str]:
    """Problems a contributor should fix, without running any code."""
    problems = []
    for guide in library.guides.values():
        numbers = [c.step for c in library.steps(guide.id)]
        if numbers != list(range(1, len(numbers) + 1)) or (not numbers and guide.kind != "topic"):
            problems.append(f"{guide.id}: steps must be numbered 1, 2, 3... (found {numbers})")
    for card in library.cards.values():
        where = card.path.relative_to(library.root)
        fence = library.guides[card.guide].fence
        langs = [lang for lang, _ in card.blocks]
        if langs != [fence, "output"]:
            problems.append(
                f"{where}: needs one ```{fence} block then one ```output block (found {langs})"
            )
        if library.guides[card.guide].kind == "topic" and not card.when:
            problems.append(f"{where}: cards in a topic need a 'when' line")
        if card.tokens > MAX_CARD_TOKENS:
            problems.append(f"{where}: about {card.tokens} tokens; the limit is {MAX_CARD_TOKENS}")
        if not card.source.startswith("https://"):
            problems.append(f"{where}: source must be an https:// link")
    return problems
