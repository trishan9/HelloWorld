"""Compare our model with its base from the raw answers in model/results.

python model/compare.py
"""

import json
import random
from pathlib import Path

RESULTS = Path(__file__).parent / "results"
MEASURES = {"mbpp": ["given", "passed"], "humaneval": ["passed"]}


def read(name: str) -> dict[str, dict]:
    lines = (RESULTS / name).read_text(encoding="utf-8").splitlines()
    return {r["task"]: r for r in map(json.loads, lines) if r["kind"] == "result"}


def main() -> None:
    for bench, measures in MEASURES.items():
        base, ours = read(f"base-{bench}.jsonl"), read(f"ours-{bench}.jsonl")
        assert base.keys() == ours.keys()
        n = len(base)
        for measure in measures:
            change = [bool(ours[t][measure]) - bool(base[t][measure]) for t in base]
            dice = random.Random(7)
            means = sorted(sum(dice.choices(change, k=n)) / n for _ in range(5000))
            before, after = (sum(bool(r[measure]) for r in x.values()) for x in (base, ours))
            print(
                f"{bench} {measure}: base {before}/{n}, ours {after}/{n}, change "
                f"{sum(change) / n:+.1%} (95% interval {means[125]:+.1%} to {means[4874]:+.1%})"
            )
        words = [sum(r["completion_tokens"] for r in x.values()) / n for x in (base, ours)]
        print(f"{bench} tokens written per answer: base {words[0]:.0f}, ours {words[1]:.0f}")


if __name__ == "__main__":
    main()
