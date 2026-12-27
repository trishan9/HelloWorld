from pathlib import Path

from solution import load


def test_missing():
    defaults = {"a": {"b": 1}}
    got = load("/tmp/none.toml", defaults)
    got["a"]["b"] = 2
    assert defaults == {"a": {"b": 1}}


def test_unchanged():
    Path("/tmp/b.toml").write_text("[a.b]\nc = 5\n")
    defaults = {"a": {"b": {"c": 1}, "d": 2}}
    assert load(Path("/tmp/b.toml"), defaults) == {"a": {"b": {"c": 5}, "d": 2}}
    assert defaults == {"a": {"b": {"c": 1}, "d": 2}}


def test_replace_kinds():
    Path("/tmp/c.toml").write_text("a = [1]\nb = 2\n")
    assert load("/tmp/c.toml", {"a": [9, 9], "b": {"x": 1}}) == {"a": [1], "b": 2}


def test_unicode():
    Path("/tmp/d.toml").write_text('name = "é"\n', encoding="utf-8")
    assert load("/tmp/d.toml", {}) == {"name": "é"}


def test_invalid():
    Path("/tmp/e.toml").write_text("a = ")
    try:
        load("/tmp/e.toml", {})
    except ValueError as exc:
        assert ("/tmp/e.toml" in str(exc)) == True
        return
    assert False, "no error"
