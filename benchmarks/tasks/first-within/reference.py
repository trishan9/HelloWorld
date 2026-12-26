import asyncio


async def first_success(attempts, seconds):
    try:
        async with asyncio.timeout(seconds):
            for attempt in attempts:
                try:
                    return await attempt()
                except Exception:
                    continue
    except TimeoutError:
        pass
    return None
