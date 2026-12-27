import tempfile
from pathlib import Path

from solution import find


def make(*names):
    root = Path(tempfile.mkdtemp())
    for name in names:
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).touch()
    return root


def test_basic():
    assert find(make("a.py", "x/b.py", "x/c.txt"), "**/*.py") == ["a.py", "x/b.py"]
