from solution import from_roman, to_roman


def fails(f, x):
    try:
        f(x)
    except ValueError:
        return True
    return False


def test_all():
    assert [from_roman(to_roman(n)) for n in range(1, 4000)] == list(range(1, 4000))


def test_bad_text():
    for text in ["", "IIII", "IC", "VX", "iv", "ABC", "IXI", "MMMM"]:
        assert fails(from_roman, text) == True, text


def test_bad_numbers():
    for n in [0, -1, 4000]:
        assert fails(to_roman, n) == True, n
