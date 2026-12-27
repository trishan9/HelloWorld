import threading
import time

from solution import process


def test_empty():
    assert process([], str, 3) == []


def test_error():
    def boom(x):
        if x == 1:
            raise KeyError("bad")
        return x

    try:
        process([1, 2, 3], boom, 1)
    except KeyError:
        return
    assert False, "no error"


def test_stops_early():
    seen = []

    def boom(x):
        seen.append(x)
        time.sleep(0.01)
        raise RuntimeError(x)

    try:
        process(range(200), boom, 2)
    except RuntimeError:
        pass
    assert (len(seen) < 50) == True


def test_no_threads_left():
    before = threading.active_count()
    process(range(20), str, 4)
    assert threading.active_count() == before


def test_parallel():
    barrier = threading.Barrier(3, timeout=3)
    assert process([1, 2, 3], lambda x: (barrier.wait(), x)[1], 3) == [1, 2, 3]


def test_uses_api():
    assert (".shutdown(" in open("/work/solution.py").read()) == True
