from solution import parse_line


def test_quotes():
    assert parse_line('a,"b,c",d') == ["a", "b,c", "d"]


def test_escaped():
    assert parse_line('"say ""hi"""') == ['say "hi"']
