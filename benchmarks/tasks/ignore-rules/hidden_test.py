from solution import Ignore


def test_recursive():
    rules = Ignore(["src/**/*.tmp"])
    assert [rules.ignored(p) for p in ("src/a.tmp", "src/x/y/a.tmp", "a.tmp")] == [
        True,
        True,
        False,
    ]


def test_folder():
    rules = Ignore(["build/"])
    assert [rules.ignored(p) for p in ("build/a", "build/x/.b", "build", "x/build/a")] == [
        True,
        True,
        False,
        False,
    ]


def test_hidden():
    assert Ignore(["*"]).ignored(".env") == True


def test_order():
    assert Ignore(["!a.txt", "*.txt"]).ignored("a.txt") == True


def test_comments():
    assert Ignore(["", "# *", "#*"]).ignored("#x") == False


def test_none():
    assert Ignore([]).ignored("a") == False
