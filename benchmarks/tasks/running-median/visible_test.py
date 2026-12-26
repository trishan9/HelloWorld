from solution import Median


def test_basic():
    m = Median()
    for x in (5, 1, 3):
        m.add(x)
    assert m.value() == 3
