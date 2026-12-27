---
title: Create an app and test it
kind: step
step: 1
tags: [app, get, route, TestClient, path, json]
source: https://fastapi.tiangolo.com/tutorial/first-steps/
---

Return a dict and FastAPI sends JSON. `TestClient` calls the app without a server. To serve it, run `fastapi dev main.py`.

```python
from fastapi import FastAPI
from fastapi.testclient import TestClient

app = FastAPI()

@app.get("/")
def home():
    return {"message": "hello"}

client = TestClient(app)
response = client.get("/")
print(response.status_code, response.json())
```

```output
200 {'message': 'hello'}
```
