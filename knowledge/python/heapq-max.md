---
title: Max-heaps with heapq
kind: api
since: '3.14'
tags: [heapq, heap, max, heapify_max, heappush_max, heappop_max, priority, largest]
source: https://docs.python.org/3/library/heapq.html
---

The `_max` functions keep the largest item at index 0: `heapify_max`, `heappush_max`, `heappop_max`, `heappushpop_max`, `heapreplace_max`. No need to negate values. Do not mix them with the min-heap functions on one list.

```python
import heapq

heap = [3, 8, 5]
heapq.heapify_max(heap)
heapq.heappush_max(heap, 9)
print(heap[0])
print([heapq.heappop_max(heap) for _ in range(len(heap))])
```

```output
9
[9, 8, 5, 3]
```
