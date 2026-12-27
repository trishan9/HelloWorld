import functools

from solution import fix


def join(*args):
    return "".join(args)


def test_first():
    assert fix(join, 0, "a")("b", "c") == "abc"


def test_middle():
    assert fix(join, 2, "c")("a", "b", "d") == "abcd"


def test_type():
    assert isinstance(fix(join, 1, "b"), functools.partial) == True


def test_twice():
    f = fix(fix(join, 1, "b"), 0, "a")
    assert f("c") == "abc"
    g = fix(fix(join, 1, "b"), 1, "c")
    assert g("a") == "abc"


def test_negative():
    try:
        fix(join, -1, "x")
    except ValueError:
        return
    assert False, "no error"
