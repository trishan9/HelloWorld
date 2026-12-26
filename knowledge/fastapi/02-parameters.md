---
title: Path and query parameters
kind: step
step: 2
tags: [path, query, parameter, validation, Query, int, default]
source: https://fastapi.tiangolo.com/tutorial/query-params/
---

Names in the path are path parameters; other simple arguments are query parameters. Type hints convert and validate, and bad input gets a 422 response. Declare fixed paths before `/items/{id}`.

```python
from typing import Annotated

from fastapi import FastAPI, Query
from fastapi.testclient import TestClient

app = FastAPI()

@app.get("/items/{item_id}")
def read(item_id: int, q: str | None = None, limit: Annotated[int, Query(ge=1, le=100)] = 10):
    return {"id": item_id, "q": q, "limit": limit}

client = TestClient(app)
print(client.get("/items/7?q=tea").json())
print(client.get("/items/abc").status_code, client.get("/items/1?limit=0").status_code)
```

```output
{'id': 7, 'q': 'tea', 'limit': 10}
422 422
```
