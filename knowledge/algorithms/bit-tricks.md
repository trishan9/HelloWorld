---
title: Bit operations worth knowing
kind: recipe
when: You track small sets, find an unpaired number, or work with powers of two
tags: [bit, xor, mask, bitwise, power, of, two, single, number, subset, shift, popcount]
source: https://docs.python.org/3/library/stdtypes.html#bitwise-operations-on-integer-types
---

XOR cancels equal pairs. `n & (n - 1)` clears the lowest set bit, so it is 0 for powers of two (check `n > 0` too). An integer can stand for a set: bit i means item i. In Python, wrap in parentheses: `(n & 1) == 0`.

```python
from functools import reduce
from operator import xor

print(reduce(xor, [4, 1, 4, 2, 1]))
print([n for n in range(20) if n > 0 and n & (n - 1) == 0], (13).bit_count())
items = "abc"
print(["".join(x for i, x in enumerate(items) if mask >> i & 1) for mask in range(8)])
```

```output
2
[1, 2, 4, 8, 16] 3
['', 'a', 'b', 'ab', 'c', 'ac', 'bc', 'abc']
```
