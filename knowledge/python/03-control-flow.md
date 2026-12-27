---
title: Loops, conditions and match
kind: step
step: 3
tags: [if, for, while, enumerate, zip, match, pattern]
source: https://docs.python.org/3/tutorial/controlflow.html
---

`range(n)` stops before `n`. Use `enumerate` for indexes and `zip` to walk two lists together.

```python
def describe(event):
    match event:
        case {"type": "move", "x": x, "y": y}:
            return f"move to {x},{y}"
        case [first, *rest]:
            return f"{first} then {len(rest)} more"
        case None:
            return "nothing"
        case _:
            return "unknown"

for i, (event, tag) in enumerate(zip([{"type": "move", "x": 1, "y": 2}, [5, 6, 7], None], "abc")):
    print(i, tag, describe(event))
```

```output
0 a move to 1,2
1 b 5 then 2 more
2 c nothing
```
