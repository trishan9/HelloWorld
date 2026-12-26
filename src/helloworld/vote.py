"""Ask a small model several times, run every answer, and keep the one most answers agree with.

A wrong program is usually wrong in its own way, while correct programs behave the same.
So the answers are run on many inputs and compared by what they return. No model judges
another one, and the hidden tests are never seen. The idea is known as execution-based
voting (Shi et al., 2022; Chen et al., 2022).
"""

from __future__ import annotations

import ast
import builtins
import json
import random
import re
import secrets
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import sandbox
from .cards import Guide
from .checks import Checker
from .loop import Attempt, Outcome, with_error
from .models import Model, extract_code

PROBER = Path(__file__).with_name("_probe.py")
FIRST = 4  # answers before the first vote
MOST = 12  # answers when the first ones disagree
WARM = 0.8  # different answers need some randomness
PROBES = 90
SETTLED = 0.97  # agreement at which more answers are not worth their tokens
SHORT = "{task}\n\nLeave out the docstring, comments, examples and tests."
THINK = """{task}

First go through the rules and one example in a few short sentences. Then write the complete \
code in one code block, without docstring, comments or tests."""

ASK = """{task}

Do not solve this. Write 12 different calls that would test a solution well: normal values, \
the smallest and empty values, negative values, repeats and large values. Use only literal \
arguments that the task allows. Reply with one call per line and nothing else, like this:
{example}"""


def calls_in(text: str, names: set[str]) -> list[str]:
    """Calls to the given functions with literal arguments, in order, without repeats."""
    found = []
    for line in text.splitlines():
        line = re.sub(r"^\s*(?:[-*]|\d+[.)]|>>>|assert)\s*", "", line).strip().strip("`")
        try:
            nodes = list(ast.walk(ast.parse(line)))
        except (SyntaxError, ValueError, RecursionError, MemoryError):
            continue
        for node in nodes:
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id in names
            ):
                try:
                    for value in (*node.args, *(k.value for k in node.keywords)):
                        ast.literal_eval(value)
                except (ValueError, TypeError, RecursionError):
                    continue
                call = ast.unparse(node)
                if call not in found and len(call) < 600:
                    found.append(call)
    return found


def variations(call: str) -> list[str]:
    """Small changes to an example call that keep the type of every argument."""
    tree = ast.parse(call, mode="eval").body
    values = [ast.literal_eval(a) for a in tree.args]
    out = []
    for place, value in enumerate(values):
        for new in _near(value):
            changed = [*values[:place], new, *values[place + 1 :]]
            out.append(f"{tree.func.id}({', '.join(map(repr, changed))})")
    return out


def _near(value) -> list:
    if isinstance(value, bool):
        return [not value]
    if isinstance(value, int):
        return [value + 1, value - 1, value * 2] if value > 1 else [value + 1, value + 2]
    if isinstance(value, float):
        return [value + 0.5, value * 2]
    if isinstance(value, (str, list, tuple)) and len(value) > 1:
        return [value[::-1], value[1:], value[:-1], value + value[:1]]
    return []


def signature(task: str, name: str) -> list[str]:
    """The type hint of each argument the request's `def` line names, or "" without a hint."""
    for line in re.findall(rf"^\s*(def {re.escape(name)}\(.*\).*:)\s*$", task, re.M):
        try:
            args = ast.parse(f"{line} pass").body[0].args.args
        except (SyntaxError, AttributeError):
            continue
        return [ast.unparse(a.annotation) if a.annotation else "" for a in args]
    return []


def mentioned(task: str) -> list:
    """Example values written in the text, such as `arr = [2, 1]` or `f("ab") -> 2`."""
    values = []
    for text in re.findall(r"\[[^\[\]\n]*\]|\"[^\"\n]*\"|'[^'\n]*'|-?\b\d+(?:\.\d+)?\b", task):
        try:
            value = ast.literal_eval(text)
        except (SyntaxError, ValueError):
            continue
        if value not in values:
            values.append(value)
    return values[:12]


PLAIN = {
    "int": [0, 1, 2, 3, 5, 10, 17, -1],
    "float": [0.0, 1.0, 2.5, -1.5, 3.14],
    "str": ["", "a", "abc", "Hello World", "aabb", "racecar", "a1 b2"],
    "bool": [True, False],
    "list": [[], [1], [3, 1, 2], [1, 1, 2, 2], [5, 4, 3, 2, 1], [-1, 0, 1], [2, 4, 7, 8]],
    "dict": [{}, {"a": 1}, {"a": 1, "b": 2}],
}


def _kind(value) -> str:
    inner = _kind(value[0]) if isinstance(value, (list, tuple)) and value else ""
    return f"{type(value).__name__}[{inner}]" if inner else type(value).__name__


def _pool(hint: str) -> list:
    hint = hint.lower().replace("typing.", "")
    if "list[str" in hint:
        return [[], ["a"], ["b", "a", "b"], ["abc", "de", ""], ["Hi", "hi"]]
    return next(
        (PLAIN[k] for k in ("list", "dict", "str", "float", "int", "bool") if k in hint), []
    )


def mixtures(name: str, task: str, known: list[str], seed: int, count: int = 45) -> list[str]:
    """More calls: values already seen for each argument, combined in new ways.

    Two arguments of the same kind also get equal values, because ties are where programs
    differ. Without any known call, values come from the text and the type hints.
    """
    rows = [[ast.literal_eval(a) for a in ast.parse(c, mode="eval").body.args] for c in known]
    size = Counter(map(len, rows)).most_common(1)[0][0] if rows else 0
    hints = signature(task, name)
    size = size or len(hints)
    if not size:
        return []
    pools = []
    for place in range(size):
        pool = [row[place] for row in rows if len(row) == size]
        kinds = {_kind(v) for v in pool} or {
            _kind(v) for v in _pool("".join(hints[place : place + 1]))
        }
        pool += [v for v in mentioned(task) if _kind(v) in kinds]
        if not rows:
            pool += _pool("".join(hints[place : place + 1]))
        if not pool:  # no hint and no call: trust the values the text shows, lists first
            shown = mentioned(task)
            pool = [v for v in shown if isinstance(v, list) and v] or shown
        if not pool:
            return []
        pools.append(pool)
    dice = random.Random(f"{seed}/{name}")
    found: list[str] = []
    for turn in range(count * 4):
        values = [dice.choice(pool) for pool in pools]
        for i in range(1, size):
            if _kind(values[i]) == _kind(values[0]) and turn % 3 == 0:
                same = values[0]
                values[i] = same[::-1] if isinstance(same, (list, str)) and turn % 2 else same
        near = _near(values[0]) if turn % 2 and size == 1 else []
        call = (
            f"{name}({', '.join(map(repr, [dice.choice(near), *values[1:]] if near else values))})"
        )
        if call not in found and call not in known:
            found.append(call)
        if len(found) == count:
            break
    return found


def functions(task: str) -> list[str]:
    """The function a request asks for, if it can be recognised."""
    found = re.findall(r"^\s*(?:async )?def (\w+)\(", task, re.M)
    return (found or re.findall(r"\bfunction\s+`?(\w+)\(", task))[-1:]


def write_probes(model: Model, task: str, examples: str, seed: int) -> tuple[list[str], list]:
    """Inputs to compare answers on: from the examples, changed examples, and the model."""
    names = {n for n in re.findall(r"\b(\w+)\(", examples) if not n.startswith("test_example_")}
    names = {n for n in names if not hasattr(builtins, n)} or set(functions(task))
    if not names:
        return [], []
    known = calls_in("\n".join(re.findall(r"assert (.+)", examples)), names)
    shown = "\n".join(known[:2]) or f"{next(iter(names))}(...)"
    question = [{"role": "user", "content": ASK.format(task=task, example=shown)}]
    reply = model.chat(question, seed=seed * 1000 + 900)
    asked = calls_in(reply.text, names)
    near = [v for call in known for v in variations(call)]
    calls = list(dict.fromkeys([*known, *asked, *near[:30]]))
    main = (functions(task) or sorted(names))[0]
    more = mixtures(main, task, [c for c in calls if c.startswith(f"{main}(")], seed)
    return list(dict.fromkeys([*calls, *more]))[:PROBES], [reply]


def behaviour(guide: Guide, codes: list[str], probes: list[str]) -> list[list[str]]:
    """What each program returns for each probe."""
    token = secrets.token_hex(12)
    files = {f"c{i}/solution.py": code for i, code in enumerate(codes)}
    files |= {"_probe.py": PROBER.read_text(encoding="utf-8"), "probes.json": json.dumps(probes)}
    # Four run at a time, and each may use up to 6 seconds.
    limit = 45 + 2 * len(codes)
    result = sandbox.run(guide, files, f"python -B _probe.py {token} probes.json", limit)
    line = next((x for x in result.stdout.splitlines() if x.startswith(token)), None)
    try:
        table = json.loads(line.removeprefix(token)) if line else None
    except ValueError:  # cut off at the sandbox's output limit
        table = None
        if len(probes) > 8:
            return behaviour(guide, codes, probes[: len(probes) // 2])
    if not table:
        return [["no answer"]] * len(codes)
    return [[table["seen"][i] for i in row] for row in table["rows"]]


def support(rows: list[list[str]]) -> list[float]:
    """For each program, the average share of programs that return the same as it does."""
    counts = [Counter(column) for column in zip(*rows, strict=True)]
    size = len(rows)
    return [
        sum(
            c[got] / size if not got.startswith("no answer") else 0
            for c, got in zip(counts, row, strict=True)
        )
        / len(row)
        for row in rows
    ]


def agree(
    model: Model,
    messages: list[dict],
    task: str,
    guide: Guide,
    check: Checker | None,
    examples: str,
    finish=lambda code: code,
    seed: int = 0,
    first: Attempt | None = None,
    jobs: int = 4,
    most: int = MOST,
) -> Outcome:
    """Answer several times and choose by checks first, then by agreement.

    Stops after `FIRST` answers if they already behave the same, so easy tasks stay cheap.
    Goes beyond `MOST` only while no answer passes the examples.
    """
    outcome = Outcome()
    rounds = [min(FIRST, most)]
    while rounds[-1] < most:
        rounds.append(min(most, max(MOST, 2 * rounds[-1])))

    def styled(style: str) -> list[dict]:
        last = messages[-1]
        if not isinstance(last["content"], str):
            return messages
        return [*messages[:-1], {**last, "content": style.format(task=last["content"])}]

    short, thinking = styled(SHORT), styled(THINK)

    def attempt(number: int) -> Attempt:
        if first and number == 0:
            made = Attempt(first.code, first.reply)
        else:
            # Every other answer reasons first, so the answers do not all share one mistake.
            asked = messages if number == 0 else thinking if number % 2 else short
            if broken and number % 2 == 0:
                # Each repair starts from another failed answer, so they do not all get stuck alike.
                asked = with_error(messages, broken[number // 2 % len(broken)])
            reply = model.chat(
                asked, seed=seed * 1000 + 100 + number, temperature=WARM if number else None
            )
            made = Attempt(extract_code(reply.text), reply)
        if check:
            result = check(made.code)
            made.passed, made.feedback, made.share = result.passed, result.feedback, result.share
        return made

    probes: list[str] = []
    broken: list[Attempt] = []  # the closest answers, while none passes the examples
    with ThreadPoolExecutor(jobs) as pool:
        for start, stop in zip([0, *rounds], rounds, strict=False):
            outcome.attempts += pool.map(attempt, range(start, stop))
            top = max((bool(a.passed), a.share) for a in outcome.attempts)
            able = [a for a in outcome.attempts if (bool(a.passed), a.share) == top]
            broken = [a for a in able if a.feedback] if check and not top[0] else []
            # Past this point only a question whose examples still fail is worth more answers.
            enough = stop >= MOST and not broken
            if start == 0:
                probes, outcome.extra = write_probes(model, task, examples, seed)
            outcome.probes = len(probes)
            if not probes:
                outcome.chosen = able[0]
                if enough or (check and top[0]):
                    break
                continue
            scores = support(behaviour(guide, [finish(a.code) for a in able], probes))
            best = max(range(len(able)), key=lambda i: scores[i])
            outcome.chosen, outcome.agreement = able[best], scores[best]
            if len(able) >= 3 and (top[0] or check is None) and min(scores) >= SETTLED:
                break
            if enough:
                break
    return outcome
