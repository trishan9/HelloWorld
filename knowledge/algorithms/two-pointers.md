---
title: Two pointers from both ends
kind: recipe
when: The input is sorted, or you compare a sequence with its own reverse, and want O(1) extra memory
tags: [two, pointers, sorted, pair, palindrome, reverse, in, place, converge]
source: https://en.wikipedia.org/wiki/3SUM
---

Start at both ends and move the pointer that can improve the result: total too small, move left up; too big, move right down. Skip equal neighbours to avoid duplicate answers. Time O(n) once sorted.

```python
def triples_summing_to_zero(nums):
    nums, out = sorted(nums), []
    for i, first in enumerate(nums):
        if i and first == nums[i - 1]:
            continue
        lo, hi = i + 1, len(nums) - 1
        while lo < hi:
            total = first + nums[lo] + nums[hi]
            if total == 0:
                out.append((first, nums[lo], nums[hi]))
                lo += 1
                while lo < hi and nums[lo] == nums[lo - 1]:
                    lo += 1
            elif total < 0:
                lo += 1
            else:
                hi -= 1
    return out

print(triples_summing_to_zero([-1, 0, 1, 2, -1, -4]))
```

```output
[(-1, -1, 2), (-1, 0, 1)]
```
