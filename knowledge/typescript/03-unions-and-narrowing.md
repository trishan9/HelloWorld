---
title: Tagged unions and narrowing
kind: step
step: 3
tags: [union, narrowing, discriminated, switch, never, typeof]
source: https://www.typescriptlang.org/docs/handbook/2/narrowing.html
---

Give each variant a literal tag and `switch` on it. Assigning to `never` makes the compiler flag a forgotten case.

```typescript
type Shape = { kind: "circle"; r: number } | { kind: "rect"; w: number; h: number };
function area(s: Shape): number {
  switch (s.kind) {
    case "circle":
      return Math.round(Math.PI * s.r ** 2);
    case "rect":
      return s.w * s.h;
    default: {
      const missed: never = s;
      return missed;
    }
  }
}
console.log(area({ kind: "circle", r: 2 }), area({ kind: "rect", w: 2, h: 3 }));
```

```output
13 6
```
