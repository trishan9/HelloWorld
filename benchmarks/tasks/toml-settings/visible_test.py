from pathlib import Path

from solution import load


def test_merge():
    Path("/tmp/a.toml").write_text("[db]\nport = 1\n")
    assert load("/tmp/a.toml", {"db": {"port": 0, "host": "h"}}) == {"db": {"port": 1, "host": "h"}}
