---
title: Functions, defaults and generators
kind: step
step: 4
tags: [def, lambda, args, kwargs, yield, generator, default]
source: https://docs.python.org/3/tutorial/controlflow.html#more-on-defining-functions
---

Never use a list or dict as a default value: it is shared between calls. Use `None` and create it inside.

```python
def add(item, bag=None, *, twice=False):
    bag = [] if bag is None else bag
    bag.extend([item, item] if twice else [item])
    return bag

def countdown(n):
    while n > 0:
        yield n
        n -= 1

print(add(1), add(2, twice=True))
print(list(countdown(3)), sum(countdown(4)))
```

```output
[1] [2, 2]
[3, 2, 1] 10
```
