from solution import apply


def test_rollback():
    start = {"a": 10, "b": 0}
    assert apply(start, [[("a", "b", 5), ("a", "b", 6)], [("a", "b", 3)]]) == (
        {"a": 7, "b": 3},
        [0],
    )
    assert start == {"a": 10, "b": 0}
