---
title: Binary search for a boundary
kind: recipe
when: The data is sorted, or a yes/no test flips only once, and you want the first position where it holds
tags: [binary, search, sorted, bisect, first, last, insert, position, boundary, logarithmic]
source: https://docs.python.org/3/library/bisect.html
---

Search for a boundary, not a value: keep the answer inside `[lo, hi]`, with `hi` one past the end. Use `hi = mid`, not `mid - 1`, with `while lo < hi`. In Python, `bisect_left` finds the first item >= x and `bisect_right` the first > x.

```python
from bisect import bisect_left, bisect_right

def first_true(lo, hi, test):
    while lo < hi:
        mid = (lo + hi) // 2
        if test(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo

nums = [1, 3, 3, 3, 8]
print(bisect_left(nums, 3), bisect_right(nums, 3) - bisect_left(nums, 3))
print(first_true(0, len(nums), lambda i: nums[i] > 3))
```

```output
1 3
4
```
