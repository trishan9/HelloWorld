---
title: Backtracking to list every option
kind: recipe
when: You must produce all combinations, permutations or valid placements
tags: [backtracking, permutation, combination, subset, generate, all, choose, recursion, puzzle]
source: https://en.wikipedia.org/wiki/Backtracking
---

Choose, explore, undo. Save a **copy** of the path (`path[:]`), because the list keeps changing. Stop a branch as soon as it cannot succeed. If you only need a count or a best value, use dynamic programming instead.

```python
def combinations_to(target, options):
    options, found = sorted(options), []

    def explore(start, left, path):
        if left == 0:
            found.append(path[:])
            return
        for i in range(start, len(options)):
            if options[i] > left:
                break
            path.append(options[i])
            explore(i, left - options[i], path)
            path.pop()

    explore(0, target, [])
    return found

print(combinations_to(7, [2, 3, 7]))
```

```output
[[2, 2, 3], [7]]
```
