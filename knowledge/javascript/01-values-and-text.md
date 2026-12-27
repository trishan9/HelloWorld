---
title: const, let and template strings
kind: step
step: 1
tags: [variable, string, number, const, let]
source: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Grammar_and_types
---

Use `const` by default, `let` if you reassign, never `var`. Always compare with `===`. All plain numbers are floats.

```javascript
const name = "tea";
let qty = 4;
qty += 1;
console.log(`${qty} x ${name} = ${(3.5 * qty).toFixed(2)}`);
console.log(7 / 2, Math.floor(7 / 2), 7 % 2, 2 ** 10);
console.log("1" === 1, Number("42") + 1, typeof name, name.toUpperCase());
```

```output
5 x tea = 17.50
3.5 3 1 1024
false 43 string TEA
```
