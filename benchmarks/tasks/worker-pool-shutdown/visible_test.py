from solution import process


def test_order():
    assert process([3, 1, 2], lambda x: x * 10, 2) == [30, 10, 20]
