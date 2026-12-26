---
title: Flood fill to count connected areas
kind: recipe
when: You count or measure connected regions in a grid, or everything reachable from one place
tags: [flood, fill, island, region, area, connected, component, dfs, grid, reachable]
source: https://en.wikipedia.org/wiki/Flood_fill
---

Start from each unvisited cell and visit its whole region before moving on. Use your own stack: Python's recursion limit is about 1000, so recursive versions fail on big grids. Check bounds before reading, because `grid[-1]` is valid in Python.

```python
def region_sizes(grid, wanted="#"):
    cells = {(r, c) for r, row in enumerate(grid) for c, x in enumerate(row) if x == wanted}
    sizes = []
    while cells:
        stack, size = [cells.pop()], 0
        while stack:
            r, c = stack.pop()
            size += 1
            for near in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if near in cells:
                    cells.remove(near)
                    stack.append(near)
        sizes.append(size)
    return sorted(sizes)

print(region_sizes(["##.", "..#", "#.#"]))
```

```output
[1, 2, 2]
```
