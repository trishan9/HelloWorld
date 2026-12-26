from solution import parse, show


def test_parse_more():
    assert parse("1w 2d 3h 4m 5s") == 788645
    assert parse("90s") == 90
    assert parse("0s") == 0


def test_bad():
    for text in ["", " ", "5", "1m1h", "1h1h", "1x", "1.5h", "-1h", "h", "1 h"]:
        try:
            parse(text)
        except ValueError:
            continue
        assert False, text


def test_show():
    assert show(0) == "0s"
    assert show(604800) == "1w"
    assert show(788645) == "1w 2d 3h 4m 5s"


def test_round_trip():
    assert [parse(show(n)) for n in range(0, 200000, 997)] == list(range(0, 200000, 997))
