from solution import count_primes


def test_small():
    assert count_primes([(0, 10), (10, 20)]) == [4, 4]
