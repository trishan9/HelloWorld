---
title: Generic functions and classes with [T] syntax
kind: api
since: '3.12'
tags: [generic, type, parameter, TypeVar, alias, typing, __type_params__, bound, class]
source: https://docs.python.org/3/reference/compound_stmts.html#type-parameter-lists
---

Write type parameters in square brackets instead of creating a `TypeVar`. `T: int` sets a bound, `T = int` a default (3.13). `type Name = ...` makes a lazy alias whose target is `.__value__`.

```python
class Box[T]:
    def __init__(self, item: T) -> None:
        self.item = item

def first[T](items: list[T]) -> T:
    return items[0]

type Pair[T] = tuple[T, T]

print(Box("x").item, first([4, 5]))
print(Box.__type_params__, Pair.__value__)
```

```output
x 4
(T,) tuple[T, T]
```
