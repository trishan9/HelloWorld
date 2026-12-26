"""Public benchmarks, read from their official files. Nothing is copied into this repository."""

from __future__ import annotations

import ast
import gzip
import json
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

from . import _mbpp

HUMANEVAL_URL = "https://github.com/openai/human-eval/raw/master/data/HumanEval.jsonl.gz"
MBPP_URL = "https://github.com/evalplus/mbppplus_release/releases/tag/v0.2.0"


def tidy(code: str) -> str:
    """Only the program itself: no tests, prints or stray text around it.

    EvalPlus cleans answers in the same spirit before grading them. Without this, a correct
    function followed by a wrong example of its own would count as a crash.
    """
    lines = code.splitlines()
    if not _parses(code):
        spans = (
            (start, end)
            for size in range(len(lines) - 1, 0, -1)
            for start in range(len(lines) - size + 1)
            for end in [start + size]
        )
        if len(lines) > 160:
            return code
        found = next(
            (
                s
                for s in spans
                if "def " in (part := "\n".join(lines[s[0] : s[1]])) and _parses(part)
            ),
            None,
        )
        if not found:
            return code
        lines = lines[found[0] : found[1]]
    kept = [
        ast.unparse(node)
        for node in ast.parse("\n".join(lines)).body
        if not isinstance(node, (ast.Assert, ast.Expr))
        and not (isinstance(node, ast.If) and "__name__" in ast.unparse(node.test))
    ]
    return "\n\n".join(kept) + "\n"


def _parses(code: str) -> bool:
    try:
        ast.parse(code)
        return True
    except (SyntaxError, ValueError, MemoryError, RecursionError):
        return False


@dataclass(frozen=True)
class HumanEval:
    """One HumanEval problem (Chen et al., 2021), with the same interface as a Task."""

    row: dict
    source: Path
    split: str = "humaneval"
    guide: str = "python"

    @property
    def id(self) -> str:
        return self.row["task_id"]

    @property
    def question(self) -> str:
        return self.row["prompt"]

    @property
    def reference(self) -> str:
        return self.row["prompt"] + self.row["canonical_solution"]

    @cached_property
    def visible(self) -> str:
        """Only the examples that are printed in the prompt itself."""
        from .adapter import examples

        docstring = self.row["prompt"].replace("'''", '"""').rstrip().removesuffix('"""')
        return examples(docstring)

    @cached_property
    def hidden(self) -> str:
        return self._openai()

    def _openai(self) -> str:
        name = self.row["entry_point"]
        return (
            f"from solution import *\n{self.row['test']}\n\ndef test_official():\n"
            f"    check({name})\n"
        )

    def finish(self, code: str) -> str:
        """The official harness runs the prompt too, so its imports and helpers must exist."""
        return self.row["prompt"].split(f"def {self.row['entry_point']}(")[0] + tidy(code)

    def statement(self) -> str:
        return (
            "Complete this Python function. Reply with the whole function in one code block, "
            f"including any imports.\n\n```python\n{self.row['prompt'].rstrip()}\n```\n"
        )


@dataclass(frozen=True)
class HumanEvalPlus(HumanEval):
    """The same problems with EvalPlus's extra inputs. One run gives both scores:

    `given` in the results is OpenAI's original test, `passed` is that and the extra inputs.
    """

    split: str = "humanevalplus"
    seconds: int = 60  # some extra inputs are large, and a busy computer must not cost a point

    @property
    def official(self) -> str:
        return self._openai()

    @cached_property
    def hidden(self) -> str:
        name, head = self.row["entry_point"], f"{_mbpp.GRADER}\nimport solution as theirs\n"
        plus = f"PLUS = {self.row['plus_input']!r}\n"
        head += f"SCOPE = {{}}\nexec({self.reference!r}, SCOPE)\ninf, nan = math.inf, math.nan\n"
        if name == "find_zero":  # any root counts, if it is as exact as the official one
            extra = (
                "    for args in PLUS:\n        got = theirs.find_zero(*copy.deepcopy(args))\n"
                "        official = SCOPE['find_zero'](*copy.deepcopy(args))\n"
                "        best = abs(theirs.poly(*args, official))\n"
                f"        assert abs(theirs.poly(*args, got)) <= max(best, {self.row['atol']!r})\n"
            )
        else:
            near = self.row["atol"]
            extra = f"    grade({name!r}, theirs.{name}, SCOPE[{name!r}], PLUS, {near!r})\n"
        return f"{self.official}\n{head}{plus}\n\ndef test_plus():\n{extra}"


@dataclass(frozen=True)
class MbppPlus(HumanEval):
    """One MBPP+ problem: a sentence and one example, graded by EvalPlus's many hidden tests."""

    split: str = "mbppplus"

    @property
    def question(self) -> str:
        return self.row["prompt"].strip().strip('"').strip()

    @property
    def reference(self) -> str:
        return self.row["canonical_solution"]

    @cached_property
    def visible(self) -> str:
        from .adapter import examples

        return examples(self.question)

    @cached_property
    def hidden(self) -> str:
        name, number = self.row["entry_point"], int(self.row["task_id"].split("/")[1])
        parts = [
            f"{part} = {[_mbpp.restore(number, given) for given in self.row[key] or []]!r}"
            for part, key in (("BASE", "base_input"), ("PLUS", "plus_input"))
        ]
        return (
            f"{_mbpp.GRADER}\nimport solution\n\nSCOPE = {{}}\n"
            f"exec({self.row['canonical_solution']!r}, SCOPE)\ninf, nan = math.inf, math.nan\n"
            + "\n".join(parts)
            + "".join(
                f"\n\ndef test_{part.lower()}():\n    grade({name!r}, solution.{name}, "
                f"SCOPE[{name!r}], {part}, {self.row['atol']!r})\n"
                for part in ("BASE", "PLUS")
            )
        )

    def finish(self, code: str) -> str:
        return tidy(code)

    def statement(self) -> str:
        """EvalPlus's own wording for chat models."""
        return (
            "Please provide a self-contained Python script that solves the following problem in "
            f"a markdown code block:\n```\n{self.row['prompt'].strip()}\n```\n"
        )


@dataclass(frozen=True)
class Mbpp(MbppPlus):
    """The same problem asked as in the MBPP paper: its three tests are part of the question.

    That is how people use a coding model in a project with tests. `given` in the results is
    the paper's own measure, passing those tests. `hidden` stays EvalPlus's stricter one.
    """

    split: str = "mbpp"

    @property
    def question(self) -> str:
        said = self.row["prompt"].strip().strip('"').strip()
        said = "\n".join(x for x in said.splitlines() if not x.startswith("assert "))
        return f"{said}\nYour code should pass these tests:\n\n{self.row['assertion'].strip()}"

    def statement(self) -> str:
        return f"You are an expert Python programmer, and here is your task: {self.question}\n"


def load(path: Path, given: bool = False) -> list[HumanEval]:
    data = path.read_bytes()
    text = (gzip.decompress(data) if path.suffix == ".gz" else data).decode("utf-8")
    rows = [json.loads(line) for line in text.splitlines() if line.strip()]
    if rows and rows[0].get("task_id", "").startswith("Mbpp/") and "plus_input" in rows[0]:
        return [(Mbpp if given else MbppPlus)(row, path) for row in rows]
    if not rows or not {"task_id", "prompt", "entry_point", "test"} <= rows[0].keys():
        raise ValueError(
            f"{path} is not a HumanEval or MBPP+ file. Get them from {HUMANEVAL_URL} or {MBPP_URL}"
        )
    kind = HumanEvalPlus if "plus_input" in rows[0] else HumanEval
    return [kind(row, path) for row in rows]
