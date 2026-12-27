from solution import steps


def test_simple():
    assert steps(["S.E"]) == 2


def test_key():
    assert steps(["a.S.A.E"]) == 8
