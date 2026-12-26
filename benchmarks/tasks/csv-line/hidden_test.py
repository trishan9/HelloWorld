from solution import parse_line


def test_empty_fields():
    assert parse_line("") == [""]
    assert parse_line(",a,") == ["", "a", ""]
    assert parse_line('"",""') == ["", ""]


def test_spaces():
    assert parse_line(" a , b") == [" a ", " b"]


def test_quote_inside_plain():
    assert parse_line('a"b,c') == ['a"b', "c"]


def test_bad():
    for text in ['"abc', '"a"b', '"a" ,b']:
        try:
            parse_line(text)
        except ValueError:
            continue
        assert False, text
