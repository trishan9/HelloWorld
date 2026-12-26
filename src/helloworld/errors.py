"""Turn raw compiler and runtime errors into one short, structured hint."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass

import yaml

from .cards import CardError, knowledge_dir


@dataclass(frozen=True)
class Diagnosis:
    known: bool
    category: str
    message: str
    advice: str
    rule: str | None = None

    def as_dict(self) -> dict:
        return asdict(self)


def load_rules(root=None) -> list[dict]:
    path = (root or knowledge_dir()) / "errors.yaml"
    rules = yaml.safe_load(path.read_text(encoding="utf-8"))
    for rule in rules:
        missing = {"id", "guides", "category", "pattern", "advice", "example"} - set(rule)
        if missing:
            raise CardError(f"{path}: rule {rule.get('id')} is missing {sorted(missing)}")
        rule["regex"] = re.compile(rule["pattern"], re.M)
    return rules


def _headline(text: str) -> str:
    """The most informative line when no rule matches."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    for line in reversed(lines):
        if re.match(r"[\w.]*(Error|Exception|Panic)\b", line):
            return line[:300]
    for line in lines:
        if re.search(r"\berror\b|panic", line, re.I):
            return line[:300]
    return (lines[-1] if lines else "")[:300]


def diagnose(text: str, guide: str | None = None, rules: list[dict] | None = None) -> Diagnosis:
    """Match known errors; say plainly when the error is not recognised."""
    for rule in rules if rules is not None else load_rules():
        if guide and guide not in rule["guides"]:
            continue
        if match := rule["regex"].search(text):
            groups = {k: v or "" for k, v in match.groupdict().items()}
            return Diagnosis(
                known=True,
                category=rule["category"],
                message=match.group(0).strip()[:300],
                advice=rule["advice"].format(**groups).strip(),
                rule=rule["id"],
            )
    return Diagnosis(False, "unknown", _headline(text), "No known fix. Read the message itself.")
