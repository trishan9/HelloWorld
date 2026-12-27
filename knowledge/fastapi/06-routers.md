---
title: Split an app with APIRouter
kind: step
step: 6
tags: [APIRouter, include_router, prefix, tags, structure, project]
source: https://fastapi.tiangolo.com/tutorial/bigger-applications/
---

Put each resource in its own module with an `APIRouter`, then include it in the main app. Use plain `def` for blocking code; `async def` only when everything inside is awaited.

```python
from fastapi import APIRouter, FastAPI
from fastapi.testclient import TestClient

router = APIRouter(prefix="/books", tags=["books"])
BOOKS: list[str] = []

@router.get("")
def list_books() -> list[str]:
    return BOOKS

@router.post("/{title}", status_code=201)
def add_book(title: str) -> dict[str, int]:
    BOOKS.append(title)
    return {"count": len(BOOKS)}

app = FastAPI()
app.include_router(router)
client = TestClient(app)
print(client.post("/books/dune").json(), client.get("/books").json())
```

```output
{'count': 1} ['dune']
```
