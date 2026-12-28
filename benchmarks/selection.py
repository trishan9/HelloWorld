"""Does agreement choose better than luck, given the same answers?

Voting may write more answers than a simple retry, so a gain over retrying can come from the
extra answers alone. Here every answer that voting wrote is graded, and four ways to choose
from the same answers are compared:

- vote:    the answer that voting returned
- random:  a random answer among those that pass the most examples (its exact average)
- any:     a random answer among all of them (its exact average)
- best:    1 if any answer is correct, the most a perfect choice could reach

The plan was fixed before the first run: the 189 exam problems of MBPP+ with their given tests
in the question, one run for each model, at most 12 answers, no notes, strict hidden tests. The
main comparison is vote minus random, paired by problem, with a 95% bootstrap interval and a
sign-flip test, corrected by Holm's method over the models. The result is reported either way.

    uv run python benchmarks/selection.py run MODEL TASKS OUT [--url URL] [--jobs 6] [--first N]
    uv run python benchmarks/selection.py report FILE...
"""

import argparse
import datetime
import json
import random
import statistics
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from helloworld import __version__, bench
from helloworld.cards import Library
from helloworld.checks import python_tests
from helloworld.loop import build_messages
from helloworld.models import OLLAMA, Ollama
from helloworld.vote import MOST, agree


def one(model, task, library) -> dict:
    guide = library.guide(task.guide)
    statement = task.statement()

    def on_file(tests):
        check = python_tests(guide, tests, getattr(task, "seconds", 15))
        return lambda code: check(task.finish(code))

    outcome = agree(
        model,
        build_messages(statement, guide),
        statement,
        guide,
        on_file(task.visible),
        task.visible,
        task.finish,
        most=MOST,
    )
    hidden, verdicts = on_file(task.hidden), {}
    for a in outcome.attempts:
        if a.code not in verdicts:
            verdicts[a.code] = hidden(a.code).passed
    chosen = next(i for i, a in enumerate(outcome.attempts) if a is outcome.chosen)
    return {
        "kind": "result",
        "task": task.id,
        "chosen": chosen,
        "agreement": outcome.agreement,
        "probes": outcome.probes,
        "answers": [
            {
                "code": a.code,
                "examples": bool(a.passed),
                "share": a.share,
                "passed": verdicts[a.code],
            }
            for a in outcome.attempts
        ],
    }


def run(args) -> None:
    library = Library()
    tasks = bench.halves(bench.load_tasks(Path(args.tasks), True))[1][: args.first]
    model, out = Ollama(args.model, args.url), Path(args.out)
    if not out.exists():
        config = {
            "kind": "config",
            "model": model.info(),
            "harness": __version__,
            "most": MOST,
            "jobs": args.jobs,
            "started": datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds"),
        }
        out.write_text(json.dumps(config) + "\n", encoding="utf-8")
    done = {r.get("task") for r in bench.read(out)}
    todo = [t for t in tasks if t.id not in done]
    print(f"{len(todo)} of {len(tasks)} problems to go", flush=True)
    with ThreadPoolExecutor(args.jobs) as pool:
        for number, future in enumerate(
            as_completed([pool.submit(one, model, t, library) for t in todo]), 1
        ):
            row = future.result()
            with out.open("a", encoding="utf-8") as f:
                f.write(json.dumps(row) + "\n")
            print(f"[{number}/{len(todo)}] {row['task']}", flush=True)


def choices(row: dict) -> dict[str, float]:
    answers = row["answers"]
    top = max((a["examples"], a["share"]) for a in answers)
    able = [a["passed"] for a in answers if (a["examples"], a["share"]) == top]
    everyone = [a["passed"] for a in answers]
    return {
        "first": float(everyone[0]),
        "any": statistics.fmean(everyone),
        "random": statistics.fmean(able),
        "vote": float(answers[row["chosen"]]["passed"]),
        "best": float(any(everyone)),
    }


def compare(rows: list[dict], a: str, b: str, draws: int = 10000) -> dict:
    gaps = [choices(r)[b] - choices(r)[a] for r in rows]
    dice, mean = random.Random(1), statistics.fmean(gaps)
    means = sorted(statistics.fmean(dice.choices(gaps, k=len(gaps))) for _ in range(draws))
    moved = [g for g in gaps if g]
    extreme = sum(
        abs(sum(g if dice.random() < 0.5 else -g for g in moved)) >= abs(sum(moved)) - 1e-9
        for _ in range(draws)
    )
    return {
        "mean": mean,
        "low": means[int(draws * 0.025)],
        "high": means[int(draws * 0.975) - 1],
        "p": (extreme + 1) / (draws + 1),
    }


def report(files: list[str]) -> None:
    for file in files:
        rows = [r for r in bench.read(Path(file)) if r["kind"] == "result"]
        scores = [choices(r) for r in rows]
        shown = "  ".join(f"{k} {statistics.fmean(s[k] for s in scores):.1%}" for k in scores[0])
        gap = compare(rows, "random", "vote")
        print(f"{Path(file).stem} ({len(rows)} problems)\n  {shown}")
        print(
            f"  vote - random {gap['mean']:+.1%} ({gap['low']:+.1%} to {gap['high']:+.1%}), "
            f"p = {gap['p']:.4f} before correction"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    actions = parser.add_subparsers(dest="action", required=True)
    r = actions.add_parser("run")
    r.add_argument("model")
    r.add_argument("tasks")
    r.add_argument("out")
    r.add_argument("--url", default=OLLAMA)
    r.add_argument("--jobs", type=int, default=6)
    r.add_argument("--first", type=int)
    actions.add_parser("report").add_argument("files", nargs="+")
    args = parser.parse_args()
    run(args) if args.action == "run" else report(args.files)
