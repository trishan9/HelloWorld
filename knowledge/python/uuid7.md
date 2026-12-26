---
title: Time-ordered IDs with uuid.uuid7
kind: api
since: '3.14'
tags: [uuid, uuid7, id, timestamp, sortable, time]
source: https://docs.python.org/3/library/uuid.html#uuid.uuid7
---

`uuid.uuid7()` starts with a Unix timestamp in milliseconds, so new IDs sort after older ones. On a version 7 UUID, `.time` is that 48-bit millisecond timestamp.

```python
import time
import uuid

first, second = uuid.uuid7(), uuid.uuid7()
print(first.version, first < second)
print(abs(first.time - time.time() * 1000) < 5000)
```

```output
7 True
True
```
