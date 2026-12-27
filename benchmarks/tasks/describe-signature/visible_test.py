from solution import field_types, unresolved


class A:
    x: int
    y: Missing


def test_types():
    assert field_types(A) == {"x": "int", "y": "Missing"}


def test_unresolved():
    assert unresolved(A) == ["y"]
