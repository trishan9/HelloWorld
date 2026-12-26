---
title: Dynamic programming, step by step
kind: recipe
when: You want a count, minimum or maximum, and the same smaller question keeps coming back
tags: [dynamic, programming, memo, cache, overlapping, subproblem, recurrence, minimum, count, ways, coin]
source: https://en.wikipedia.org/wiki/Dynamic_programming
---

Write three things first: what `best[i]` means, how it follows from smaller answers, and the base case. Then fill it from small to large. Greedy looks similar but fails when an early choice hurts later: for coins 1, 3, 4 and amount 6 it gives 3 coins instead of 2.

```python
def fewest_coins(amount, coins):
    # best[a] = fewest coins that make exactly a
    best = [0] + [float("inf")] * amount
    for a in range(1, amount + 1):
        for coin in coins:
            if coin <= a:
                best[a] = min(best[a], best[a - coin] + 1)
    return best[amount] if best[amount] != float("inf") else -1

print(fewest_coins(6, [1, 3, 4]), fewest_coins(3, [2]), fewest_coins(0, [5]))
```

```output
2 -1 0
```
