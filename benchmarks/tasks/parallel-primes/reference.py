from concurrent.futures import InterpreterPoolExecutor


def count(pair):
    start, stop = pair
    return sum(all(n % d for d in range(2, int(n**0.5) + 1)) for n in range(max(start, 2), stop))


def count_primes(ranges, workers=2):
    if not ranges:
        return []
    with InterpreterPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(count, ranges))
