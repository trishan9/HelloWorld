from solution import Limiter


def test_users_separate():
    r = Limiter(1, 10)
    assert r.allow("a", 0) == True
    assert r.allow("b", 0) == True


def test_rejected_not_counted():
    r = Limiter(1, 10)
    assert [r.allow("a", t) for t in (0, 5, 9, 10)] == [True, False, False, True]


def test_retry():
    r = Limiter(2, 10)
    assert r.retry_after("a", 0) == 0
    r.allow("a", 0)
    r.allow("a", 4)
    assert r.retry_after("a", 6) == 4
    assert r.retry_after("a", 10) == 0


def test_retry_does_not_consume():
    r = Limiter(1, 10)
    r.retry_after("a", 0)
    assert r.allow("a", 0) == True


def test_zero_limit():
    assert Limiter(0, 10).allow("a", 0) == False
