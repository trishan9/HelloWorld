---
title: Share logic with Depends
kind: step
step: 5
tags: [Depends, dependency, injection, Header, auth, override, Annotated]
source: https://fastapi.tiangolo.com/tutorial/dependencies/
---

Pass the function itself to `Depends`, without calling it. A dependency that uses `yield` can clean up afterwards. Replace one in tests through `app.dependency_overrides`.

```python
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.testclient import TestClient

app = FastAPI()

def current_user(x_token: Annotated[str | None, Header()] = None) -> str:
    if x_token != "secret":
        raise HTTPException(401, "bad token")
    return "ana"

@app.get("/me")
def me(user: Annotated[str, Depends(current_user)]):
    return {"user": user}

client = TestClient(app)
print(client.get("/me").status_code)
print(client.get("/me", headers={"X-Token": "secret"}).json())
app.dependency_overrides[current_user] = lambda: "test-user"
print(client.get("/me").json())
```

```output
401
{'user': 'ana'}
{'user': 'test-user'}
```
