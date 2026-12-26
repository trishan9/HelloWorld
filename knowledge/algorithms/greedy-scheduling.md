---
title: 'Greedy: sort, then take what fits'
kind: recipe
when: Taking the locally best choice in the right order can never hurt later, as with earliest finish time
tags: [greedy, activity, selection, earliest, finish, sort, maximum, non, overlapping, deadline]
source: https://en.wikipedia.org/wiki/Activity_selection_problem
---

The sort key is the whole trick: to fit the most activities, sort by **end**, not by start or length. Test a greedy idea against brute force on small random inputs before trusting it; if it fails, use dynamic programming.

```python
from itertools import combinations
from random import Random

def most_talks(talks):
    count, free_at = 0, float("-inf")
    for start, end in sorted(talks, key=lambda t: t[1]):
        if start >= free_at:
            count, free_at = count + 1, end
    return count

def brute(talks):
    ok = lambda c: all(a[1] <= b[0] for a, b in zip(sorted(c), sorted(c)[1:]))
    return max(n for n in range(len(talks) + 1) if any(ok(c) for c in combinations(talks, n)))

print(most_talks([(1, 4), (3, 5), (0, 6), (5, 7)]))
rng = Random(1)
tests = [[(s := rng.randrange(9), s + rng.randint(1, 4)) for _ in range(6)] for _ in range(100)]
print(all(most_talks(t) == brute(t) for t in tests))
```

```output
2
True
```
