---
title: Template strings (t-strings)
kind: api
since: '3.14'
tags: [template, tstring, t-string, interpolation, string.templatelib, Template, escape, render]
source: https://docs.python.org/3/library/string.templatelib.html
---

`t"..."` looks like an f-string but gives a `Template`, not a `str`, so you decide how values are rendered. Iterating yields `str` parts and `Interpolation` objects. An `Interpolation` has `.value`, `.expression` (source text), `.conversion` (`'r'`, `'s'`, `'a'` or `None`) and `.format_spec` (a string).

```python
from string.templatelib import Interpolation, Template

def shout(template: Template) -> str:
    out = []
    for part in template:
        if isinstance(part, Interpolation):
            out.append(format(part.value, part.format_spec).upper())
        else:
            out.append(part)
    return "".join(out)

name, n = "ana", 3.14159
print(shout(t"hi {name}, pi is {n:.2f}"))
t = t"hi {name!r}"
print(t.strings, t.values, t.interpolations[0].expression, t.interpolations[0].conversion)
```

```output
hi ANA, pi is 3.14
('hi ', '') ('ana',) name r
```
