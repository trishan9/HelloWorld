---
title: Parse expressions with recursive descent
kind: recipe
when: 'You must read a small language: arithmetic, filters, queries or templates with precedence'
tags: [parser, grammar, tokenizer, expression, precedence, recursive, descent, filter, query, language]
source: https://en.wikipedia.org/wiki/Recursive_descent_parser
---

First split text into tokens and reject unknown characters. Then write one function per precedence level; each calls the next tighter level. Loop for left-associative operators, recurse for right-associative ones. Finally check that no tokens are left.

```python
import re

def parse_filter(text):
    tokens = re.findall(r"\w+|[()]|\S", text)
    tokens.append(None)
    pos = 0

    def take(expected=None):
        nonlocal pos
        token = tokens[pos]
        if token is None or (expected and token != expected):
            raise ValueError(f"unexpected {token}")
        pos += 1
        return token

    def either():
        parts = [both()]
        while tokens[pos] == "or":
            take()
            parts.append(both())
        return parts[0] if len(parts) == 1 else ("or", *parts)

    def both():
        parts = [single()]
        while tokens[pos] == "and":
            take()
            parts.append(single())
        return parts[0] if len(parts) == 1 else ("and", *parts)

    def single():
        if tokens[pos] == "(":
            take()
            inner = either()
            take(")")
            return inner
        return take()

    tree = either()
    if tokens[pos] is not None:
        raise ValueError(f"unexpected {tokens[pos]}")
    return tree

print(parse_filter("a or b and (c or d)"))
```

```output
('or', 'a', ('and', 'b', ('or', 'c', 'd')))
```
