---
title: Dijkstra for cheapest routes
kind: recipe
when: Steps have different non-negative costs and you want the cheapest route
tags: [dijkstra, weighted, shortest, path, cheapest, cost, graph, priority, queue, route]
source: https://en.wikipedia.org/wiki/Dijkstra%27s_algorithm
---

Always expand the cheapest known place, using a heap of `(cost, place)`. Python's heap cannot update an entry, so push a new one and skip stale ones. Equal costs: use BFS. Negative costs: use Bellman-Ford.

```python
import heapq

def cheapest(graph, start):
    best, heap = {}, [(0, start)]
    while heap:
        cost, place = heapq.heappop(heap)
        if place in best:
            continue
        best[place] = cost
        for after, price in graph.get(place, {}).items():
            if after not in best:
                heapq.heappush(heap, (cost + price, after))
    return best

print(cheapest({"a": {"b": 5, "c": 1}, "c": {"b": 2}}, "a"))
```

```output
{'a': 0, 'c': 1, 'b': 3}
```
