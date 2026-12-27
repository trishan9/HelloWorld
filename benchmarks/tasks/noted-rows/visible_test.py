from solution import convert, notes


def test_note():
    try:
        convert(["1", "x"], int)
    except ValueError as exc:
        assert notes(exc) == ["row 1: 'x'"]
        return
    assert False, "no error"
