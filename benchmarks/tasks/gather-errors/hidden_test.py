import asyncio

from solution import run_all


async def good(x, delay=0):
    await asyncio.sleep(delay)
    return x


async def bad(exc):
    raise exc


def test_order():
    assert asyncio.run(run_all(good(1, 0.02), good(2))) == ("ok", [1, 2])


def test_failures():
    assert asyncio.run(run_all(bad(ValueError()), bad(KeyError()), good(1))) == (
        "failed",
        ["KeyError", "ValueError"],
    )


def test_cancelled():
    state = []

    async def slow():
        try:
            await asyncio.sleep(5)
        except asyncio.CancelledError:
            state.append("cancelled")
            raise

    async def late():
        await asyncio.sleep(0.01)
        raise OSError()

    assert asyncio.run(run_all(slow(), late())) == ("failed", ["OSError"])
    assert state == ["cancelled"]


def test_none():
    assert asyncio.run(run_all()) == ("ok", [])


def test_uses_api():
    assert ("TaskGroup" in open("/work/solution.py").read()) == True
