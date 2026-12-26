---
title: Run coroutines together with asyncio.TaskGroup
kind: api
since: '3.11'
tags: [asyncio, TaskGroup, create_task, except*, ExceptionGroup, concurrent, async, await]
source: https://docs.python.org/3/library/asyncio-task.html#task-groups
---

Leaving the `async with` block waits for every task. If one fails, the rest are cancelled and the failures arrive in an `ExceptionGroup`; catch them with `except*`. You cannot `return` inside `except*`.

```python
import asyncio

async def double(n):
    if n < 0:
        raise ValueError(n)
    return n * 2

async def main():
    async with asyncio.TaskGroup() as tg:
        tasks = [tg.create_task(double(n)) for n in (1, 2, 3)]
    print([t.result() for t in tasks])
    try:
        async with asyncio.TaskGroup() as tg:
            tg.create_task(double(-1))
    except* ValueError as group:
        print("failed:", [str(e) for e in group.exceptions])

asyncio.run(main())
```

```output
[2, 4, 6]
failed: ['-1']
```
