from solution import html


def test_escape():
    name = "<b>"
    assert html(t"<p>{name}</p>") == "<p>&lt;b&gt;</p>"
