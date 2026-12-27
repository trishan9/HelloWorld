import asyncio


async def run_all(*coros):
    try:
        async with asyncio.TaskGroup() as group:
            tasks = [group.create_task(c) for c in coros]
    except ExceptionGroup as failed:
        return "failed", sorted(type(e).__name__ for e in failed.exceptions)
    return "ok", [t.result() for t in tasks]
