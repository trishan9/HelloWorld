from solution import top_words


def test_apostrophes():
    assert top_words("don't 'quote' DON'T ' ''", 5) == [("don't", 2), ("quote", 1)]


def test_ties():
    assert top_words("b a c", 2) == [("a", 1), ("b", 1)]


def test_more_than_available():
    assert top_words("a", 9) == [("a", 1)]


def test_empty():
    assert top_words("", 3) == []


def test_numbers_split():
    assert top_words("ab1ab", 3) == [("ab", 2)]


def test_accents():
    assert top_words("Élan élan", 1) == [("élan", 2)]
