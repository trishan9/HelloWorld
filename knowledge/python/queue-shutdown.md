---
title: Stop worker threads with Queue.shutdown
kind: api
since: '3.13'
tags: [queue, shutdown, thread, worker, ShutDown, producer, consumer]
source: https://docs.python.org/3/library/queue.html#queue.Queue.shutdown
---

After `q.shutdown()`, `put` raises `queue.ShutDown` at once; `get` still drains remaining items, then raises `queue.ShutDown`. `shutdown(immediate=True)` drops what is left. No sentinel values needed.

```python
import queue
import threading

q, seen = queue.Queue(), []

def worker():
    while True:
        try:
            seen.append(q.get())
        except queue.ShutDown:
            return

t = threading.Thread(target=worker)
t.start()
for n in (1, 2, 3):
    q.put(n)
q.shutdown()
t.join()
print(seen)
```

```output
[1, 2, 3]
```
