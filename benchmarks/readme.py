"""Write the comparison tables in README.md and docs/benchmark.md from the raw result files.

uv run python benchmarks/readme.py
"""

from __future__ import annotations

import re
from pathlib import Path

from helloworld import bench

ROOT = Path(__file__).parent.parent
GIVEN, STRICT = ("given_rate", "given"), ("pass_rate", "passed")
SPLITS = {  # split: (tasks in a complete run, measure, rate and change in the summary)
    "mbpp": (189, [("given", *GIVEN), ("hidden", *STRICT)]),
    "humanevalplus": (164, [("humaneval", *GIVEN), ("humanevalplus", *STRICT)]),
    "humaneval": (164, [("humaneval", *STRICT)]),
    "exam": (20, [("exam", "test_share", "share")]),
}
NAMES = {
    "given": ("MBPP", "Basic Python, tests given"),
    "hidden": ("MBPP+", "Same answers, strict hidden tests"),
    "humaneval": ("HumanEval", "Python functions from a description"),
    "humanevalplus": ("HumanEval+", "Same answers, strict hidden tests"),
    "exam": ("Our exam", "Harder tasks, hidden tests passed"),
}


def billions(model: dict) -> float:
    """The parameter count: "999.89M" is about 1. Older files only have it in the name."""
    text = model.get("parameters") or model["model"].split(":")[-1].upper()
    return float(text[:-1]) / (1000 if text.endswith("M") else 1)


def scores() -> list[dict]:
    """One row per model and measure. A model that was only measured alone has no `after`."""
    rows = []
    for path in sorted((ROOT / "benchmarks/results").glob("*.jsonl")):
        summary = bench.summarize(bench.read(path))
        split = next((s for s in SPLITS if s in summary["splits"]), None)
        exam = split is None and "api" in summary["splits"]
        whole, measures = SPLITS["exam" if exam else split or "mbpp"]
        data = summary["splits"]["all" if exam else split] if exam or split else None
        if not data or data["tasks"] < whole:  # never show an unfinished run
            continue
        found, model = data["conditions"], summary["config"]["model"]
        top = next((c for c in ("vote", "full") if c in found), None)
        if any(part["runs"] < whole for part in found.values()):
            continue
        for group, rate, change in measures:
            gap = {(c["from"], c["to"]): c for c in data["comparisons"]}.get(("baseline", top))
            rows.append({
                "group": group, "split": split, "model": model["model"], "size": billions(model),
                "tasks": data["tasks"], "before": found["baseline"][rate],
                "retry": found["retry"][rate] if "retry" in found else None,
                "after": found[top][rate] if top else None, "voted": top == "vote",
                "gap": gap[change] if gap else None,
                "tokens": [found[c]["mean_tokens"] for c in ("baseline", top) if c],
            })  # fmt: skip
    # HumanEval+ also gives the HumanEval score, so the newer run replaces an older one.
    newer = {r["model"] for r in rows if r["group"] == "humanevalplus"}
    rows = [r for r in rows if not (r["split"] == "humaneval" and r["model"] in newer)]
    order = list(NAMES)
    return sorted(rows, key=lambda r: (order.index(r["group"]), r["size"], r["model"]))


def points(gap: list[float]) -> str:
    middle, low, high = (f"{100 * x:+.0f}".replace("+0", "0").replace("-0", "0") for x in gap)
    return f"{middle} ({low} to {high})"


def grid(rows: list[dict]) -> str:
    """Benchmarks down, models across, as in a model release."""
    rows = [r for r in rows if r["group"] != "exam"]
    models = list(dict.fromkeys(r["model"] for r in sorted(rows, key=lambda r: r["size"])))
    out = [
        "| Benchmark | " + " | ".join(f"`{m}`" for m in models) + " |",
        "|---" * (len(models) + 1) + "|",
    ]
    for group in dict.fromkeys(r["group"] for r in rows):
        mine = {r["model"]: r for r in rows if r["group"] == group}
        cells = []
        for model in models:
            r = mine.get(model)
            if not r:
                cells.append("not run")
            elif r["after"] is None:
                cells.append(f"{r['before']:.0%} alone")
            else:
                cells.append(f"{r['before']:.0%} → **{r['after']:.0%}**")
        name, what = NAMES[group]
        out.append(f"| **{name}**<br>{what} | " + " | ".join(cells) + " |")
    return "\n".join(out)


def details(rows: list[dict]) -> str:
    out = [
        "| Benchmark (tasks) | Model | Alone | Simple new tries | HelloWorld | Change |",
        "|---|---|---|---|---|---|",
    ]
    for r in rows:
        retry = f"{r['retry']:.0%}" if r["retry"] is not None else "not measured"
        after = f"**{r['after']:.0%}**" if r["after"] is not None else "not measured"
        if r["after"] is not None and not r["voted"]:
            after += " with errors shown, no vote"
        change = points(r["gap"]) if r["gap"] else ""
        out.append(
            f"| {NAMES[r['group']][0]} ({r['tasks']}) | `{r['model']}` | {r['before']:.0%} "
            f"| {retry} | {after} | {change} |"
        )
    return "\n".join(out)


def put(path: Path, mark: str, table: str) -> None:
    text = path.read_text(encoding="utf-8")
    block = f"<!-- {mark} -->\n{table}\n<!-- /{mark} -->"
    new, found = re.subn(rf"<!-- {mark} -->.*?<!-- /{mark} -->", lambda _: block, text, flags=re.S)
    assert found == 1, f"{path} needs one {mark} block"
    path.write_text(new, encoding="utf-8")


if __name__ == "__main__":
    rows = scores()
    put(ROOT / "README.md", "RESULTS", grid(rows))
    put(ROOT / "docs/benchmark.md", "DETAILS", details(rows))
    print(grid(rows), details(rows), sep="\n\n")
