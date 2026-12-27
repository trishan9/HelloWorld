"""Measure whether HelloWorld helps a model, and which part of it does the helping."""

from __future__ import annotations

import datetime
import hashlib
import json
import random
import statistics
import subprocess
from collections.abc import Callable, Iterator
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict, dataclass
from functools import cached_property
from pathlib import Path

import yaml

from . import __version__, public
from .adapter import Adapter, Settings
from .cards import Library
from .checks import Check, Checker, python_tests
from .loop import build_messages, solve
from .models import Model
from .vote import MOST, agree

CONDITIONS = {
    "baseline": "The task alone",
    "knowledge": "+ cards chosen by the adapter",
    "retry": "cards + up to 3 fresh tries, errors not shown",
    "full": "cards + up to 3 repairs, errors shown",
    "vote": "cards + 4 to 12 answers or more, chosen by running them and comparing",
}
MAX_ATTEMPTS = 4


@dataclass(frozen=True)
class Task:
    id: str
    title: str
    split: str
    level: int
    guide: str
    prompt: str
    folder: Path

    def _read(self, name: str) -> str:
        return (self.folder / name).read_text(encoding="utf-8")

    @property
    def source(self) -> Path:
        return self.folder.parent

    @cached_property
    def visible(self) -> str:
        return self._read("visible_test.py")

    @cached_property
    def hidden(self) -> str:
        return self._read("hidden_test.py")

    @cached_property
    def reference(self) -> str:
        return self._read("reference.py")

    @property
    def question(self) -> str:
        """The text used to choose cards."""
        return f"{self.title}\n{self.prompt}"

    def finish(self, code: str) -> str:
        """Turn a model's answer into the file that is tested."""
        return code

    def statement(self) -> str:
        """What the model sees. Hidden tests are never part of it."""
        return (
            f"{self.prompt.strip()}\n\nWrite the complete contents of `solution.py` for "
            f"Python 3.14, standard library only. These examples show how it is used. "
            f"Do not include tests in your answer.\n\n```python\n{self.visible.strip()}\n```\n"
        )


def load_tasks(root: Path, given: bool = False) -> list[Task]:
    if root.is_file():
        return public.load(root, given)
    tasks = []
    for config in sorted(root.glob("*/task.yaml")):
        data = yaml.safe_load(config.read_text(encoding="utf-8"))
        tasks.append(Task(id=config.parent.name, folder=config.parent, **data))
    if not tasks:
        raise FileNotFoundError(f"No tasks in {root}")
    return tasks


def halves(tasks: list[Task]) -> tuple[list[Task], list[Task]]:
    """Split tasks into practice and exam halves, evenly per split, the same way every time."""
    ordered = sorted(tasks, key=lambda t: (t.split, hashlib.sha256(t.id.encode()).hexdigest()))
    return ordered[::2], ordered[1::2]


def _code_lines(code: str) -> set[str]:
    lines = {" ".join(line.split()) for line in code.splitlines()}
    return {x for x in lines if len(x) > 15 and not x.startswith(("import ", "from ", "#"))}


def leaks(task: Task, library: Library) -> list[str]:
    """Cards that share real code with a task's reference answer."""
    answer = _code_lines(task.reference)
    return [c.id for c in library.cards.values() if len(answer & _code_lines(c.example)) >= 2]


def validate(tasks: list[Task], library: Library, jobs: int = 3) -> Iterator[tuple[Task, str]]:
    """Yield (task, problem); an empty problem means the task is sound."""

    def examine(task: Task) -> tuple[Task, str]:
        guide = library.guide(task.guide)
        if found := leaks(task, library):
            return task, f"answer overlaps with cards: {', '.join(found)}"
        for name in ("visible", "hidden"):
            if not getattr(task, name):
                continue
            result = python_tests(guide, getattr(task, name))(task.reference)
            if not result.passed:
                return task, f"reference fails the {name} tests:\n{result.feedback}"
        if python_tests(guide, task.hidden)("").passed:
            return task, "hidden tests pass with an empty solution"
        return task, ""

    with ThreadPoolExecutor(jobs) as pool:
        yield from pool.map(examine, tasks)


def _fingerprint(root: Path) -> str:
    digest = hashlib.sha256()
    if root.is_file():
        return hashlib.sha256(root.read_bytes()).hexdigest()[:16]
    for path in sorted(p for p in root.rglob("*") if p.suffix in (".md", ".yaml", ".py")):
        digest.update(path.relative_to(root).as_posix().encode() + path.read_bytes())
    return digest.hexdigest()[:16]


def _image_id(image: str) -> str:
    done = subprocess.run(
        ["docker", "image", "inspect", "-f", "{{.Id}}", image], capture_output=True, text=True
    )
    return done.stdout.strip()


def run(
    model: Model,
    tasks: list[Task],
    library: Library,
    out: Path,
    repeats: int = 3,
    jobs: int = 1,
    settings: Settings | None = None,
    log: Callable[[str], None] = print,
    tries: int = MOST,
    only: tuple[str, ...] = (),
) -> None:
    """Append one JSON line per result. Running again resumes where it stopped.

    With jobs > 1 the model server must accept parallel requests. Pass rates stay
    comparable; seconds per task do not, so the report says so. `only` names the conditions
    to measure, for long exams where each condition costs hours.
    """
    adapter = Adapter(library, settings)
    config = {
        "kind": "config",
        "model": model.info(),
        "tasks": _fingerprint(tasks[0].source),
        "adapter": asdict(adapter.settings),
        "knowledge": _fingerprint(library.root),
        "sandbox": _image_id(library.guide("python").image),
        "repeats": repeats,
        "jobs": jobs,
        "harness": __version__,
        "max_attempts": MAX_ATTEMPTS,
        "tries": tries,
        "conditions": list(only) or list(CONDITIONS),
        "started": datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds"),
    }
    done: set[tuple] = set()
    if out.exists():
        rows = read(out)
        for key in ("model", "tasks", "knowledge", "adapter"):
            if rows[0][key] != config[key]:
                raise ValueError(f"{out} was started with a different {key}; use a new file")
        done = {(r["task"], r["repeat"]) for r in rows[1:]}
    else:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(config) + "\n", encoding="utf-8")
    todo = [(r, t) for r in range(repeats) for t in tasks if (t.id, r) not in done]
    log(f"{len(todo)} of {len(tasks) * repeats} task runs to go")
    with ThreadPoolExecutor(jobs) as pool:
        futures = {
            pool.submit(_run_task, model, t, adapter, r, tries, only): (t, r) for r, t in todo
        }
        try:
            for number, future in enumerate(as_completed(futures), 1):
                task, repeat = futures[future]
                results = future.result()
                with out.open("a", encoding="utf-8") as f:
                    f.write("".join(json.dumps(r) + "\n" for r in results))
                marks = " ".join(f"{r['condition']}={'✓' if r['passed'] else '✗'}" for r in results)
                log(f"[{number}/{len(todo)}] {task.id} #{repeat + 1}: {marks}")
        except BaseException:
            pool.shutdown(wait=False, cancel_futures=True)
            raise


def _run_task(
    model: Model,
    task: Task,
    adapter: Adapter,
    repeat: int,
    tries: int = MOST,
    only: tuple[str, ...] = (),
) -> list[dict]:
    wanted = only or tuple(CONDITIONS)
    guide = adapter.library.guide(task.guide)
    statement = task.statement()
    cards = adapter.choose(task.question, guide)
    alone = build_messages(statement, guide)
    noted = build_messages(statement, guide, adapter.library, cards)

    def on_file(tests: str) -> Checker:
        check = python_tests(guide, tests, getattr(task, "seconds", 15))
        return lambda code: check(task.finish(code))

    hidden = on_file(task.hidden)
    baseline = solve(model, alone, seed=repeat)
    # Without matching cards the request is identical, so the answer is reused.
    knowledge = solve(model, noted, seed=repeat) if cards else baseline
    outcomes = {"baseline": baseline, "knowledge": knowledge}
    # Retry and repair continue from the same first answer, so they differ only in feedback.
    for name, feedback in (("retry", False), ("full", True)):
        if name not in wanted:
            continue
        outcomes[name] = (
            solve(
                model,
                noted,
                on_file(task.visible),
                MAX_ATTEMPTS,
                feedback,
                seed=repeat,
                first=knowledge.attempts[0],
            )
            if task.visible
            else knowledge
        )
    if "vote" in wanted:
        outcomes["vote"] = agree(
            model,
            noted,
            statement,
            guide,
            on_file(task.visible) if task.visible else None,
            task.visible,
            task.finish,
            seed=repeat,
            first=knowledge.attempts[0],
            most=tries,
        )
    outcomes = {name: outcomes[name] for name in CONDITIONS if name in wanted}
    verdicts: dict[str, Check] = {}
    given: dict[str, bool] = {}
    for outcome in outcomes.values():
        if outcome.code not in verdicts:
            verdicts[outcome.code] = hidden(outcome.code)
            # The easier of two scores: the tests in the question, or the original benchmark.
            if easier := getattr(task, "official", task.visible):
                given[outcome.code] = bool(on_file(easier)(outcome.code).passed)
    return [
        {
            "kind": "result",
            "task": task.id,
            "split": task.split,
            "repeat": repeat,
            "condition": name,
            "passed": verdicts[outcome.code].passed,
            "share": round(verdicts[outcome.code].share, 4),
            "visible_passed": outcome.passed,
            "given": given.get(outcome.code, False),
            "attempts": len(outcome.attempts),
            "prompt_tokens": sum(r.prompt_tokens for r in outcome.replies),
            "completion_tokens": sum(r.completion_tokens for r in outcome.replies),
            "seconds": round(sum(r.seconds for r in outcome.replies), 2),
            "cards": [c.id for c in cards] if name != "baseline" else [],
            "feedback": [a.feedback for a in outcome.attempts if a.feedback],
            "code": outcome.code,
        }
        for name, outcome in outcomes.items()
    ]


def read(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def _by_task(rows: list[dict], condition: str, metric: str) -> dict[str, float]:
    scores: dict[str, list[float]] = {}
    for r in rows:
        if r["condition"] == condition:
            scores.setdefault(r["task"], []).append(float(r[metric]))
    return {task: statistics.mean(passes) for task, passes in scores.items()}


def difference(
    rows: list[dict], a: str, b: str, metric: str = "passed", draws: int = 5000
) -> tuple[float, float, float]:
    """Mean of b minus a with a 95% interval, resampling whole tasks."""
    left, right = _by_task(rows, a, metric), _by_task(rows, b, metric)
    gaps = [right[t] - left[t] for t in sorted(left)]
    rng = random.Random(0)
    means = sorted(statistics.fmean(rng.choices(gaps, k=len(gaps))) for _ in range(draws))
    return statistics.fmean(gaps), means[int(draws * 0.025)], means[int(draws * 0.975)]


METRICS = ("passed", "share")
COMPARISONS = [
    ("baseline", "vote", "Voting vs. the model alone"),
    ("retry", "vote", "Voting vs. simple new tries"),
    ("baseline", "retry", "HelloWorld as it ships vs. the model alone"),
    ("baseline", "full", "The same, but with errors shown"),
    ("baseline", "knowledge", "Knowledge cards"),
    ("knowledge", "retry", "Extra tries, no error shown"),
    ("retry", "full", "Seeing the error, same number of tries"),
]


def summarize(rows: list[dict]) -> dict:
    config, results = rows[0], rows[1:]
    summary: dict = {"config": config, "splits": {}}
    splits = sorted({r["split"] for r in results})
    for split in ("all", *splits) if len(splits) > 1 else splits:
        part = [r for r in results if split in ("all", r["split"])]
        table = {}
        for name in CONDITIONS:
            mine = [r for r in part if r["condition"] == name]
            if not mine:  # measured before this condition existed
                continue
            tokens = sum(r["prompt_tokens"] + r["completion_tokens"] for r in mine)
            passed = sum(r["passed"] for r in mine)
            table[name] = {
                "runs": len(mine),
                "passed": passed,
                "pass_rate": round(passed / len(mine), 4),
                "given_rate": round(statistics.fmean(r.get("given", 0) for r in mine), 4),
                "test_share": round(statistics.fmean(r["share"] for r in mine), 4),
                "mean_tokens": round(tokens / len(mine)),
                "mean_seconds": round(statistics.fmean(r["seconds"] for r in mine), 1),
                "passes_per_10k_tokens": round(10_000 * passed / tokens, 2) if tokens else None,
            }
        summary["splits"][split] = {
            "tasks": len({r["task"] for r in part}),
            "conditions": table,
            "comparisons": [
                {
                    "from": a,
                    "to": b,
                    "what": what,
                    **{
                        m: [round(x, 4) for x in difference(part, a, b, m)]
                        for m in (*METRICS, *(["given"] if "given" in part[0] else []))
                    },
                }
                for a, b, what in COMPARISONS
                if a in table and b in table
            ],
        }
    return summary


def compare(before: list[dict], after: list[dict]) -> str:
    """What a change did, on the tasks that both runs finished."""
    lines = [
        "| Condition | Tasks | Before | After | Change (95% interval) | Tokens per task |",
        "|---|---|---|---|---|---|",
    ]
    for name in CONDITIONS:
        old, new = ([r for r in rows[1:] if r["condition"] == name] for rows in (before, after))
        shared = {r["task"] for r in old} & {r["task"] for r in new}
        if not shared:
            continue
        old, new = ([r | {"condition": c} for r in rows if r["task"] in shared]
                    for c, rows in (("before", old), ("after", new)))  # fmt: skip
        change, low, high = difference(old + new, "before", "after")
        rates = [
            statistics.mean(_by_task(old + new, c, "passed").values()) for c in ("before", "after")
        ]
        cost = [
            statistics.fmean(r["prompt_tokens"] + r["completion_tokens"] for r in rows)
            for rows in (old, new)
        ]
        verdict = "" if low > 0 or high < 0 else ", could be luck"
        lines.append(
            f"| {name} | {len(shared)} | {rates[0]:.0%} | {rates[1]:.0%} "
            f"| {100 * change:+.1f} points ({100 * low:+.1f} to {100 * high:+.1f}){verdict} "
            f"| {cost[0]:,.0f} → {cost[1]:,.0f} |"
        )
    if len(lines) == 2:
        raise ValueError(
            "The two files share no task and condition, so there is nothing to compare"
        )
    return "\n".join(lines)


def _change(points: list[float]) -> str:
    """Percentage points with their 95% interval; bold when the interval excludes zero."""
    mid, low, high = (100 * x for x in points)
    text = f"{mid:+.0f} ({low:+.0f} to {high:+.0f})"
    return f"**{text}**" if low > 0 or high < 0 else text


def to_markdown(summary: dict) -> str:
    model = summary["config"]["model"]
    details = ", ".join(str(model[k]) for k in ("parameters", "quantization") if model.get(k))
    out = [f"## {model['model']}" + (f" ({details})" if details else ""), ""]
    names = {"all": "All tasks", "api": "Recent Python APIs", "general": "General Python"}
    names |= {
        "humaneval": "HumanEval",
        "humanevalplus": "HumanEval+",
        "mbppplus": "MBPP+",
        "mbpp": "MBPP, tests given",
    }
    for split, data in summary["splits"].items():
        rate, change, second = "test_share", "share", "Hidden tests passed"
        if split == "mbpp":
            rate, change, second = "given_rate", "given", "Passes the given tests"
        elif split == "humanevalplus":
            rate, change, second = "given_rate", "given", "Passes the original HumanEval tests"
        out += [
            f"### {names.get(split, split)} ({data['tasks']} tasks)",
            "",
            f"| Condition | Tasks solved | {second} | Tokens per task |",
            "|---|---|---|---|",
        ]
        for name, r in data["conditions"].items():
            out.append(
                f"| **{name}**: {CONDITIONS[name]} | {r['pass_rate']:.0%} "
                f"({r['passed']}/{r['runs']}) | {r[rate]:.0%} | {r['mean_tokens']:,} |"
            )
        out += [
            "",
            f"| What was added | Change in tasks solved | Change: {second.lower()} |",
            "|---|---|---|",
        ]
        for c in data["comparisons"]:
            out.append(f"| {c['what']} | {_change(c['passed'])} | {_change(c[change])} |")
        out.append("")
    return "\n".join(out)
