---
title: Run CPU work in parallel with InterpreterPoolExecutor
kind: api
since: '3.14'
tags: [concurrent, futures, interpreter, pool, parallel, cpu, executor, subinterpreter]
source: https://docs.python.org/3/library/concurrent.futures.html#interpreterpoolexecutor
---

Same interface as `ThreadPoolExecutor`, but each worker thread has its own interpreter and lock, so CPU-bound code runs in parallel. Functions and arguments must be picklable and globals are not shared.

```python
from concurrent.futures import InterpreterPoolExecutor
from math import factorial

with InterpreterPoolExecutor(max_workers=2) as pool:
    print(list(pool.map(factorial, [3, 4, 5])))
    print(pool.submit(pow, 2, 8).result())
```

```output
[6, 24, 120]
256
```
