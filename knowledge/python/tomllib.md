---
title: Read TOML files with tomllib
kind: api
since: '3.11'
tags: [tomllib, toml, config, parse, loads, TOMLDecodeError, pyproject]
source: https://docs.python.org/3/library/tomllib.html
---

`tomllib.loads` takes a `str`; `tomllib.load` takes a file opened in **binary** mode. Tables become dicts and dates become `datetime` objects. It cannot write TOML.

```python
import tomllib

doc = tomllib.loads('''
title = "app"
[server]
port = 8000
released = 2025-10-07
''')
print(doc["server"]["port"], doc["server"]["released"].year)
try:
    tomllib.loads("port = ")
except tomllib.TOMLDecodeError:
    print("TOMLDecodeError")
```

```output
8000 2025
TOMLDecodeError
```
