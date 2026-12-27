import tempfile
from pathlib import Path

from solution import find


def make(*names):
    root = Path(tempfile.mkdtemp())
    for name in names:
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).touch()
    return root


def test_skip():
    root = make("a/x.py", "node/y.py", "a/node/z.py", "node.py")
    assert find(root, "**/*.py", skip={"node"}) == ["a/x.py", "node.py"]


def test_whole_path():
    root = make("a.py", "x/a.py", "x/y/a.py")
    assert find(root, "*.py") == ["a.py"]
    assert find(root, "x/*.py") == ["x/a.py"]
    assert find(root, "x/**/*.py") == ["x/a.py", "x/y/a.py"]


def test_str_root():
    assert find(str(make("a.py")), "*.py") == ["a.py"]


def test_none():
    assert find(make("a.txt"), "*.py") == []


def test_uses_api():
    assert (".walk(" in open("/work/solution.py").read()) == True
