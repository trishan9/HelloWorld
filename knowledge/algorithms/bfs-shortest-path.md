---
title: Breadth-first search for fewest steps
kind: recipe
when: Every step costs the same and you want the shortest route in a grid, graph or puzzle
tags: [bfs, breadth, first, shortest, path, fewest, steps, grid, maze, graph, queue, level]
source: https://en.wikipedia.org/wiki/Breadth-first_search
---

Use a `deque` and mark a place as seen when you **add** it, not when you take it out, or it is queued many times. If moves depend on more than the position (energy left, items held), the thing you mark is the whole state, such as `(row, col, energy)`.

```python
from collections import deque

def fewest_jumps(start, goal, jumps, limit=100):
    queue, seen = deque([(start, 0)]), {start}
    while queue:
        place, steps = queue.popleft()
        if place == goal:
            return steps
        for jump in jumps:
            after = place + jump
            if 0 <= after <= limit and after not in seen:
                seen.add(after)
                queue.append((after, steps + 1))
    return -1

print(fewest_jumps(0, 7, [5, -3]), fewest_jumps(0, 7, [2, 4]))
```

```output
3 -1
```
