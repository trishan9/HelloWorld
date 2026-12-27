---
title: 'Knapsack: choose items under a limit'
kind: recipe
when: You pick items, each at most once, to get the best value within a weight, budget or target sum
tags: [knapsack, subset, sum, budget, weight, value, choose, items, limit, partition]
source: https://en.wikipedia.org/wiki/Knapsack_problem
---

`best[w]` is the best value with capacity w. Go through capacities **downwards** so each item is used at most once; going upwards allows unlimited copies. Time is items x capacity, so it suits small limits.

```python
def best_value(items, capacity):
    best = [0] * (capacity + 1)
    for weight, value in items:
        for w in range(capacity, weight - 1, -1):
            best[w] = max(best[w], best[w - weight] + value)
    return best[capacity]

print(best_value([(3, 4), (4, 5), (2, 3)], 6), best_value([(9, 9)], 6))
```

```output
8 0
```
