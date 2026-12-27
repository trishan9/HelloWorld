from solution import evaluate


def test_basic():
    assert evaluate("1 + 2 * 3") == 7


def test_power():
    assert evaluate("-2^2") == -4
    assert evaluate("2^3^2") == 512
