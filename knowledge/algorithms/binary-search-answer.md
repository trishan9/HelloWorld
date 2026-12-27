---
title: Binary search on the answer
kind: recipe
when: The question asks for the smallest or largest number that works, and checking one candidate is easy
tags: [minimum, maximum, capacity, speed, smallest, feasible, binary, search, answer, limit]
source: https://en.wikipedia.org/wiki/Binary_search
---

If a limit works, every larger limit works too, so search over limits instead of arrangements. Write `works(limit)` as a simple greedy check, then find the first limit that passes.

```python
def smallest_capacity(weights, days):
    def works(limit):
        used, load = 1, 0
        for w in weights:
            if load + w > limit:
                used, load = used + 1, 0
            load += w
        return used <= days

    lo, hi = max(weights), sum(weights)
    while lo < hi:
        mid = (lo + hi) // 2
        if works(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo

print(smallest_capacity([1, 2, 3, 4, 5], 2), smallest_capacity([7], 3))
```

```output
9 7
```
