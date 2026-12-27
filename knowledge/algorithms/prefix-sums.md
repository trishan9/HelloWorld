---
title: Prefix sums for range totals
kind: recipe
when: You need many range totals, or the number of contiguous parts with a given sum, including negative numbers
tags: [prefix, sum, range, total, subarray, cumulative, accumulate, difference]
source: https://en.wikipedia.org/wiki/Prefix_sum
---

`prefix[j] - prefix[i]` is the sum of items i to j-1. To count parts with sum k, ask how many earlier prefixes equal `current - k`. Start with one empty prefix of 0, or parts that begin at index 0 are missed.

```python
from itertools import accumulate

def count_parts_with_sum(nums, k):
    seen, total, found = {0: 1}, 0, 0
    for n in nums:
        total += n
        found += seen.get(total - k, 0)
        seen[total] = seen.get(total, 0) + 1
    return found

prefix = [0, *accumulate([3, 1, 4, 1])]
print(prefix, prefix[3] - prefix[1])
print(count_parts_with_sum([1, -1, 2, 1], 3))
```

```output
[0, 3, 4, 8, 9] 5
2
```
