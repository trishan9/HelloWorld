"""An adapter for a model you cannot, or do not want to, fine-tune.

It decides, for each request, which few cards are worth their tokens. `tune` learns those
decisions for one model from practice tasks. The weights never change: the result is a small
JSON file that can be read, shared and deleted.
"""

from __future__ import annotations

import ast
import builtins
import json
import random
import re
import statistics
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from .cards import Card, Guide, Library
from .checks import python_tests
from .errors import diagnose
from .models import Model, extract_code
from .search import RELEVANT, Index, brief

if TYPE_CHECKING:
    from .bench import Task

NOTES = "Reference notes. Use them only if they are relevant.\n\n{notes}\n---\n\n"
CODING = re.compile(
    r"```|\bdef |\b(code|coding|function|implement|program|algorithm|script|class|method|api|"
    r"compile|debug|bug|refactor|write a|return)\b",
    re.I,
)


@dataclass
class Settings:
    """What was learned about one model. The defaults suit a small model that was not tuned."""

    model: str = ""
    cards: int = 2
    budget: int = 900
    relevant: float = RELEVANT
    # After a failed check: show the model its error, or just try again from the start?
    # The 3B model we measured did better with a fresh try (docs/benchmark.md).
    show_errors: bool = False
    skip: list[str] = field(default_factory=list)
    evidence: dict = field(default_factory=dict)

    @classmethod
    def load(cls, path: Path) -> Settings:
        data = json.loads(path.read_text(encoding="utf-8"))
        unknown = set(data) - set(cls.__dataclass_fields__)
        if unknown:
            raise ValueError(f"{path}: unknown settings {', '.join(sorted(unknown))}")
        return cls(**data)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(asdict(self), indent=2) + "\n", encoding="utf-8")


def detect_guide(text: str, library: Library, default: str = "python") -> Guide | None:
    """The language a request is about, or None if it is not about code."""
    languages = [g for g in library.guides.values() if g.kind != "topic"]
    for fence in re.findall(r"```([\w+#]+)", text):
        for guide in languages:
            if fence.lower() in (guide.fence, guide.id, *guide.aliases):
                return guide
    # Frameworks first: "a Python FastAPI service" is about FastAPI.
    for guide in sorted(languages, key=lambda g: g.kind == "language"):
        for name in (guide.name, *guide.aliases):
            # Short names such as Go, C or JS are only trusted with their usual capitals.
            flags = re.I if len(name) > 3 else 0
            name = guide.name if name.lower() == guide.name.lower() else name
            if re.search(rf"(?<![\w+#.]){re.escape(name)}(?![\w+#])", text, flags):
                return guide
    return library.guide(default) if CODING.search(text) else None


def _text(content) -> str:
    if isinstance(content, str):
        return content
    return "\n".join(p.get("text", "") for p in content or [] if isinstance(p, dict))


ARROW = re.compile(r"\s*(?:==>|=>|==|=|➞|→|->|(?:should\s+)?returns?\b|gives\b)\s*(.+)")
WORDS = {"true": "True", "false": "False", "null": "None", "none": "None"}


def _literal(text: str) -> str | None:
    """A Python literal at the end of a line, ignoring a comment or a full stop after it."""
    text = text.strip()
    for tail in (text, text.split("#")[0].strip(), text.rstrip(". ;,")):
        tail = WORDS.get(tail, tail)
        try:
            ast.literal_eval(tail)
            return tail
        except (SyntaxError, ValueError, MemoryError, RecursionError):
            continue
    return None


def _call_at(text: str, start: int) -> str | None:
    """The complete call that starts here, found by trying each closing bracket."""
    for end in re.finditer(r"\)", text[start:]):
        call = text[start : start + end.end()]
        try:
            ast.parse(call, mode="eval")
            return call
        except (SyntaxError, ValueError, MemoryError, RecursionError):
            continue
    return None


def _calls(call: str) -> set[str] | None:
    """Functions used in a call whose arguments are literals or other such calls."""

    def names(node) -> set[str]:
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            inside = [names(a) for a in (*node.args, *(k.value for k in node.keywords))]
            return {node.func.id}.union(*inside)
        ast.literal_eval(node)
        return set()

    try:
        return names(ast.parse(call, mode="eval").body)
    except (SyntaxError, ValueError, TypeError, MemoryError, RecursionError):
        return None


def _asserts(text: str) -> str:
    """Tests from complete `assert ...` lines, such as `assert set(f(2)) == set([4])`."""
    names, kept = set(), []
    for line in text.splitlines():
        line = line.strip().strip("`")
        if not line.startswith("assert "):
            continue
        try:
            tree = ast.parse(line)
        except (SyntaxError, ValueError, MemoryError, RecursionError):
            continue
        used = {
            n.func.id
            for n in ast.walk(tree)
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
        }
        if used := {n for n in used if not hasattr(builtins, n)}:
            names |= used
            kept.append(line)
    if not kept:
        return ""
    body = "\n".join(f"def test_example_{i}():\n    {line}\n" for i, line in enumerate(kept, 1))
    return f"import math\nfrom solution import {', '.join(sorted(names))}\n\n{body}"


def examples(text: str) -> str:
    """Turn examples in a request into tests.

    Understands `>>> f(2)` followed by `4`, and `f(2) == 4` with the usual other arrows and
    words, such as `f(2) ==> 4` or `f(2) returns 4`. Lines with `assert` are used as they are.
    """
    if found := _asserts(text):
        return found
    lines, pairs = text.splitlines(), []
    for number, line in enumerate(lines):
        for start in re.finditer(r"(?<![\w.])[A-Za-z_]\w*\(", line):
            if line[: start.start()].rstrip().endswith("def"):
                break
            call = _call_at(line, start.start())
            if not call:
                continue
            rest = line[start.start() + len(call) :]
            found = ARROW.match(rest)
            wanted = found and _literal(found[1])
            if ">>>" in line and (not rest.strip() or rest.strip().startswith("#")):
                after = lines[number + 1] if number + 1 < len(lines) else ""
                wanted = _literal(after)
            if wanted:
                pairs.append((call, wanted))
                break
    defined = re.findall(r"\bdef (\w+)\(", text)
    known = [(call, wanted, _calls(call)) for call, wanted in pairs]
    known = [(c, w, {n for n in used if not hasattr(builtins, n)}) for c, w, used in known if used]
    if defined and known and not any(used & set(defined) for *_, used in known):
        # The examples call the function by another name. That is only clear if there is one.
        others = set().union(*(used for *_, used in known))
        if len(others) == 1:
            old = re.escape(others.pop())
            new = defined[-1]
            known = [(re.sub(rf"\b{old}\(", f"{new}(", c), w, {new}) for c, w, _ in known]
    tests, names = [], set()
    for call, wanted, used in known:
        if used and (not defined or used <= set(defined)):
            names |= used
            tests.append(f"def test_example_{len(tests) + 1}():\n    assert {call} == {wanted}\n")
    return (
        f"from solution import {', '.join(sorted(names))}\n\n" + "\n".join(tests) if tests else ""
    )


def notes_for(cards: list[Card], guide: Guide, library: Library) -> str:
    if not cards:
        return ""
    return NOTES.format(notes="\n".join(brief(c, guide, library) for c in cards))


class Adapter:
    def __init__(self, library: Library, settings: Settings | None = None):
        self.library = library
        self.index = Index(library)
        self.settings = settings or Settings()

    def choose(self, text: str, guide: Guide) -> list[Card]:
        s = self.settings
        found = self.index.context(text, guide.id, s.cards + len(s.skip), s.budget, s.relevant)
        return [c for c in found if c.id not in s.skip][: s.cards]

    def prepare(self, messages: list[dict]) -> tuple[list[dict], list[Card]]:
        """Add notes to the latest user message. Everything else passes through untouched.

        Clients never see the notes, so they do not pile up in a long conversation.
        """
        messages = [dict(m) for m in messages]
        place = next(
            (i for i in range(len(messages) - 1, -1, -1) if messages[i].get("role") == "user"), None
        )
        if place is None:
            return messages, []
        text = _text(messages[place].get("content"))
        guide = detect_guide(text, self.library)
        if guide is None:
            return messages, []
        cards = self.choose(text, guide)
        if notes := notes_for(cards, guide, self.library):
            content = messages[place]["content"]
            messages[place]["content"] = (
                notes + content
                if isinstance(content, str)
                else [{"type": "text", "text": notes}, *content]
            )
        last = messages[-1]
        if last.get("role") == "tool" and isinstance(last.get("content"), str):
            found = diagnose(last["content"][-4000:], guide.id)
            if found.known:
                last["content"] += f"\nHint: {found.advice}"
        return messages, cards


OPTIONS = [(0, RELEVANT), (1, RELEVANT), (2, RELEVANT), (3, RELEVANT), (2, RELEVANT * 0.6)]


def clear_gain(before: list[float], after: list[float]) -> bool:
    """Is `after` better by more than chance? Paired 95% bootstrap interval above zero."""
    gaps, rng = [b - a for a, b in zip(before, after, strict=True)], random.Random(0)
    means = sorted(statistics.fmean(rng.choices(gaps, k=len(gaps))) for _ in range(4000))
    return means[100] > 0


def tune(
    model: Model,
    tasks: list[Task],
    library: Library,
    repeats: int = 2,
    jobs: int = 1,
    log: Callable[[str], None] = print,
) -> Settings:
    """Practise on tasks with known tests and keep only what helped this model.

    The score is the share of tests passed. Tuning starts from no cards and only moves to
    another option if that is clearly better than the one it has, not just luckier.
    """
    index = Adapter(library).index
    plans: dict[tuple, dict[str, tuple[str, ...]]] = {}
    for count, relevant in OPTIONS:
        adapter = Adapter(library, Settings(cards=count, relevant=relevant))
        adapter.index = index
        plans[count, relevant] = {
            t.id: tuple(c.id for c in adapter.choose(t.question, library.guide(t.guide)))
            for t in tasks
        }
    trials = sorted({(t, ids[t]) for ids in plans.values() for t in ids})
    by_id = {t.id: t for t in tasks}
    log(f"{len(trials) * repeats} practice answers to write")

    def practise(trial: tuple[str, tuple[str, ...]]) -> tuple[float, float]:
        task, cards = by_id[trial[0]], [library.cards[c] for c in trial[1]]
        guide = library.guide(task.guide)
        content = notes_for(cards, guide, library) + task.statement()
        messages = [{"role": "user", "content": content}]
        test, shares, tokens = python_tests(guide, task.hidden), [], []
        for seed in range(repeats):
            reply = model.chat(messages, seed=seed)
            shares.append(test(task.finish(extract_code(reply.text))).share)
            tokens.append(reply.prompt_tokens + reply.completion_tokens)
        log(f"{task.id} {'+ ' + ', '.join(trial[1]) if trial[1] else 'alone'}: {shares}")
        return statistics.fmean(shares), statistics.fmean(tokens)

    with ThreadPoolExecutor(jobs) as pool:
        scores = dict(zip(trials, pool.map(practise, trials), strict=True))

    effects: dict[str, list[float]] = {}
    for (task, cards), (share, _) in scores.items():
        for card in cards if len(cards) == 1 else ():
            effects.setdefault(card, []).append(share - scores[task, ()][0])
    skip = sorted(c for c, gaps in effects.items() if statistics.fmean(gaps) <= -0.1)

    def result(option: tuple) -> tuple[float, float]:
        picked = [scores[item] for item in plans[option].items()]
        return statistics.fmean(p[0] for p in picked), statistics.fmean(p[1] for p in picked)

    table = {option: result(option) for option in OPTIONS}
    best, *others = OPTIONS
    for option in others:
        shares = [[scores[item][0] for item in plans[o].items()] for o in (best, option)]
        if clear_gain(*shares):
            best = option
    return Settings(
        model=model.model,
        cards=best[0],
        relevant=best[1],
        skip=skip,
        evidence={
            "practice_tasks": len(tasks),
            "repeats": repeats,
            "options": [
                {
                    "cards": o[0],
                    "relevant": round(o[1], 2),
                    "tests_passed": round(table[o][0], 4),
                    "tokens": round(table[o][1]),
                }
                for o in OPTIONS
            ],
            "card_effects": {c: round(statistics.fmean(g), 3) for c, g in sorted(effects.items())},
        },
    )
