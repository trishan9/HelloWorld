from solution import Emitter


def test_on_and_remove():
    e, seen = Emitter(), []
    off = e.on("x", seen.append)
    assert e.emit("x", 1) == 1
    off()
    assert e.emit("x", 2) == 0
    assert seen == [1]
