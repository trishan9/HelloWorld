---
title: Request bodies with Pydantic
kind: step
step: 3
tags: [post, body, pydantic, BaseModel, Field, validation, response_model, status_code]
source: https://fastapi.tiangolo.com/tutorial/body/
---

A Pydantic model argument is read from the JSON body. `response_model` filters the output, so secrets are not leaked. Use `model_dump()`, not the old `.dict()`.

```python
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field

class UserIn(BaseModel):
    name: str = Field(min_length=1)
    password: str

class UserOut(BaseModel):
    name: str

app = FastAPI()

@app.post("/users", status_code=201, response_model=UserOut)
def create(user: UserIn):
    return user.model_dump()

client = TestClient(app)
r = client.post("/users", json={"name": "ana", "password": "x"})
print(r.status_code, r.json())
print(client.post("/users", json={"name": ""}).status_code)
```

```output
201 {'name': 'ana'}
422
```
