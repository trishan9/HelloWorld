from solution import convert, notes


def test_ok():
    assert convert(["1", "2"], int) == [1, 2]


def test_same_object():
    error = KeyError("k")

    def fn(row):
        raise error

    try:
        convert([None], fn)
    except KeyError as exc:
        assert exc is error
        assert exc.args == ("k",)
        assert notes(exc) == ["row 0: None"]
        assert exc.__cause__ == None
        return
    assert False, "no error"


def test_keeps_existing():
    def fn(row):
        exc = ValueError("v")
        exc.add_note("first")
        raise exc

    try:
        convert([1], fn)
    except ValueError as exc:
        assert notes(exc) == ["first", "row 0: 1"]


def test_no_notes():
    assert notes(ValueError()) == []
