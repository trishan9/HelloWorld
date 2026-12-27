from solution import diff


def test_mixed():
    assert diff({"a": 1, "b": [1, 2]}, {"a": 2, "b": [1]}) == [
        ("change", ("a",), 1, 2),
        ("remove", ("b", 1), 2, None),
    ]
