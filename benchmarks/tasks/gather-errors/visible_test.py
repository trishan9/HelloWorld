import asyncio

from solution import run_all


async def good(x):
    return x


def test_ok():
    assert asyncio.run(run_all(good(1), good(2))) == ("ok", [1, 2])
