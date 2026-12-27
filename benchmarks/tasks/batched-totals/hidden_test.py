from solution import batch_totals


def test_exact():
    assert batch_totals(iter(range(6)), 3, exact=True) == [3, 12]
    try:
        batch_totals([1, 2, 3], 2, exact=True)
    except ValueError:
        return
    assert False, "no error"


def test_empty():
    assert batch_totals([], 4) == []


def test_uses_api():
    assert ("batched" in open("/work/solution.py").read()) == True
