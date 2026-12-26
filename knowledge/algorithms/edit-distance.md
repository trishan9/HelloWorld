---
title: Compare two sequences with a table
kind: recipe
when: 'You compare or align two strings or lists: edit distance, longest common part, or a diff'
tags: [edit, distance, levenshtein, longest, common, subsequence, align, compare, two, strings, table]
source: https://en.wikipedia.org/wiki/Levenshtein_distance
---

Cell (i, j) answers the question for the first i items of one and the first j of the other. Equal items: take the diagonal. Otherwise: one plus the best neighbour. The first row and column are the empty string cases. Only the previous row is needed.

```python
def edits(a, b):
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        previous, row = row, [i]
        for j, y in enumerate(b, 1):
            if x == y:
                row.append(previous[j - 1])
            else:
                row.append(1 + min(previous[j - 1], previous[j], row[j - 1]))
    return row[-1]

print(edits("kitten", "sitting"), edits("", "abc"), edits("a", "a"))
```

```output
3 3 0
```
