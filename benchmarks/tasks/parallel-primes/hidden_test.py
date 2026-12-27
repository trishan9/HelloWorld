from solution import count_primes


def test_empty():
    assert count_primes([]) == []


def test_edges():
    assert count_primes([(2, 3), (0, 2), (5, 5)]) == [1, 0, 0]


def test_bigger():
    assert count_primes([(0, 1000), (1000, 2000)], workers=3) == [168, 135]


def test_uses_api():
    assert ("InterpreterPoolExecutor" in open("/work/solution.py").read()) == True
