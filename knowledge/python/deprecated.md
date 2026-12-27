---
title: Mark functions as deprecated with warnings.deprecated
kind: api
since: '3.13'
tags: [warnings, deprecated, decorator, DeprecationWarning, __deprecated__]
source: https://docs.python.org/3/library/warnings.html#warnings.deprecated
---

Calling the decorated object emits a `DeprecationWarning` and type checkers flag it. The message is stored in `__deprecated__`. Pass `category=` to use another warning class, or `category=None` for no runtime warning.

```python
import warnings

@warnings.deprecated("use new_area() instead")
def area(w, h):
    return w * h

with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    print(area(2, 3))
print(caught[0].category.__name__, caught[0].message)
print(area.__deprecated__)
```

```output
6
DeprecationWarning use new_area() instead
use new_area() instead
```
