---
title: Arrow functions, defaults and closures
kind: step
step: 4
tags: [function, arrow, closure, default, rest]
source: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Functions
---

An arrow with braces needs an explicit `return`. Wrap a returned object in parentheses.

```javascript
const greet = (name = "you", ...rest) => `hi ${name} +${rest.length}`;
const point = (x, y) => ({ x, y });
function counter() {
  let n = 0;
  return () => ++n;
}
const next = counter();
console.log(greet(), greet("ana", 1, 2), point(1, 2), next(), next());
```

```output
hi you +0 hi ana +2 { x: 1, y: 2 } 1 2
```
