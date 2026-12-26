---
title: Walk a binary tree
kind: recipe
when: 'You work with a tree: depth, levels, checking order, or combining results from children'
tags: [binary, tree, traversal, depth, height, level, order, recursion, inorder, bst, validate, node]
source: https://en.wikipedia.org/wiki/Tree_traversal
---

Ask what each node needs from its children, return that, and let `None` give the base value. For level-by-level results use a queue. To check a search tree, pass down the allowed range; comparing only with direct children is wrong.

```python
from collections import namedtuple

Node = namedtuple("Node", "value left right", defaults=(None, None))

def depth(node):
    return 0 if node is None else 1 + max(depth(node.left), depth(node.right))

def is_search_tree(node, low=float("-inf"), high=float("inf")):
    if node is None:
        return True
    return (
        low < node.value < high
        and is_search_tree(node.left, low, node.value)
        and is_search_tree(node.right, node.value, high)
    )

def levels(root):
    row, out = [root] if root else [], []
    while row:
        out.append([n.value for n in row])
        row = [c for n in row for c in (n.left, n.right) if c]
    return out

good = Node(5, Node(3), Node(8, Node(6)))
sneaky = Node(5, Node(3), Node(8, Node(4)))
print(depth(good), levels(good), is_search_tree(good), is_search_tree(sneaky))
```

```output
3 [[5], [3, 8], [6]] True False
```
