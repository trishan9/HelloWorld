from solution import decode


def test_plain():
    assert decode("") == ""
    assert decode("xyz") == "xyz"


def test_digits():
    assert decode("12[a]") == "a" * 12


def test_zero():
    assert decode("a0[b]c") == "ac"


def test_bad():
    for text in ["2[a", "a]", "[a]", "3a", "3", "2[a]]", "2[3]"]:
        try:
            decode(text)
        except ValueError:
            continue
        assert False, text
