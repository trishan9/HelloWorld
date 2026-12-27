---
title: Exceptions, files and JSON
kind: step
step: 6
tags: [try, except, raise, with, open, json, pathlib, file]
source: https://docs.python.org/3/tutorial/errors.html
---

Catch specific exceptions, not bare `except:`. `with` closes the file even if an error happens.

```python
import json
from pathlib import Path

def load_port(path):
    try:
        port = json.loads(Path(path).read_text())["port"]
    except FileNotFoundError:
        return 8080
    except (KeyError, json.JSONDecodeError) as exc:
        raise ValueError("bad config") from exc
    return port

print(load_port("/tmp/missing.json"))
with open("/tmp/c.json", "w") as f:
    json.dump({"port": 9000}, f)
print(load_port("/tmp/c.json"))
```

```output
8080
9000
```
