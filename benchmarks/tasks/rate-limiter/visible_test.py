from solution import Limiter


def test_window():
    r = Limiter(2, 10)
    assert [r.allow("a", t) for t in (0, 1, 2, 10)] == [True, True, False, True]
