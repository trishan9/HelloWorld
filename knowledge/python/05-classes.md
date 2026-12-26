---
title: Dataclasses and methods
kind: step
step: 5
tags: [class, dataclass, property, object, frozen]
source: https://docs.python.org/3/library/dataclasses.html
---

`@dataclass` writes `__init__`, `__repr__` and `__eq__`. Mutable defaults need `field(default_factory=...)`.

```python
from dataclasses import dataclass, field

@dataclass
class Cart:
    owner: str
    items: list[float] = field(default_factory=list)

    def add(self, price: float) -> None:
        self.items.append(price)

    @property
    def total(self) -> float:
        return sum(self.items)

cart = Cart("ana")
cart.add(2.5)
cart.add(4)
print(cart, cart.total, cart == Cart("ana", [2.5, 4]))
```

```output
Cart(owner='ana', items=[2.5, 4]) 6.5 True
```
