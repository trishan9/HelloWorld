from solution import merge


def test_empty():
    assert merge([]) == []


def test_interleaved():
    assert merge([(1, 10, "a"), (2, 3, "b"), (4, 12, "a"), (3, 5, "b")]) == [
        (1, 12, "a"),
        (2, 5, "b"),
    ]


def test_contained():
    assert merge([(1, 10, "a"), (2, 3, "a"), (4, 5, "a")]) == [(1, 10, "a")]


def test_sort_ties():
    assert merge([(1, 5, "b"), (1, 5, "a"), (1, 2, "c")]) == [(1, 2, "c"), (1, 5, "a"), (1, 5, "b")]


def test_input_unchanged():
    data = [(3, 4, "a"), (1, 3, "a")]
    merge(data)
    assert data == [(3, 4, "a"), (1, 3, "a")]
