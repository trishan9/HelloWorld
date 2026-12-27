---
title: Topological sort for dependencies
kind: recipe
when: 'Some things must come before others: courses, build steps, imports or tasks'
tags: [topological, sort, dependency, order, prerequisite, course, graph, cycle, before, after]
source: https://docs.python.org/3/library/graphlib.html
---

Repeatedly take something with nothing left to wait for. If items remain but none is ready, there is a cycle. Python has this built in: `TopologicalSorter` maps each node to the things it **needs**. Use `get_ready()` when you want control over ties.

```python
from graphlib import CycleError, TopologicalSorter

needs = {"cake": {"batter", "oven"}, "batter": {"eggs"}}
ts = TopologicalSorter(needs)
ts.prepare()
while ts.is_active():
    ready = sorted(ts.get_ready())
    print(ready)
    ts.done(*ready)
try:
    list(TopologicalSorter({"a": {"b"}, "b": {"a"}}).static_order())
except CycleError:
    print("cycle")
```

```output
['eggs', 'oven']
['batter']
['cake']
cycle
```
