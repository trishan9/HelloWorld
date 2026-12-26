from solution import Cache


def test_lru():
    c = Cache(2, 100, lambda: 0)
    c.put("a", 1)
    c.put("b", 2)
    c.get("a")
    c.put("c", 3)
    assert c.get("b") is None
    assert c.get("a") == 1


def test_expiry():
    now = [0]
    c = Cache(2, 10, lambda: now[0])
    c.put("a", 1)
    now[0] = 10
    assert c.get("a") is None
