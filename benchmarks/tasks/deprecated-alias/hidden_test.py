import warnings

from solution import alias, is_deprecated


def area(w, h=1):
    return w * h


def test_warns():
    old = alias(area, "get_area")
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        assert old(2, h=3) == 6
    assert [(c.category.__name__, str(c.message)) for c in caught] == [
        ("DeprecationWarning", "get_area is deprecated, use area")
    ]


def test_names():
    assert alias(area, "get_area").__name__ == "get_area"
    assert area.__name__ == "area"


def test_original_untouched():
    alias(area, "get_area")
    assert is_deprecated(area) == None
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        area(1)
    assert len(caught) == 0
