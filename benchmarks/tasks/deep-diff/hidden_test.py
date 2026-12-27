from solution import diff


def test_same():
    assert diff({"a": [1, {"b": None}]}, {"a": [1, {"b": None}]}) == []


def test_add_nested():
    assert diff({"a": {}}, {"a": {"x": {"y": 1}}}) == [("add", ("a", "x"), None, {"y": 1})]


def test_types():
    assert diff([1], [True]) == [("change", (0,), 1, True)]
    assert diff([1], [1.0]) == [("change", (0,), 1, 1.0)]
    assert diff({"a": []}, {"a": {}}) == [("change", ("a",), [], {})]


def test_root():
    assert diff(1, 2) == [("change", (), 1, 2)]


def test_none_value():
    assert diff({"a": None}, {}) == [("remove", ("a",), None, None)]
    assert diff({}, {"a": None}) == [("add", ("a",), None, None)]


def test_order():
    assert [d[1] for d in diff({}, {"b": 1, "a": 1})] == [("a",), ("b",)]
