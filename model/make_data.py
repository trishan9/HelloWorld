"""Teach a small model what HelloWorld's voting knows.

1. The base model invents small Python exercises about the topics below.
2. HelloWorld answers each one several times, runs the answers and keeps the one they agree on.
3. Exercises where the answers disagree are thrown away. So are exercises close to a benchmark.

The model learns from its own best answers. No other model writes any of the data.
uv run python model/make_data.py --model qwen2.5-coder:1.5b --count 700
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from helloworld import public, vote
from helloworld.cards import Library
from helloworld.loop import build_messages
from helloworld.models import connect

HERE = Path(__file__).parent
THINGS = """lists of numbers|strings|dictionaries|nested lists|matrices|tuples|sets|dates as text|
times of day|money amounts|words in a sentence|file paths|coordinates|intervals|binary numbers|
prime numbers|digits of a number|temperatures|test scores|shopping carts|version numbers|
email addresses|log lines|CSV rows|playing cards|chess squares|graph edges|binary trees as lists|
inventories|bookings|polynomials|fractions|Roman numerals|time zones offsets|game boards|
sensor readings|bank transfers|student records|seating plans|parentheses|URLs|colours as hex|
sorted lists|linked records|tournament results|bus timetables|recipes|passwords|IP addresses|
word counts|text with punctuation|bit masks|sequences of moves|priorities|rotations|percentages"""
ACTIONS = """group|merge|validate|convert|compare|count|find the longest run in|find duplicates in|
sort by two rules|find the smallest difference in|compress|expand|parse|format|filter|summarise|
find missing items in|rotate|split into parts|check a property of|compute a running value over|
find the best pair in|remove items from|find the most common item in|find the shortest path through|
simulate|score|rank|normalise|search in"""
INVENT = """Invent one Python programming exercise: {action} {thing}. It must have one function \
with clear inputs and exactly one correct result for every input. Reply with only one code \
block that holds the function's def line with type hints and a docstring. The docstring says \
exactly what to return, including for empty input. Do not write the solution."""
STYLES = [
    "Complete this Python function.\n\n```python\n{spec}\n```",
    "Write a Python function that does the following. Reply with the complete code.\n\n{spec}",
    "{words}\n\nThe function must be called `{name}`.",
    "Please provide a self-contained Python script that solves the following problem in a "
    "markdown code block:\n```\n{spec}\n```",
]


def grams(text: str, size: int = 8) -> set[str]:
    words = re.findall(r"\w+", text.lower())
    return {" ".join(words[i : i + size]) for i in range(len(words) - size + 1)}


def benchmark_text() -> tuple[set[str], set[str]]:
    """Word sequences and function names of the public exams, so we never train on them."""
    seen, names = set(), set()
    paths = sorted((HERE.parent / ".cache").glob("*/*.jsonl.gz"))
    if not paths:
        raise SystemExit("Download the benchmarks first (docs/benchmark.md); we must avoid them")
    for path in paths:
        for task in public.load(path):
            seen |= grams(task.statement()) | grams(task.reference)
            names |= set(re.findall(r"def (\w+)\(", task.reference)) - {"solution"}
    return seen, names


def parse(text: str) -> tuple[str, str, str] | None:
    """The function's name, its def line with docstring, and the docstring alone."""
    found = re.search(r'(def (\w+)\(.*?\).*?:\s*\n\s+)("""(.+?)""")', text, re.S)
    if not found or len(found[4]) < 40 or len(found[0]) > 1500:
        return None
    return found[2], found[0], " ".join(found[4].split())


def main() -> None:
    args = argparse.ArgumentParser()
    args.add_argument("--model", required=True)
    args.add_argument("--count", type=int, default=700)
    args.add_argument("--out", type=Path, default=HERE / "data")
    args.add_argument("-j", "--jobs", type=int, default=4)
    args = args.parse_args()
    model, guide = connect(args.model), Library().guide("python")
    seen, taken = benchmark_text()
    things = [t.strip() for t in THINGS.replace("\n", "").split("|")]
    actions = [a.strip() for a in ACTIONS.replace("\n", "").split("|")]
    pairs = [(a, t) for a in actions for t in things]
    random.Random(7).shuffle(pairs)
    args.out.mkdir(parents=True, exist_ok=True)
    path = args.out / "voted.jsonl"
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    done = {json.loads(line)["number"] for line in lines}
    started = time.time()

    def make(number: int) -> str:
        action, thing = pairs[number]
        ask = [{"role": "user", "content": INVENT.format(action=action, thing=thing)}]
        spec = parse(model.chat(ask, seed=number, temperature=0.9).text)
        row = {"number": number, "topic": f"{action} {thing}"}
        if not spec:
            return save(row | {"dropped": "no clear exercise"})
        name, code, words = spec
        if name in taken or grams(code) & seen:
            return save(row | {"dropped": "too close to a benchmark"})
        row |= {"name": name, "spec": code}
        made = vote.agree(model, build_messages(code, guide), code, guide, None, "", seed=number)
        distinct = len(set(vote.functions(code)))
        if not distinct or made.agreement is None or made.probes < 5:
            return save(row | {"dropped": "nothing to compare"})
        if made.agreement <= 0.5 or f"def {name}(" not in made.code:
            return save(row | {"dropped": "answers disagree", "agreement": made.agreement})
        if grams(made.code) & seen:
            return save(row | {"dropped": "too close to a benchmark"})
        style = STYLES[number % len(STYLES)].format(spec=code, words=words, name=name)
        answer = f"```python\n{public.tidy(made.code).strip()}\n```"
        return save(row | {"agreement": made.agreement, "prompt": style, "answer": answer})

    def save(row: dict) -> str:
        with path.open("a", encoding="utf-8") as file:
            file.write(json.dumps(row, ensure_ascii=False) + "\n")
        return row.get("dropped", "kept")

    todo = [n for n in range(min(args.count, len(pairs))) if n not in done]
    with ThreadPoolExecutor(args.jobs) as pool:
        for i, what in enumerate(pool.map(make, todo), 1):
            if i % 20 == 0:
                print(f"{i}/{len(todo)} last: {what}, {time.time() - started:.0f}s", flush=True)

    rows = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()]
    kept, answers = [], set()
    for row in sorted((r for r in rows if "answer" in r), key=lambda r: r["number"]):
        if row["answer"] not in answers:
            answers.add(row["answer"])
            kept.append(row)
    kept.sort(key=lambda r: hashlib.sha256(r["spec"].encode()).hexdigest())
    cut = max(10, len(kept) // 12)
    for name, part in (("valid", kept[:cut]), ("train", kept[cut:])):
        with (args.out / f"{name}.jsonl").open("w", encoding="utf-8") as file:
            for r in part:
                talk = [
                    {"role": "user", "content": r["prompt"]},
                    {"role": "assistant", "content": r["answer"]},
                ]
                file.write(json.dumps({"messages": talk}, ensure_ascii=False) + "\n")
    print(f"{len(rows)} exercises, {len(kept)} kept, {cut} of them for validation")


if __name__ == "__main__":
    main()
