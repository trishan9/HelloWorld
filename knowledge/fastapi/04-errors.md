---
title: Return errors with HTTPException
kind: step
step: 4
tags: [HTTPException, '404', error, status, detail]
source: https://fastapi.tiangolo.com/tutorial/handling-errors/
---

`raise` an `HTTPException`; do not return it. The client receives `{"detail": ...}`.

```python
from fastapi import FastAPI, HTTPException, status
from fastapi.testclient import TestClient

app = FastAPI()
ITEMS = {1: "tea"}

@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove(item_id: int):
    if item_id not in ITEMS:
        raise HTTPException(status_code=404, detail="item not found")
    del ITEMS[item_id]

client = TestClient(app)
print(client.delete("/items/1").status_code)
r = client.delete("/items/1")
print(r.status_code, r.json())
```

```output
204
404 {'detail': 'item not found'}
```
