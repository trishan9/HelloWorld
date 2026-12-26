import pytest

from helloworld.cards import CardError, Library, lint, parse_card

CARD = """---
title: Hello
kind: api
tags: [greeting]
source: https://example.com
---

Say hello.

```python
print("hi")
```

```output
hi
```
"""


@pytest.fixture(scope="module")
def library():
    return Library()


def write(tmp_path, text):
    path = tmp_path / "hello.md"
    path.write_text(text)
    return path


def test_repository_cards_are_clean(library):
    assert lint(library) == []


def test_every_card_is_verified(library):
    stale = [c.id for c in library.cards.values() if not library.is_verified(c)]
    assert stale == [], "run: helloworld verify --changed --write"


def test_ledger_has_no_deleted_cards(library):
    assert set(library.verified) <= set(library.cards)


def test_parse_card(tmp_path):
    card = parse_card(write(tmp_path, CARD), "python")
    assert card.id == "python/hello"
    assert card.example == 'print("hi")\n'
    assert card.expected == "hi\n"


def test_editing_a_card_changes_its_digest(tmp_path):
    before = parse_card(write(tmp_path, CARD), "python").digest
    after = parse_card(write(tmp_path, CARD.replace("hi", "yo")), "python").digest
    assert before != after


@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        ("title: Hello\n", "", "missing 'title'"),
        ("kind: api", "kind: other", "kind must be"),
        ("kind: api", "kind: step", "'step' number"),
        ("tags:", "tagz:", "unknown fields"),
        ("---\ntitle", "title", "front matter"),
    ],
)
def test_bad_cards_explain_the_problem(tmp_path, old, new, message):
    with pytest.raises(CardError, match=message):
        parse_card(write(tmp_path, CARD.replace(old, new, 1)), "python")


def test_learn_one_step(library):
    text = library.learn("golang", step=1)
    assert text.startswith("# Go, step 1 of 6")
    assert "Next: step 2" in text


def test_learn_respects_budget(library):
    text = library.learn("rust", budget=500)
    assert "Stopped at 500 tokens" in text
    assert len(text) / 4 < 550


def test_unknown_guide_lists_choices(library):
    with pytest.raises(KeyError, match="python"):
        library.guide("cobol-2099")
