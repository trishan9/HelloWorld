from solution import flatten, unflatten


def test_escape():
    assert flatten({"a.b": {"c": 1}}) == {"a\\.b.c": 1}
    assert unflatten({"a\\.b.c": 1}) == {"a.b": {"c": 1}}


def test_backslash():
    data = {"a\\": {"b": 1}, "\\.": 2}
    assert unflatten(flatten(data)) == data


def test_empty_dict():
    assert flatten({"a": {}}) == {"a": {}}
    assert flatten({}) == {}


def test_conflict():
    for flat in ({"a": 1, "a.b": 2}, {"a.b": 2, "a": 1}):
        try:
            unflatten(flat)
        except ValueError:
            continue
        assert False, flat


def test_lists_kept():
    assert flatten({"a": [{"b": 1}]}) == {"a": [{"b": 1}]}
