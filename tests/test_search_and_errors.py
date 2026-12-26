from concurrent.futures import ThreadPoolExecutor

import pytest

from helloworld.cards import Library
from helloworld.errors import diagnose, load_rules
from helloworld.search import Index

RULES = load_rules()


@pytest.fixture(scope="module")
def index():
    return Index(Library())


@pytest.mark.parametrize(
    ("query", "guide", "expected"),
    [
        ("heappush_max heapq", "python", "python/heapq-max"),
        ("borrow a string", "rust", "rust/ownership"),
        ("return 404 error", "fastapi", "fastapi/errors"),
        ("goroutine channel", None, "go/goroutines"),
    ],
)
def test_finds_the_right_card(index, query, guide, expected):
    assert index.search(query, guide)[0].id == expected


def test_odd_queries_do_not_crash(index):
    for query in ("", "the of", '" OR 1=1 --', "NEAR(", "title:*"):
        index.search(query)


def test_context_respects_budget(index):
    cards = index.context("asyncio queue heap template", "python", limit=9, budget=300)
    assert 0 < sum(c.tokens for c in cards) <= 300


@pytest.mark.parametrize("rule", RULES, ids=lambda r: r["id"])
def test_each_rule_matches_its_own_example(rule):
    for guide in rule["guides"]:
        found = diagnose(rule["example"], guide, RULES)
        assert found.rule == rule["id"]
        assert "{" not in found.advice.replace("${", "")


def test_unknown_errors_are_not_guessed():
    found = diagnose("Traceback...\nWeirdError: strange", "python")
    assert not found.known
    assert found.message == "WeirdError: strange"


def test_rules_stay_in_their_language():
    assert not diagnose("KeyError: 'x'", "go").known


def test_many_requests_can_search_at_once():
    index = Index(Library())
    asks = [
        "shortest path in a graph",
        "read a csv file",
        "longest window",
        "retry with async",
    ] * 200
    alone = [[c.id for c in index.search(a)] for a in asks]
    with ThreadPoolExecutor(8) as pool:
        assert [[c.id for c in found] for found in pool.map(index.search, asks)] == alone
