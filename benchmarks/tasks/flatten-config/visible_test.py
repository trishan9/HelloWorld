from solution import flatten, unflatten


def test_simple():
    assert flatten({"a": {"b": 1}, "c": 2}) == {"a.b": 1, "c": 2}
    assert unflatten({"a.b": 1, "c": 2}) == {"a": {"b": 1}, "c": 2}
