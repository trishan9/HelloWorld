from solution import split


def test_fraction_order():
    assert split(10, [1, 2, 4]) == [1, 3, 6]


def test_zero_weight():
    assert split(5, [0, 1, 1]) == [0, 3, 2]


def test_large():
    assert split(10**18 + 1, [1, 1]) == [5 * 10**17 + 1, 5 * 10**17]


def test_zero_total():
    assert split(0, [1, 2]) == [0, 0]


def test_bad():
    for weights in ([], [0, 0]):
        try:
            split(5, weights)
        except ValueError:
            continue
        assert False, weights
