from solution import Cache


def test_expired_dropped_first():
    now = [0]
    c = Cache(2, 10, lambda: now[0])
    c.put("old", 1)
    now[0] = 5
    c.put("live", 2)
    c.get("old")
    now[0] = 11
    c.put("new", 3)
    assert c.get("live") == 2
    assert c.get("new") == 3


def test_get_does_not_extend():
    now = [0]
    c = Cache(2, 10, lambda: now[0])
    c.put("a", 1)
    now[0] = 9
    assert c.get("a") == 1
    now[0] = 12
    assert c.get("a") is None


def test_len():
    now = [0]
    c = Cache(3, 10, lambda: now[0])
    c.put("a", 1)
    now[0] = 6
    c.put("b", 1)
    assert len(c) == 2
    now[0] = 10
    assert len(c) == 1


def test_update_when_full():
    c = Cache(2, 10, lambda: 0)
    c.put("a", 1)
    c.put("b", 2)
    c.put("a", 3)
    assert c.get("b") == 2
    assert c.get("a") == 3


def test_put_refreshes_order():
    c = Cache(2, 10, lambda: 0)
    c.put("a", 1)
    c.put("b", 2)
    c.put("a", 3)
    c.put("c", 4)
    assert c.get("b") is None
