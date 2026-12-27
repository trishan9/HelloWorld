from solution import Ignore


def test_basic():
    rules = Ignore(["*.log", "!keep.log"])
    assert [rules.ignored(p) for p in ("a.log", "keep.log", "d/a.log")] == [True, False, False]
