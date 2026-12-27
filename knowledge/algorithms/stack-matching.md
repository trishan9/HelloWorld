---
title: Stack for matching pairs and nesting
kind: recipe
when: 'Things open and close in nested order: brackets, tags, folders or nested repeats'
tags: [stack, bracket, parentheses, nested, matching, balanced, open, close, undo]
source: https://en.wikipedia.org/wiki/Stack_(abstract_data_type)
---

Push when something opens; when something closes, it must match the top. Three separate failures to check: wrong pair, close with an empty stack, and anything left open at the end.

```python
def balanced(text):
    pairs, stack = {")": "(", "]": "[", "}": "{"}, []
    for ch in text:
        if ch in pairs.values():
            stack.append(ch)
        elif ch in pairs:
            if not stack or stack.pop() != pairs[ch]:
                return False
    return not stack

print([balanced(t) for t in ("([]{})", "(]", ")", "((", "")])
```

```output
[True, False, False, False, True]
```
