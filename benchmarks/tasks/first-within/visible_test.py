import asyncio

from solution import first_success


async def fail():
    raise ValueError


async def ok():
    return "ok"


def test_second():
    assert asyncio.run(first_success([fail, ok], 1)) == "ok"
