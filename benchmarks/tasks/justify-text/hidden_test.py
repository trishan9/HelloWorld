from solution import justify


def test_left_gaps_get_extra():
    assert justify("a b c d eeeeeeee", 9) == ["a  b  c d", "eeeeeeee"]


def test_empty():
    assert justify("   ", 5) == []


def test_long_word():
    assert justify("hi extraordinary ok", 5) == ["hi", "extraordinary", "ok"]


def test_last_line_plain():
    assert justify("aa bb cc", 20) == ["aa bb cc"]


def test_exact_fit():
    assert justify("ab cd ef gh", 5) == ["ab cd", "ef gh"]
