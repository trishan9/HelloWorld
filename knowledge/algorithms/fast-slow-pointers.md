---
title: Fast and slow pointers
kind: recipe
when: You look for a cycle, or the middle of a linked list, without extra memory
tags: [linked, list, cycle, fast, slow, tortoise, hare, middle, loop, next]
source: https://en.wikipedia.org/wiki/Cycle_detection
---

Move one pointer one step and the other two. They meet only if there is a cycle. Then restart one from the head and move both one step at a time: they meet where the cycle begins. The same works for any function applied over and over.

```python
class Node:
    def __init__(self, value, next=None):
        self.value, self.next = value, next

def cycle_start(head):
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
        if slow is fast:
            slow = head
            while slow is not fast:
                slow, fast = slow.next, fast.next
            return slow
    return None

d = Node("d")
b = Node("b", Node("c", d))
d.next = b
print(cycle_start(Node("a", b)).value, cycle_start(Node("x")))
```

```output
b None
```
