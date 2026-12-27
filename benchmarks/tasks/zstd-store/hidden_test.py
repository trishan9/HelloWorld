from solution import pack, unpack


def test_format():
    assert pack({})[:4] == b"\x28\xb5\x2f\xfd"


def test_small():
    assert (len(pack({"k": "x" * 10000})) < 200) == True


def test_bad():
    from compression import zstd

    for blob in (b"junk junk junk", zstd.compress(b"[1]"), zstd.compress(b"{oops")):
        try:
            unpack(blob)
        except ValueError:
            continue
        assert False, blob
