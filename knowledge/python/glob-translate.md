---
title: Turn a glob into a regular expression with glob.translate
kind: api
since: '3.13'
tags: [glob, translate, regex, pattern, recursive, wildcard, hidden]
source: https://docs.python.org/3/library/glob.html#glob.translate
---

`glob.translate(pattern, recursive=False, include_hidden=False, seps=None)` returns a regex string for `re.compile(...).match`. Here `*` never crosses a separator. `**` matches many folders only with `recursive=True`. Dotfiles need `include_hidden=True`.

```python
import glob
import re

one = re.compile(glob.translate("*.txt", seps="/"))
print(bool(one.match("a.txt")), bool(one.match("d/a.txt")), bool(one.match(".a.txt")))
deep = re.compile(glob.translate("src/**/*.py", recursive=True, seps="/"))
print(bool(deep.match("src/x/y/z.py")), bool(deep.match("src/z.py")))
```

```output
True False False
True True
```
