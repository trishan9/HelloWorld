from itertools import batched


def batch_totals(numbers, size, exact=False):
    return [sum(group) for group in batched(numbers, size, strict=exact)]
