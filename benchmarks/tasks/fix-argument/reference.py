from functools import Placeholder, partial


def fix(fn, index, value):
    if index < 0:
        raise ValueError("index must not be negative")
    return partial(fn, *[Placeholder] * index, value)
