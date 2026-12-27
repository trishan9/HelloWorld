"""Decide whether a piece of code works, and say briefly why not."""

from __future__ import annotations

import json
import secrets
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from . import sandbox
from .cards import Guide
from .errors import diagnose

TESTER = Path(__file__).with_name("_pytests.py")
FEEDBACK_LIMIT = 1200


@dataclass(frozen=True)
class Check:
    passed: bool
    feedback: str = ""
    share: float = 0.0  # of the tests, how many passed


Checker = Callable[[str], Check]


def _with_hint(message: str, raw: str, guide: Guide) -> str:
    found = diagnose(raw, guide.id)
    hint = f"\nHint: {found.advice}" if found.known else ""
    return message.strip()[:FEEDBACK_LIMIT] + hint


def python_tests(guide: Guide, tests: str, timeout: int = 15) -> Checker:
    """Check a Python solution.py against a file of test_* functions."""

    def check(code: str) -> Check:
        token = secrets.token_hex(12)
        files = {
            "solution.py": code,
            "tests.py": tests,
            "_pytests.py": TESTER.read_text(encoding="utf-8"),
        }
        result = sandbox.run(
            guide, files, f"python -B -W ignore _pytests.py {token} tests.py", timeout
        )
        line = next((x for x in result.stdout.splitlines() if x.startswith(token)), None)
        if result.timed_out:
            return Check(False, f"The code did not finish within {timeout} seconds.")
        if line is None:
            tail = (result.stderr or result.stdout).strip()[-600:]
            return Check(False, f"The program stopped before the tests finished.\n{tail}")
        report = json.loads(line.removeprefix(token))
        if not report["failures"]:
            found = report["passed"] > 0
            return Check(found, "" if found else "No tests were found.", float(found))
        share = report["passed"] / (report["passed"] + len(report["failures"]))
        if any(name == "import" for name, _ in report["failures"]):
            share = 0.0
        shown = "\n\n".join(f"{name}: {why}" for name, why in report["failures"][:3])
        return Check(False, _with_hint(shown, shown, guide), share)

    return check


def program_output(guide: Guide, expected: str | None = None) -> Checker:
    """Check that a whole program compiles, runs and (optionally) prints `expected`."""

    def check(code: str) -> Check:
        result = sandbox.run(guide, {guide.file: code})
        if result.timed_out:
            return Check(False, f"The program did not finish within {guide.timeout} seconds.")
        if not result.success:
            raw = (result.stderr or result.stdout).strip()
            return Check(False, _with_hint(raw, raw, guide))
        if expected is not None and result.stdout.split() != expected.split():
            return Check(
                False, f"Wrong output.\ngot:\n{result.stdout[:500]}\nexpected:\n{expected[:500]}"
            )
        return Check(True)

    return check
