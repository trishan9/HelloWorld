from solution import top_words


def test_basic():
    assert top_words("The cat. The dog!", 2) == [("the", 2), ("cat", 1)]
