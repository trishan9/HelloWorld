from solution import matches


def test_basic():
    assert matches("*.t?t", "a.txt") == True
    assert matches("[!a-c]x", "bx") == False
