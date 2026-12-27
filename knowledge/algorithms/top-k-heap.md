---
title: Heap for the top k items
kind: recipe
when: You need the k largest, smallest or most frequent items, or keep taking the smallest from a changing set
tags: [heap, priority, queue, top, k, largest, smallest, frequent, merge, streams]
source: https://docs.python.org/3/library/heapq.html
---

Keep a min-heap of size k: its root is the weakest of the best, so replace it when something better arrives. O(n log k), and it works on streams. Push tuples to sort by several keys; add a counter if the last item cannot be compared.

```python
import heapq
from collections import Counter

def k_largest(stream, k):
    heap = []
    for n in stream:
        if len(heap) < k:
            heapq.heappush(heap, n)
        elif heap and n > heap[0]:
            heapq.heapreplace(heap, n)
    return sorted(heap, reverse=True)

print(k_largest([5, 1, 9, 3, 7], 3), k_largest([1], 0))
print(heapq.nsmallest(2, Counter("banana").items(), key=lambda kv: (-kv[1], kv[0])))
print(list(heapq.merge([1, 4], [2, 3])))
```

```output
[9, 7, 5] []
[('a', 3), ('n', 2)]
[1, 2, 3, 4]
```
