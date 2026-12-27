import random
import statistics

from solution import Median


def test_even():
    m = Median()
    m.add(1)
    m.add(4)
    assert m.value() == 2.5


def test_random():
    rng, m, seen = random.Random(1), Median(), []
    for _ in range(300):
        x = rng.randint(-50, 50)
        m.add(x)
        seen.append(x)
        assert m.value() == statistics.median(seen)


def test_empty():
    try:
        Median().value()
    except ValueError:
        return
    assert False, "no error"


def test_uses_api():
    assert ("_max(" in open("/work/solution.py").read()) == True
