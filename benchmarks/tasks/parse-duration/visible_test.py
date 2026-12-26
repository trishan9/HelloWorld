from solution import parse, show


def test_both():
    assert parse("1h30m") == 5400
    assert show(5400) == "1h 30m"
