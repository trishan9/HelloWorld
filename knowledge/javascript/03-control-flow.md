---
title: Loops, conditions and missing values
kind: step
step: 3
tags: [for, of, if, nullish, optional, chaining, switch]
source: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Loops_and_iteration
---

Loop over values with `for...of` (`for...in` gives keys). `??` falls back only on `null` or `undefined`; `||` also replaces `0` and `""`.

```javascript
for (const [i, v] of ["a", "b"].entries()) console.log(i, v);
const config = { port: 0 };
console.log(config.port ?? 8080, config.port || 8080);
console.log(config.db?.host, config.db?.host ?? "localhost");
```

```output
0 a
1 b
0 8080
undefined localhost
```
