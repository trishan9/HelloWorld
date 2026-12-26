from solution import alias, is_deprecated


def area(w, h=1):
    return w * h


def test_message():
    assert is_deprecated(alias(area, "get_area")) == "get_area is deprecated, use area"
