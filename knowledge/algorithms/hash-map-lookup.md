---
title: Remember what you have seen in a hash map
kind: recipe
when: You need a pair, duplicate, count or earlier position, and a nested loop would be too slow
tags: [hash, map, dict, pair, sum, complement, duplicate, seen, index, count]
source: https://docs.python.org/3/library/stdtypes.html#mapping-types-dict
---

Ask of each item: "what earlier item would complete this?" Look it up, then store the current item. Storing after the lookup stops an item from pairing with itself. Time O(n), memory O(n).

```python
def pair_with_sum(nums, target):
    seen = {}
    for i, n in enumerate(nums):
        if target - n in seen:
            return seen[target - n], i
        seen[n] = i
    return None

print(pair_with_sum([4, 9, 5, 1], 10), pair_with_sum([5], 10))
```

```output
(1, 3) None
```
