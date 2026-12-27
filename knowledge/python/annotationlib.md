---
title: Read annotations safely with annotationlib
kind: api
since: '3.14'
tags: [annotationlib, get_annotations, Format, FORWARDREF, STRING, annotations, type, hints, lazy]
source: https://docs.python.org/3/library/annotationlib.html
---

Annotations are now evaluated only when read, so undefined names fail late. `get_annotations(obj, format=...)` takes `Format.VALUE` (may raise `NameError`), `Format.FORWARDREF` (unknown names become `ForwardRef`) or `Format.STRING` (source text).

```python
from annotationlib import Format, get_annotations

def save(item: Missing, count: int) -> bool: ...

print(get_annotations(save, format=Format.STRING))
print(type(get_annotations(save, format=Format.FORWARDREF)["item"]).__name__)
try:
    get_annotations(save, format=Format.VALUE)
except NameError as exc:
    print("NameError:", exc)
```

```output
{'item': 'Missing', 'count': 'int', 'return': 'bool'}
ForwardRef
NameError: name 'Missing' is not defined
```
