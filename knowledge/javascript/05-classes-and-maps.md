---
title: Classes, Map and Set
kind: step
step: 5
tags: [class, private, field, Map, Set, getter]
source: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Classes
---

`#name` fields are truly private. Use `Map` when keys are data, and `Set` to remove duplicates.

```javascript
class Cart {
  #items = new Map();
  add(name, qty = 1) {
    this.#items.set(name, (this.#items.get(name) ?? 0) + qty);
    return this;
  }
  get size() {
    return [...this.#items.values()].reduce((a, b) => a + b, 0);
  }
}
console.log(new Cart().add("tea").add("tea", 2).size);
console.log([...new Set([1, 1, 2])]);
```

```output
3
[ 1, 2 ]
```
