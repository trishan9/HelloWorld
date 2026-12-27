---
title: Monotonic stack for the next greater item
kind: recipe
when: For each item you need the nearest larger or smaller one to its left or right
tags: [monotonic, stack, next, greater, smaller, nearest, temperature, histogram]
source: https://en.wikipedia.org/wiki/All_nearest_smaller_values
---

Keep indexes of items still waiting for an answer. When a larger item arrives, it answers every smaller one on top of the stack. Each index is pushed and popped once: O(n), not O(n²).

```python
def days_until_warmer(temps):
    wait, open_days = [0] * len(temps), []
    for day, t in enumerate(temps):
        while open_days and temps[open_days[-1]] < t:
            earlier = open_days.pop()
            wait[earlier] = day - earlier
        open_days.append(day)
    return wait

print(days_until_warmer([70, 71, 69, 72, 72]))
```

```output
[1, 2, 1, 0, 0]
```
