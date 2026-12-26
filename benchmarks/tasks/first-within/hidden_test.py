import asyncio
import time

from solution import first_success


async def fail():
    raise ValueError


async def slow():
    await asyncio.sleep(0.15)
    raise ValueError


async def ok():
    return "ok"


async def own_timeout():
    raise TimeoutError


def test_shared_deadline():
    start = time.monotonic()
    assert asyncio.run(first_success([slow, slow, slow, ok], 0.2)) == None
    assert (time.monotonic() - start < 0.4) == True


def test_all_fail():
    assert asyncio.run(first_success([fail, fail], 1)) == None
    assert asyncio.run(first_success([], 1)) == None


def test_inner_timeout_is_a_failure():
    assert asyncio.run(first_success([own_timeout, ok], 1)) == "ok"


def test_uses_api():
    assert ("asyncio.timeout" in open("/work/solution.py").read()) == True
