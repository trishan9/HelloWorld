---
title: Catch length mismatches with strict zip and map
kind: api
since: '3.14'
tags: [zip, map, strict, length, mismatch, ValueError, parallel, iterables]
source: https://docs.python.org/3/library/functions.html#map
---

By default `zip` and `map` stop at the shortest input and hide the mismatch. `strict=True` raises `ValueError` instead (`zip` since 3.10, `map` since 3.14).

```python
print(list(map(pow, [2, 3], [3, 2], strict=True)))
try:
    list(map(pow, [2, 3], [3], strict=True))
except ValueError as exc:
    print("ValueError:", exc)
```

```output
[8, 9]
ValueError: map() argument 2 is shorter than argument 1
```
