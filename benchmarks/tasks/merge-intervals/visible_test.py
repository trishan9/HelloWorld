from solution import merge


def test_same_label():
    assert merge([(5, 7, "a"), (1, 3, "a"), (3, 4, "a")]) == [(1, 4, "a"), (5, 7, "a")]


def test_different_labels():
    assert merge([(1, 5, "a"), (2, 3, "b")]) == [(1, 5, "a"), (2, 3, "b")]
