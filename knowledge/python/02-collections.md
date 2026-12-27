---
title: Lists, dicts, sets and comprehensions
kind: step
step: 2
tags: [list, dict, set, comprehension, sort, tuple]
source: https://docs.python.org/3/tutorial/datastructures.html
---

Use `dict.get(key, default)` for missing keys. `sorted` returns a new list; `list.sort` changes it in place and returns `None`.

```python
scores = {"ana": 9, "bo": 7}
scores["cy"] = 8
print(scores.get("dee", 0), "bo" in scores)
print([n for n, s in scores.items() if s >= 8])
print({n: s * 10 for n, s in scores.items()})
print(sorted(scores.items(), key=lambda kv: (-kv[1], kv[0])))
print(sorted({3, 1, 3, 2}), [1, 2, 3, 4][1:3])
```

```output
0 True
['ana', 'cy']
{'ana': 90, 'bo': 70, 'cy': 80}
[('ana', 9), ('cy', 8), ('bo', 7)]
[1, 2, 3] [2, 3]
```
