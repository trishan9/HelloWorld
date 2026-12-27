from solution import decode


def test_nested():
    assert decode("2[a3[b]]c") == "abbbabbbc"
