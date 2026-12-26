"""Public benchmarks are graded by their own rules."""

import json
import subprocess
import sys

from helloworld import public

ROW = {
    "task_id": "HumanEval/0",
    "prompt": 'def solution(xs):\n    """Add. >>> solution([1, 2])\n    3\n    """\n',
    "entry_point": "solution",
    "canonical_solution": "    return sum(xs)\n",
    "test": "def check(candidate):\n    assert candidate([1, 2]) == 3\n",
    "plus_input": [[[]], [[-1, 1, 5]]],
    "atol": 0,
}


def grade(tmp_path, code):
    path = tmp_path / "plus.jsonl"
    path.write_text(json.dumps(ROW), encoding="utf-8")
    (task,) = public.load(path)
    (tmp_path / "solution.py").write_text(task.finish(code), encoding="utf-8")
    passed = []
    for tests in (task.official, task.hidden):
        run_all = "for n in [n for n in dir() if n.startswith('test_')]:\n    globals()[n]()\n"
        (tmp_path / "check_it.py").write_text(f"{tests}\n\n{run_all}", encoding="utf-8")
        done = subprocess.run([sys.executable, "check_it.py"], cwd=tmp_path, capture_output=True)
        passed.append(done.returncode == 0)
    return passed


def test_humaneval_plus_gives_the_original_and_the_strict_score(tmp_path):
    assert grade(tmp_path, "def solution(xs):\n    return sum(xs)") == [True, True]
    only_easy = "def solution(xs):\n    return xs[0] + xs[1]"
    assert grade(tmp_path, only_easy) == [True, False]
