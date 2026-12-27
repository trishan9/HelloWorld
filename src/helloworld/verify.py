"""Run every card's example and check it prints exactly what the card claims."""

from __future__ import annotations

import datetime
import json
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass

from . import sandbox
from .cards import Card, Library


@dataclass(frozen=True)
class Verification:
    card: Card
    ok: bool
    actual: str
    reason: str = ""


def _lines(text: str) -> list[str]:
    return [line.rstrip() for line in text.strip().splitlines()]


def _verify_one(library: Library, card: Card) -> Verification:
    guide = library.guides[card.guide]
    result = sandbox.run(guide, {guide.file: card.example})
    if not result.success:
        why = "timed out" if result.timed_out else f"exit code {result.exit_code}"
        detail = (result.stderr or result.stdout).strip()[-1500:]
        return Verification(card, False, result.stdout, f"{why}\n{detail}")
    if card.expected is None:
        return Verification(card, False, result.stdout, "no ```output block")
    if _lines(result.stdout) != _lines(card.expected):
        return Verification(card, False, result.stdout, "output differs from the card")
    return Verification(card, True, result.stdout)


def verify(library: Library, cards: list[Card], jobs: int = 3) -> Iterator[Verification]:
    """Yield results in card order. `jobs` containers run at once."""
    for guide in {c.guide: library.guides[c.guide] for c in cards}.values():
        sandbox.ensure_image(guide)
    with ThreadPoolExecutor(jobs) as pool:
        yield from pool.map(lambda card: _verify_one(library, card), cards)


def add_output(card: Card, actual: str) -> None:
    """Append the real output to a card that has none yet, for its author to review."""
    text = card.path.read_text(encoding="utf-8").rstrip()
    card.path.write_text(f"{text}\n\n```output\n{actual.rstrip()}\n```\n", encoding="utf-8")


def record(library: Library, passed: list[Card]) -> None:
    """Save which exact card texts were executed. Edited cards become unverified."""
    ledger = {k: v for k, v in library.verified.items() if k in library.cards}
    today = datetime.date.today().isoformat()
    for card in passed:
        if ledger.get(card.id, {}).get("digest") != card.digest:
            image = library.guides[card.guide].image
            ledger[card.id] = {"digest": card.digest, "image": image, "date": today}
    path = library.root / "verified.json"
    path.write_text(json.dumps(ledger, indent=1, sort_keys=True) + "\n", encoding="utf-8")
