from solution import Emitter


def test_once():
    e, seen = Emitter(), []
    e.once("x", seen.append)
    e.emit("x", 1)
    e.emit("x", 2)
    assert seen == [1]


def test_duplicates():
    e, seen = Emitter(), []
    off = e.on("x", seen.append)
    e.on("x", seen.append)
    off()
    off()
    assert e.emit("x", 1) == 1


def test_add_during_emit():
    e, seen = Emitter(), []
    e.on("x", lambda: e.on("x", lambda: seen.append("late")))
    assert e.emit("x") == 1
    assert seen == []


def test_remove_during_emit():
    e, seen = Emitter(), []
    offs = []
    e.on("x", lambda: offs[0]())
    offs.append(e.on("x", lambda: seen.append(1)))
    assert e.emit("x") == 2
    assert e.emit("x") == 1


def test_once_reentrant():
    e, seen = Emitter(), []

    def fn():
        seen.append(1)
        if len(seen) < 5:
            e.emit("x")

    e.once("x", fn)
    e.emit("x")
    assert seen == [1]


def test_unknown():
    assert Emitter().emit("nope") == 0


def test_order():
    e, seen = Emitter(), []
    e.on("x", lambda: seen.append("a"))
    e.once("x", lambda: seen.append("b"))
    e.on("x", lambda: seen.append("c"))
    e.emit("x")
    assert seen == ["a", "b", "c"]
