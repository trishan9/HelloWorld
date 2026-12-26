from solution import apply


def test_order_inside():
    assert apply({"a": 5, "b": 0, "c": 0}, [[("a", "b", 5), ("b", "c", 5)]]) == (
        {"a": 0, "b": 0, "c": 5},
        [],
    )


def test_no_overdraft_midway():
    assert apply({"a": 0, "b": 5}, [[("a", "b", 1), ("b", "a", 5)]]) == ({"a": 0, "b": 5}, [0])


def test_bad_moves():
    assert apply(
        {"a": 5, "b": 5},
        [[("a", "b", 0)], [("a", "z", 1)], [("z", "a", 1)], [("a", "a", 1)], [("a", "b", -1)]],
    ) == ({"a": 5, "b": 5}, [0, 1, 2, 3, 4])


def test_empty():
    assert apply({"a": 1}, [[]]) == ({"a": 1}, [])
