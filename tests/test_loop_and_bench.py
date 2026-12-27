import json

import pytest

from helloworld import bench, models
from helloworld.cards import Library
from helloworld.checks import Check
from helloworld.loop import build_messages, solve
from helloworld.models import Reply, extract_code


class FakeModel:
    def __init__(self, *replies):
        self.replies, self.seen, self.seeds = list(replies), [], []

    def chat(self, messages, seed=0, temperature=None):
        self.seen.append(messages)
        self.seeds.append(seed)
        return Reply(self.replies.pop(0), 10, 5, 0.1)


def check(code):
    return Check("good" in code, "" if "good" in code else "NameError: boom")


def test_extract_code():
    assert extract_code("Sure:\n```python\nx = 1\n```\nDone") == "x = 1\n"
    assert extract_code("```\na\n```\n```py\nlonger = 1\n```") == "longer = 1\n"
    assert extract_code("```python\ncut = off") == "cut = off"
    assert extract_code("<think>```\nno no no no\n```</think>x = 1") == "x = 1\n"


def test_repair_shows_the_error():
    model = FakeModel("```\nbad\n```", "```\ngood\n```")
    outcome = solve(model, [{"role": "user", "content": "t"}], check, attempts=4)
    assert outcome.passed
    assert len(outcome.attempts) == 2
    assert "NameError: boom" in model.seen[1][-1]["content"]
    assert outcome.tokens == 30


def test_retry_hides_the_error():
    model = FakeModel("bad", "bad", "bad")
    messages = [{"role": "user", "content": "t"}]
    outcome = solve(model, messages, check, attempts=3, feedback=False)
    assert not outcome.passed
    assert model.seen == [messages] * 3
    assert len(set(model.seeds)) == 3


def test_continuing_from_a_first_answer_costs_no_extra_call():
    first = solve(FakeModel("```\nbad\n```"), []).attempts[0]
    model = FakeModel("```\ngood\n```")
    outcome = solve(model, [], check, attempts=2, first=first)
    assert outcome.passed
    assert len(model.seen) == 1


def test_hidden_tests_never_reach_the_model():
    library = Library()
    for task in bench.load_tasks(library.root.parent / "benchmarks/tasks"):
        messages = json.dumps(build_messages(task.statement(), library.guide(task.guide)))
        hidden = set(task.hidden.splitlines()) - set(task.visible.splitlines())
        shown = [x for x in hidden if len(x) > 30 and json.dumps(x)[1:-1] in messages]
        assert shown == [], task.id


def test_answers_are_not_in_the_cards():
    library = Library()
    for task in bench.load_tasks(library.root.parent / "benchmarks/tasks"):
        assert bench.leaks(task, library) == [], task.id


def rows():
    out = [{"kind": "config", "model": {"model": "m"}, "jobs": 1}]
    for task, split in (("a", "api"), ("b", "general")):
        for name in bench.CONDITIONS:
            out.append(
                {
                    "task": task, "split": split, "repeat": 0, "condition": name,
                    "passed": name == "vote", "share": 0.5 + (name == "vote") / 2,
                    "prompt_tokens": 90, "completion_tokens": 10,
                    "seconds": 1.0,
                }
            )  # fmt: skip
    return out


def test_summary():
    summary = bench.summarize(rows())
    vote = summary["splits"]["all"]["conditions"]["vote"]
    assert (vote["pass_rate"], vote["passes_per_10k_tokens"]) == (1.0, 100.0)
    assert summary["splits"]["all"]["comparisons"][0]["passed"] == [1.0, 1.0, 1.0]
    assert summary["splits"]["all"]["comparisons"][3]["share"] == [0.0, 0.0, 0.0]
    assert "**+100 (+100 to +100)** | **+50 (+50 to +50)**" in bench.to_markdown(summary)


def test_resume_refuses_mixed_results(tmp_path):
    class Other(FakeModel):
        def info(self):
            return {"model": "different"}

    library = Library()
    tasks = bench.load_tasks(library.root.parent / "benchmarks/tasks")
    out = tmp_path / "r.jsonl"
    out.write_text(json.dumps({"model": {"model": "m"}, "tasks": "", "knowledge": ""}) + "\n")
    with pytest.raises(ValueError, match="different model"):
        bench.run(Other(), tasks, library, out)


def test_a_model_stuck_in_a_loop_is_a_bad_answer_not_a_crash(monkeypatch):
    def broken(*args):
        raise models.ModelError("500: prediction aborted, token repeat limit reached")

    monkeypatch.setattr(models, "_request", broken)
    assert models.Ollama("m").chat([]).text == ""
    monkeypatch.setattr(
        models, "_request", lambda *a: (_ for _ in ()).throw(models.ModelError("x"))
    )
    with pytest.raises(models.ModelError):
        models.Ollama("m").chat([])


def test_compare_two_runs_uses_only_shared_tasks_and_says_when_it_may_be_luck():
    def run(passes: dict[str, bool]) -> list[dict]:
        row = {"condition": "vote", "prompt_tokens": 10, "completion_tokens": 90}
        return [{"kind": "config"}, *(row | {"task": t, "passed": p} for t, p in passes.items())]

    tasks = [f"t{n}" for n in range(20)]
    none, every = run(dict.fromkeys(tasks, False)), run(dict.fromkeys([*tasks, "extra"], True))
    better = bench.compare(none, every)
    assert "| vote | 20 | 0% | 100% | +100.0 points" in better and "luck" not in better
    assert "could be luck" in bench.compare(none, none)
    with pytest.raises(ValueError):
        bench.compare(none, run({"other": True}))
