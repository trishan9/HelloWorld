from solution import fix


def test_basic():
    assert fix(pow, 1, 3)(2) == 8
