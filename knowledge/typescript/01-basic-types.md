---
title: Types on variables and functions
kind: step
step: 1
tags: [type, annotation, inference, union, function]
source: https://www.typescriptlang.org/docs/handbook/2/everyday-types.html
---

Annotate function parameters; let variables be inferred. Types vanish at run time and never convert values.

```typescript
const names: string[] = ["ana", "bo"];
let id: string | number = 7;
function area(w: number, h = 1): number {
  return w * h;
}
console.log(names.length, area(3), area(3, 2));
id = "x7";
console.log(id.toUpperCase());
```

```output
2 3 6
X7
```
