"""The coding loop: look up knowledge, write code, run it, read the error, try again."""

from __future__ import annotations

from dataclasses import dataclass, field

from .adapter import notes_for
from .cards import Card, Guide, Library
from .checks import Checker
from .models import Model, Reply, extract_code

RULES = """You are a careful {name} programmer.
- Read every requirement and every example before writing.
- Handle edge cases: empty input, duplicates, invalid values.
- Use only the standard library unless told otherwise.
- Reply with one complete {name} code block and nothing else."""


@dataclass
class Attempt:
    code: str
    reply: Reply
    passed: bool | None = None
    feedback: str = ""
    share: float = 0.0


@dataclass
class Outcome:
    attempts: list[Attempt] = field(default_factory=list)
    chosen: Attempt | None = None  # picked by a vote
    agreement: float | None = None
    probes: int = 0  # inputs the vote compared answers on
    extra: list[Reply] = field(default_factory=list)  # requests that were not answers

    @property
    def best(self) -> Attempt:
        """The attempt that passed most checks; the earliest one if several are equal."""
        if self.chosen:
            return self.chosen
        return max(self.attempts, key=lambda a: (bool(a.passed), a.share))

    @property
    def code(self) -> str:
        return self.best.code

    @property
    def passed(self) -> bool | None:
        return self.best.passed

    @property
    def tokens(self) -> int:
        return sum(r.prompt_tokens + r.completion_tokens for r in self.replies)

    @property
    def replies(self) -> list[Reply]:
        return [*(a.reply for a in self.attempts), *self.extra]


def build_messages(
    task: str,
    guide: Guide,
    library: Library | None = None,
    cards: list[Card] | None = None,
    rules: bool = False,
) -> list[dict]:
    notes = notes_for(cards, guide, library) if cards and library else ""
    messages = [{"role": "user", "content": notes + task}]
    if rules:
        messages.insert(0, {"role": "system", "content": RULES.format(name=guide.name)})
    return messages


def with_error(messages: list[dict], failed: Attempt) -> list[dict]:
    """The conversation continued with a failed answer and why it failed."""
    return [
        *messages,
        {"role": "assistant", "content": f"```\n{failed.code}```"},
        {
            "role": "user",
            "content": f"That code failed when it was run:\n\n{failed.feedback}\n\n"
            "Fix the cause and reply with the complete corrected code.",
        },
    ]


def solve(
    model: Model,
    messages: list[dict],
    check: Checker | None = None,
    attempts: int = 1,
    feedback: bool = True,
    seed: int = 0,
    first: Attempt | None = None,
) -> Outcome:
    """Generate code, stopping at the first attempt that passes `check`.

    With feedback=False a failure just triggers a fresh sample. That is the control
    that separates "reading the error helped" from "it had more tries".
    Pass `first` to continue from an answer that was already generated.
    """
    outcome = Outcome()
    for number in range(attempts):
        history = messages
        attempt = Attempt(first.code, first.reply) if first and number == 0 else None
        if feedback and outcome.attempts:
            history = with_error(messages, outcome.attempts[-1])
        if attempt is None:
            reply = model.chat(history, seed=seed * 1000 + number)
            attempt = Attempt(extract_code(reply.text), reply)
        outcome.attempts.append(attempt)
        if check is None:
            break
        result = check(attempt.code)
        attempt.passed, attempt.feedback = result.passed, result.feedback
        attempt.share = result.share
        if result.passed:
            break
    return outcome
