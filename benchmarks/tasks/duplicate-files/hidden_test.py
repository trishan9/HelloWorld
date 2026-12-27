from pathlib import Path

from solution import duplicates


def setup():
    for name, data in {
        "d1": b"x",
        "d2": b"y",
        "d3": b"x",
        "d4": b"y",
        "d5": b"",
        "d6": b"x\r\n",
    }.items():
        Path("/tmp/" + name).write_bytes(data)


def test_groups():
    setup()
    assert duplicates([Path("/tmp/d4"), "/tmp/d3", "/tmp/d2", "/tmp/d1", "/tmp/d5", "/tmp/d6"]) == [
        ["/tmp/d1", "/tmp/d3"],
        ["/tmp/d2", "/tmp/d4"],
    ]


def test_same_path():
    setup()
    assert duplicates(["/tmp/d1", "/tmp/d1"]) == []


def test_empty():
    assert duplicates([]) == []


def test_uses_api():
    assert ("file_digest" in open("/work/solution.py").read()) == True
