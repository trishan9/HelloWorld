---
title: Limit how long async code runs with asyncio.timeout
kind: api
since: '3.11'
tags: [asyncio, timeout, TimeoutError, deadline, cancel, async]
source: https://docs.python.org/3/library/asyncio-task.html#asyncio.timeout
---

Everything inside the block shares one deadline in seconds. Catch `TimeoutError` outside the block, not inside it.

```python
import asyncio

async def main():
    try:
        async with asyncio.timeout(0.01):
            await asyncio.sleep(1)
    except TimeoutError:
        print("too slow")
    async with asyncio.timeout(1) as limit:
        await asyncio.sleep(0)
    print("expired:", limit.expired())

asyncio.run(main())
```

```output
too slow
expired: False
```
