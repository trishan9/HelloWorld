---
title: Pick an approach from the input size
kind: recipe
when: You are unsure whether an idea is fast enough
tags: [complexity, big, o, time, limit, constraint, input, size, performance, slow, efficient]
source: https://wiki.python.org/moin/TimeComplexity
---

Python does roughly 10 to 50 million simple steps a second. For n up to 20, trying every subset is fine; 500 allows O(n³); 5,000 allows O(n²); 1,000,000 needs O(n log n) or better. Common hidden costs: `x in list`, `list.pop(0)`, `s += text` in a loop and slicing are all O(n).

```python
def ideas(n):
    table = [
        (20, "every subset, 2^n"),
        (500, "three nested loops or a table over pairs, n^3"),
        (5_000, "two nested loops, n^2"),
        (1_000_000, "sort, heap, binary search, n log n"),
    ]
    return next((idea for size, idea in table if n <= size), "one pass or a formula, n or log n")

for n in (15, 3_000, 200_000, 10**9):
    print(n, "->", ideas(n))
```

```output
15 -> every subset, 2^n
3000 -> two nested loops, n^2
200000 -> sort, heap, binary search, n log n
1000000000 -> one pass or a formula, n or log n
```
