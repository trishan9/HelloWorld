from solution import from_roman, to_roman


def test_round_trip():
    assert to_roman(1994) == "MCMXCIV"
    assert from_roman("MCMXCIV") == 1994
