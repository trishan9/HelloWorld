from pathlib import Path

from solution import duplicates


def test_basic():
    for name, data in {"a": b"1", "b": b"2", "c": b"1"}.items():
        Path("/tmp/" + name).write_bytes(data)
    assert duplicates(["/tmp/a", "/tmp/b", "/tmp/c"]) == [["/tmp/a", "/tmp/c"]]
