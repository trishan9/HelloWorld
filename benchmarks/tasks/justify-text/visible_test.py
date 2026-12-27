from solution import justify


def test_example():
    assert justify("the quick brown fox jumps", 11) == ["the   quick", "brown   fox", "jumps"]
