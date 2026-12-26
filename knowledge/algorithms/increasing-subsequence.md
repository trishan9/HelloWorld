---
title: Longest increasing subsequence
kind: recipe
when: You want the longest chain of items that keep growing, in order but not necessarily adjacent
tags: [longest, increasing, subsequence, lis, chain, nested, envelopes, bisect, patience]
source: https://en.wikipedia.org/wiki/Longest_increasing_subsequence
---

`tails[k]` is the smallest possible end of a chain of length k+1. Replace the first tail >= x, or append. The length is right, but `tails` itself is not a real chain. Use `bisect_right` if equal items may follow each other. O(n log n).

```python
from bisect import bisect_left

def longest_chain(nums):
    tails = []
    for x in nums:
        i = bisect_left(tails, x)
        tails[i:i + 1] = [x]
    return len(tails)

print(longest_chain([10, 9, 2, 5, 3, 7, 101, 18]), longest_chain([7, 7]), longest_chain([]))
```

```output
4 1 0
```
