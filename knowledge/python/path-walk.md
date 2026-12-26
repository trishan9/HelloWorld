---
title: Walk folders and match paths with pathlib
kind: api
since: '3.12'
tags: [pathlib, Path, walk, full_match, glob, directory, recursive, files]
source: https://docs.python.org/3/library/pathlib.html#pathlib.Path.walk
---

`Path.walk()` yields `(folder, dirnames, filenames)`. Edit `dirnames` in place to skip folders or fix the order. Since 3.13, `full_match` tests the whole path and understands `**`.

```python
from pathlib import Path, PurePath

root = Path("/tmp/demo")
(root / "a" / ".git").mkdir(parents=True)
(root / "a" / "x.py").touch()
(root / "a" / ".git" / "config").touch()
for folder, dirs, files in root.walk():
    dirs[:] = sorted(d for d in dirs if not d.startswith("."))
    for name in sorted(files):
        print((folder / name).relative_to(root))
print(PurePath("src/a/b.py").full_match("src/**/*.py"))
```

```output
a/x.py
True
```
