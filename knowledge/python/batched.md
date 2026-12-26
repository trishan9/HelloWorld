---
title: Split an iterable into chunks with itertools.batched
kind: api
since: '3.12'
tags: [itertools, batched, chunk, group, strict]
source: https://docs.python.org/3/library/itertools.html#itertools.batched
---

`batched(iterable, n)` yields tuples of up to `n` items. Since 3.13, `strict=True` raises `ValueError` if the last batch is short.

```python
from itertools import batched

print(list(batched("ABCDE", 2)))
try:
    list(batched("ABCDE", 2, strict=True))
except ValueError as exc:
    print("ValueError:", exc)
```

```output
[('A', 'B'), ('C', 'D'), ('E',)]
ValueError: batched(): incomplete batch
```
