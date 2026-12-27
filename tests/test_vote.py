import json
import subprocess
import sys

import pytest

from helloworld import vote
from helloworld.adapter import examples
from helloworld.cards import Library
from helloworld.checks import Check
from helloworld.models import Reply

TASK = "Write a Python function double(n).\n\ndouble(2) == 4"
RIGHT, WRONG = "def double(n):\n    return n * 2\n", "def double(n):\n    return n + 2\n"


class Model:
    """Answers by seed, and writes test calls when asked for them."""

    def __init__(self, answers):
        self.answers, self.warm = answers, []

    def chat(self, messages, seed=0, temperature=None):
        if "Do not solve this" in messages[-1]["content"]:
            return Reply("double(5)\n- double(-1)\ndouble(x)\ndouble(0)", 1, 1, 0.1)
        self.warm.append(temperature)
        return Reply(f"```python\n{self.answers[seed % 100]}```", 1, 1, 0.1)


@pytest.fixture
def run(monkeypatch):
    """Stand in for the sandbox: call the trusted functions above directly."""

    def behaviour(guide, codes, probes):
        rows = []
        for code in codes:
            scope = {}
            exec(code, scope)
            rows.append([str(eval(p, scope)) for p in probes])
        return rows

    monkeypatch.setattr(vote, "behaviour", behaviour)

    def go(answers, check=lambda code: Check(True, "", 1.0)):
        model = Model(answers)
        messages = [{"role": "user", "content": TASK}]
        guide = Library().guide("python")
        return model, vote.agree(model, messages, TASK, guide, check, examples(TASK), jobs=1)

    return go


def test_the_majority_wins_even_if_the_first_answer_passed_the_examples(run):
    model, outcome = run([WRONG, RIGHT, RIGHT, WRONG, *[RIGHT] * 5, *[WRONG] * 3])
    assert outcome.code == RIGHT
    assert len(outcome.attempts) == vote.MOST
    assert model.warm[0] is None and set(model.warm[1:]) == {vote.WARM}


def test_agreement_stops_early_and_every_request_is_counted(run):
    _, outcome = run([RIGHT] * 12)
    assert len(outcome.attempts) == vote.FIRST
    assert outcome.tokens == 2 * (vote.FIRST + 1)


def test_checks_come_before_votes(run):
    _, outcome = run([WRONG] * 11 + [RIGHT], lambda code: Check("*" in code, "", "*" in code))
    assert outcome.code == RIGHT


def test_reads_calls_but_never_other_code():
    text = "1. double(3)\n>>> double([1, 2])\nimport os\ndouble(os.getcwd())\nother(1)\ndouble(3)"
    assert vote.calls_in(text, {"double"}) == ["double(3)", "double([1, 2])"]
    assert "double(3)" in vote.variations("double(2)")


@pytest.mark.parametrize(
    ("text", "test"),
    [
        ("f(-12) ==> (1, 1)", "f(-12) == (1, 1)"),
        ("* f([5]) => [5]", "f([5]) == [5]"),
        ("f('Hi') returns 'Hi'.", "f('Hi') == 'Hi'"),
        (">>> f([1]) == [1]", "f([1]) == [1]"),
        (">>> round(f(2), 1)  # half\n1.0", "round(f(2), 1) == 1.0"),
        ("Write f(n). f(2) == 4", "f(2) == 4"),
        ("f(3, 2) => false", "f(3, 2) == False"),
        ("def g(x):\n    assert f(2) => 4", "g(2) == 4"),
    ],
)
def test_reads_the_usual_ways_to_write_an_example(text, test):
    assert f"assert {test}\n" in examples(text)


@pytest.mark.parametrize("text", ["f(5) -> 19 - 5 = 14", "f(n) = f(n - 1) + 1", "call f(2) today"])
def test_ignores_what_is_not_an_example(text):
    assert examples(text) == ""


def test_prober_compares_values_not_addresses_or_order(tmp_path):
    for name, code in {
        "c0": "class A: pass\ndef f(n): return {n, 1, 9}, 0.1 + 0.2, A()",
        "c1": "class A: pass\ndef f(n): return {9, 1, n}, 0.3, A()",
        "c2": "def f(n):\n    print('noise')\n    raise ValueError",
        "c3": "while True: pass",
    }.items():
        (tmp_path / name).mkdir()
        (tmp_path / name / "solution.py").write_text(code)
    (tmp_path / "probes.json").write_text(json.dumps(["f(4)"]))
    done = subprocess.run(
        [sys.executable, str(vote.PROBER), "TOKEN", "probes.json"],
        cwd=tmp_path, capture_output=True, text=True,
    )  # fmt: skip
    table = json.loads(done.stdout.split("TOKEN")[1])
    rows = [[table["seen"][i] for i in row] for row in table["rows"]]
    assert rows[0] == rows[1]
    assert rows[2:] == [["raises ValueError"], ["no answer"]]


def test_if_nothing_passes_the_examples_some_answers_are_repairs(run, monkeypatch):
    seen = []
    chat = Model.chat

    def spy(self, messages, **options):
        seen.append(messages[-1]["content"])
        return chat(self, messages, **options)

    monkeypatch.setattr(Model, "chat", spy)
    run([WRONG] * 12, lambda code: Check(False, "expected 4, got 5", 0.0))
    assert sum("expected 4, got 5" in text for text in seen) == (vote.MOST - vote.FIRST) // 2


def test_benchmark_can_measure_two_conditions_with_a_chosen_number_of_answers(monkeypatch):
    from helloworld import bench, cli

    asked = {}
    monkeypatch.setattr(bench, "run", lambda *a, **k: asked.update(args=a))
    monkeypatch.setattr(bench, "read", lambda path: [])
    monkeypatch.setattr(bench, "summarize", lambda rows: {})
    monkeypatch.setattr(bench, "to_markdown", lambda summary: "")
    line = "bench run -m tiny --url http://127.0.0.1:9/v1 --tries 24 --conditions baseline vote"
    cli.main(line.split())
    assert asked["args"][-2:] == (24, ("baseline", "vote"))
    with pytest.raises(SystemExit):
        cli.main([*line.split(), "--tries", "99"])


def test_inputs_are_made_even_when_nothing_calls_the_function():
    task = 'def longest(words: list[str]) -> str:\n    """Return the longest word."""\n'
    calls = vote.mixtures("longest", task, [], 0)
    assert len(calls) >= 5 and all(c.startswith("longest([") for c in calls)
    plain = "def by_length(arr):\n    For example, arr = [2, 1, 1, 4] gives names."
    assert "by_length([2, 1, 1, 4])" in vote.mixtures("by_length", plain, [], 0)


def test_two_arguments_of_the_same_kind_also_get_equal_values():
    calls = vote.mixtures("pick", "", ["pick([1, 2], [3])", "pick([4], [5, 6])"], 0)
    assert any(c in calls for c in ("pick([1, 2], [1, 2])", "pick([3], [3])", "pick([4], [4])"))


@pytest.mark.docker
def test_many_answers_with_long_different_results_fit_through_the_sandbox():
    guide = Library().guide("python")
    codes = [f"def f(n):\n    return [n * {i}] * 300\n" for i in range(48)]
    rows = vote.behaviour(guide, codes, [f"f({n})" for n in range(1, 91)])
    assert len(rows) == 48 and len(rows[0]) >= 40
    assert rows[1] != rows[2] and not rows[3][0].startswith("no answer")
    same = vote.behaviour(guide, [codes[5], codes[5]], ["f(3)"])
    assert same[0] == same[1]
