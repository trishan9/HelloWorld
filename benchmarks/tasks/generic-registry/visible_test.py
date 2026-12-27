from solution import Registry


def test_basic():
    r = Registry[str, int]()
    r.add("b", 1)
    r.add("a", 2)
    assert r.names() == ["a", "b"]
    assert r.pairs() == [("a", 2), ("b", 1)]
