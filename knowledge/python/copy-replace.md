---
title: Copy an object with changes using copy.replace
kind: api
since: '3.13'
tags: [copy, replace, __replace__, immutable, dataclass, namedtuple]
source: https://docs.python.org/3/library/copy.html#copy.replace
---

`copy.replace(obj, **changes)` works on dataclasses, named tuples and `datetime` objects. A class of your own supports it by defining `__replace__(self, /, **changes)`.

```python
import copy
from datetime import date

class Point:
    def __init__(self, x, y):
        self.x, self.y = x, y

    def __replace__(self, /, **changes):
        return Point(**({"x": self.x, "y": self.y} | changes))

moved = copy.replace(Point(1, 2), y=9)
print(moved.x, moved.y)
print(copy.replace(date(2025, 1, 31), month=3))
```

```output
1 9
2025-03-31
```
