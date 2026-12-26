"""Usage numbers for the person running the adapter. They stay on their computer.

One line per request goes to ~/.helloworld/usage.jsonl: when, which model, what the adapter
did and how long it took. Questions, code and answers are never written down.
"""

from __future__ import annotations

import datetime
import json
import os
import threading
from collections import Counter, deque
from pathlib import Path

KEEP = 20_000  # newest requests kept in memory for the dashboard
FIELDS = (
    "at",
    "model",
    "how",
    "cards",
    "answers",
    "agreement",
    "passed",
    "seconds",
    "tokens",
    "ok",
)
PAGE = Path(__file__).with_name("dashboard.html")


def folder() -> Path:
    return Path(os.environ.get("HELLOWORLD_HOME") or Path.home() / ".helloworld")


class Monitor:
    def __init__(self, path: Path | None = None, keep_file: bool = True):
        self.path = (path or folder() / "usage.jsonl") if keep_file else None
        self.lock = threading.Lock()
        self.rows: deque[dict] = deque(maxlen=KEEP)
        self.started = datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds")
        if self.path and self.path.exists():
            with self.path.open(encoding="utf-8") as lines:
                for line in deque(lines, KEEP):
                    try:
                        row = json.loads(line)
                        self.rows.append({k: row.get(k) for k in FIELDS})
                    except (ValueError, AttributeError):
                        continue  # a line cut short by a crash

    def record(self, **row) -> None:
        now = datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds")
        row = {**dict.fromkeys(FIELDS), "at": now, **row}
        with self.lock:
            self.rows.append(row)
            if not self.path:
                return
            try:
                self.path.parent.mkdir(parents=True, exist_ok=True)
                with self.path.open("a", encoding="utf-8") as file:
                    file.write(json.dumps(row) + "\n")
            except OSError:  # a full or read-only disk must not stop anyone's work
                self.path = None

    def summary(self, days: int = 14) -> dict:
        with self.lock:
            rows = list(self.rows)
        today = datetime.datetime.now(datetime.UTC).date()
        span = [(today - datetime.timedelta(d)).isoformat() for d in range(days - 1, -1, -1)]
        per_day = {day: Counter() for day in span}
        for r in rows:
            if (day := (r["at"] or "")[:10]) in per_day:
                per_day[day][r["how"]] += 1
        good = [r for r in rows if r["ok"]]
        times = sorted(r["seconds"] for r in good if r["seconds"] is not None)
        votes = [r for r in good if r["agreement"] is not None]
        checked = [r for r in good if r["passed"] is not None]

        def at(share: float) -> float | None:
            return times[int((len(times) - 1) * share)] if times else None

        return {
            "started": self.started,
            "requests": len(rows),
            "errors": len(rows) - len(good),
            "how": Counter(r["how"] for r in rows),
            "models": Counter(r["model"] or "unknown" for r in rows).most_common(6),
            "cards": Counter(c for r in rows for c in r["cards"] or []).most_common(8),
            "seconds": {"half": at(0.5), "most": at(0.95)},
            "agreement": sum(r["agreement"] for r in votes) / len(votes) if votes else None,
            "answers": sum(r["answers"] or 0 for r in votes) / len(votes) if votes else None,
            "passed": [sum(bool(r["passed"]) for r in checked), len(checked)],
            "tokens": sum(r["tokens"] or 0 for r in rows),
            "days": [{"day": day, **per_day[day]} for day in span],
            "recent": rows[-12:][::-1],
            "stored": str(self.path) if self.path else None,
        }


def report(s: dict) -> str:
    """The same numbers for the terminal."""
    if not s["requests"]:
        return "No requests yet. Start `helloworld serve` and point your app at it."
    how = s["how"]
    lines = [
        f"{s['requests']} requests, {s['errors']} failed",
        f"  {how.get('vote', 0)} by voting, {how.get('check', 0)} checked, "
        f"{how.get('pass', 0)} passed through",
    ]
    if s["seconds"]["half"] is not None:
        lines.append(
            f"  {s['seconds']['half']:.1f}s typical, {s['seconds']['most']:.1f}s slowest 5%"
        )
    if s["agreement"] is not None:
        lines.append(
            f"  {s['agreement']:.0%} average agreement, {s['answers']:.1f} answers per vote"
        )
    if s["passed"][1]:
        lines.append(f"  {s['passed'][0]} of {s['passed'][1]} passed the examples in the question")
    lines += [f"  {count:>5}  {name}" for name, count in s["models"]]
    if s["cards"]:
        lines.append("Most used cards")
        lines += [f"  {count:>5}  {name}" for name, count in s["cards"]]
    return "\n".join(lines)
