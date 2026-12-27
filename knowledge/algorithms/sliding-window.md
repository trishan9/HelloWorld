---
title: Sliding window over a run of items
kind: recipe
when: You want the longest, shortest or best contiguous part of a list or string that meets a condition
tags: [sliding, window, substring, subarray, contiguous, longest, shortest, consecutive]
source: https://usaco.guide/gold/sliding-window
---

Grow the right edge one item at a time. While the window breaks the rule, shrink it from the left. Each item enters and leaves once, so time is O(n). It needs a rule that shrinking can repair; with negative numbers in a sum, use prefix sums instead.

```python
def longest_with_k_kinds(text, k):
    counts, left, best = {}, 0, 0
    for right, ch in enumerate(text):
        counts[ch] = counts.get(ch, 0) + 1
        while len(counts) > k:
            counts[text[left]] -= 1
            if counts[text[left]] == 0:
                del counts[text[left]]
            left += 1
        best = max(best, right - left + 1)
    return best

print(longest_with_k_kinds("eceba", 2), longest_with_k_kinds("", 2))
```

```output
3 0
```
