"""Find the few cards worth a model's attention, and say so when there are none."""

from __future__ import annotations

import math
import re
import sqlite3
import threading

from .cards import Card, Guide, Library

STOPWORDS = frozenset(
    "a an and are as at be been but by can code do does each every for from function get given has "
    "have how i if in input into is it its must not of on one only or return returns should so "
    "such take takes that the them then there these they this to two use using value values want "
    "when where which with without write you your def import assert test".split()
)
# A card is relevant if this much distinctive vocabulary from its title, tags and
# "use when" line appears in the task. Set on tests/retrieval.yaml, not on the benchmark.
RELEVANT = 7.0


def terms(text: str) -> list[str]:
    words = re.findall(r"[A-Za-z][A-Za-z0-9]+", text.replace("_", " "))
    return list(dict.fromkeys(w.lower() for w in words if w.lower() not in STOPWORDS))


def stem(word: str) -> str:
    for ending in ("ing", "ies", "es", "ed", "s"):
        if word.endswith(ending) and len(word) - len(ending) >= 3:
            return word[: -len(ending)]
    return word


class Index:
    def __init__(self, library: Library):
        self.library = library
        # One connection, shared by every request thread, so only one may use it at a time.
        self.lock = threading.Lock()
        self.db = sqlite3.connect(":memory:", check_same_thread=False)
        self.db.execute(
            "CREATE VIRTUAL TABLE cards USING fts5("
            "id UNINDEXED, guide UNINDEXED, title, tags, body, tokenize='porter unicode61')"
        )
        self.db.executemany(
            "INSERT INTO cards VALUES (?,?,?,?,?)",
            [
                (c.id, c.guide, f"{c.title} {c.when or ''}", " ".join(c.tags), c.body)
                for c in library.cards.values()
            ],
        )
        self.labels = {
            c.id: {stem(w) for w in terms(f"{c.title} {' '.join(c.tags)}")}
            for c in library.cards.values()
        }
        counts: dict[str, int] = {}
        for label in self.labels.values():
            for word in label:
                counts[word] = counts.get(word, 0) + 1
        self.weight = {w: math.log(len(self.labels) / n) for w, n in counts.items()}

    def search(self, query: str, guide: str | None = None, limit: int = 5) -> list[Card]:
        """Best matches first. Any term may match; rarer terms count for more."""
        words = terms(query)
        if not words:
            return []
        sql = "SELECT id FROM cards WHERE cards MATCH ?"
        args: list = [" OR ".join(f'"{w}"' for w in words)]
        if guide:
            scope = self.library.related(self.library.guide(guide))
            sql += f" AND guide IN ({','.join('?' * len(scope))})"
            args += scope
        sql += " ORDER BY bm25(cards, 0, 0, 6.0, 4.0, 1.0), id LIMIT ?"
        with self.lock:
            rows = self.db.execute(sql, [*args, limit]).fetchall()
        return [self.library.cards[r[0]] for r in rows]

    def relevance(self, query: str, card: Card) -> float:
        """How much distinctive vocabulary they share. Long questions match more by accident."""
        asked = {stem(w) for w in terms(query)}
        shared = sum(self.weight[w] for w in asked & self.labels[card.id])
        return shared / max(1.0, len(asked) / 12) ** 0.5

    def context(
        self, query: str, guide: str, limit: int = 2, budget: int = 900, relevant: float = RELEVANT
    ) -> list[Card]:
        """Cards worth adding to a prompt, within a token budget. Often none, on purpose."""
        ranked = [(self.relevance(query, c), c) for c in self.search(query, guide, 12)]
        ranked = sorted((x for x in ranked if x[0] >= relevant), key=lambda x: -x[0])
        chosen, used = [], 0
        for score, card in ranked[:limit]:
            if score >= 0.6 * ranked[0][0] and used + card.tokens <= budget:
                chosen.append(card)
                used += card.tokens
        return chosen


def brief(card: Card, guide: Guide, library: Library) -> str:
    """The card, without its example when that is in another language than the task."""
    if library.guides[card.guide].fence == guide.fence:
        return card.render()
    prose = card.body.split("```", 1)[0].strip()
    return f"## {card.title}\n" + (f"Use when: {card.when}.\n" if card.when else "") + prose + "\n"
