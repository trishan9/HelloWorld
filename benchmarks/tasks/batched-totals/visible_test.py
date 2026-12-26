from solution import batch_totals


def test_basic():
    assert batch_totals([1, 2, 3, 4, 5], 2) == [3, 7, 5]
