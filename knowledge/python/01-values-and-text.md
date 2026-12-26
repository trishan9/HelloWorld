---
title: Variables, numbers and f-strings
kind: step
step: 1
tags: [fstring, format, string, number]
source: https://docs.python.org/3/tutorial/introduction.html
---

Indentation marks blocks; there are no braces or semicolons. `/` always gives a float, `//` rounds down.

```python
name, price = "tea", 3.5
qty: int = 4
print(f"{qty} x {name} = {price * qty:.2f}")
print(7 / 2, 7 // 2, 7 % 2, 2**10)
print(name.upper(), len(name), name[0], name[-1], name[::-1])
print(", ".join(["a", "b"]), "a b".split())
```

```output
4 x tea = 14.00
3.5 3 1 1024
TEA 3 t a aet
a, b ['a', 'b']
```
