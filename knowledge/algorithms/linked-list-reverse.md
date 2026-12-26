---
title: Reverse a linked list in place
kind: recipe
when: You must rearrange a linked list without copying it
tags: [linked, list, reverse, pointer, node, previous, next, in, place]
source: https://en.wikipedia.org/wiki/Linked_list
---

Keep `previous` and save the next node before changing a link. For edits near the head, a dummy node in front removes the special case.

```python
class Node:
    def __init__(self, value, next=None):
        self.value, self.next = value, next

def reverse(head):
    previous = None
    while head:
        head.next, previous, head = previous, head, head.next
    return previous

def values(head):
    out = []
    while head:
        out.append(head.value)
        head = head.next
    return out

print(values(reverse(Node(1, Node(2, Node(3))))), values(reverse(None)))
```

```output
[3, 2, 1] []
```
