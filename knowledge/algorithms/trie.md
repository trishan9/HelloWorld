---
title: Trie for prefix search
kind: recipe
when: 'You look up many words by their beginning: autocomplete, word games or routing'
tags: [trie, prefix, tree, autocomplete, dictionary, words, starts, with, search]
source: https://en.wikipedia.org/wiki/Trie
---

Each node maps a character to a child. Mark word ends explicitly, or "car" looks present when only "card" was added. For a one-off prefix query, a sorted list and `bisect` is simpler.

```python
class Trie:
    def __init__(self):
        self.root = {}

    def add(self, word):
        node = self.root
        for ch in word:
            node = node.setdefault(ch, {})
        node["end"] = True

    def starting_with(self, prefix):
        node = self.root
        for ch in prefix:
            if ch not in node:
                return []
            node = node[ch]
        out, stack = [], [(prefix, node)]
        while stack:
            word, node = stack.pop()
            for key, child in node.items():
                if key == "end":
                    out.append(word)
                else:
                    stack.append((word + key, child))
        return sorted(out)

t = Trie()
for w in ("card", "car", "dog"):
    t.add(w)
print(t.starting_with("car"), t.starting_with("ca"), t.starting_with("x"))
```

```output
['car', 'card'] ['car', 'card'] []
```
