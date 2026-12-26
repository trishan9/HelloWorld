from solution import html


def test_nested():
    inner = t"<i>{'&'}</i>"
    assert html(t"<p>{inner}</p>") == "<p><i>&amp;</i></p>"


def test_list():
    rows = [t"<li>{x}</li>" for x in ("a", "<")]
    assert html(t"<ul>{rows}</ul>") == "<ul><li>a</li><li>&lt;</li></ul>"


def test_number():
    n = 5
    assert html(t"{n}") == "5"


def test_plain():
    assert html(t"<br>") == "<br>"


def test_type():
    try:
        html("<p>")
    except TypeError:
        return
    assert False, "no error"
