from solution import field_types, unresolved


class B:
    z: Nope
    a: list[int]
    b: Gone
    c: str = "x"


class C:
    pass


def test_types():
    assert field_types(B) == {"z": "Nope", "a": "list[int]", "b": "Gone", "c": "str"}


def test_unresolved():
    assert unresolved(B) == ["b", "z"]


def test_none():
    assert field_types(C) == {}
    assert unresolved(C) == []
