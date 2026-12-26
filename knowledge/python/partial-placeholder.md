---
title: Skip positional arguments with functools.Placeholder
kind: api
since: '3.14'
tags: [functools, partial, Placeholder, positional, argument, reserve]
source: https://docs.python.org/3/library/functools.html#functools.Placeholder
---

`Placeholder` in `partial` reserves a positional slot to be filled at call time, so you can fix a later argument first. Trailing placeholders are not allowed.

```python
from functools import Placeholder as _
from functools import partial

half = partial(pow, _, 2)
print(half(5))
clean = partial(str.replace, _, "-", " ")
print(clean("a-b-c"))
```

```output
25
a b c
```
