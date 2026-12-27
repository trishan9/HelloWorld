---
title: Generic functions and keyof
kind: step
step: 4
tags: [generic, keyof, extends, constraint]
source: https://www.typescriptlang.org/docs/handbook/2/generics.html
---

A type parameter links input and output types. `K extends keyof T` limits a key to real fields.

```typescript
function pluck<T, K extends keyof T>(rows: T[], key: K): T[K][] {
  return rows.map((r) => r[key]);
}
function firstOr<T>(items: readonly T[], fallback: T): T {
  return items[0] ?? fallback;
}
console.log(pluck([{ n: 1, s: "a" }, { n: 2, s: "b" }], "n"), firstOr([], 9));
```

```output
[ 1, 2 ] 9
```
