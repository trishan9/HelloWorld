from solution import pack, unpack


def test_round_trip():
    assert unpack(pack({"a": [1, "é"]})) == {"a": [1, "é"]}
