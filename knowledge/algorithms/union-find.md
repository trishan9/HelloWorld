---
title: Union-find for growing groups
kind: recipe
when: Links arrive over time and you keep asking whether two things are in the same group
tags: [union, find, disjoint, set, connected, group, merge, component, network, redundant]
source: https://en.wikipedia.org/wiki/Disjoint-set_data_structure
---

Every group has one root. `find` follows parents to the root and shortens the path on the way; `union` joins two roots. A union that finds the same root means the link closes a loop. Nearly O(1) per operation.

```python
class Groups:
    def __init__(self, items):
        self.parent = {x: x for x in items}
        self.count = len(self.parent)

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a == b:
            return False
        self.parent[a] = b
        self.count -= 1
        return True

g = Groups("abcd")
print(g.union("a", "b"), g.union("b", "c"), g.union("a", "c"))
print(g.find("a") == g.find("c"), g.count)
```

```output
True True False
True 2
```
