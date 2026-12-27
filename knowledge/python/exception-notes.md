---
title: Add context to an exception with add_note
kind: api
since: '3.11'
tags: [exception, add_note, __notes__, context, raise, error]
source: https://docs.python.org/3/library/exceptions.html#BaseException.add_note
---

`exc.add_note(text)` adds a line shown under the traceback without changing the type or message. Notes are in `__notes__`, which exists only after the first note. Re-raise with a bare `raise`.

```python
def parse(row):
    try:
        return int(row)
    except ValueError as exc:
        exc.add_note(f"while reading {row!r}")
        raise

try:
    parse("x1")
except ValueError as exc:
    print(exc)
    print(exc.__notes__)
```

```output
invalid literal for int() with base 10: 'x1'
["while reading 'x1'"]
```
