---
title: Interfaces, optional fields and readonly
kind: step
step: 2
tags: [interface, type, optional, readonly, object, Record]
source: https://www.typescriptlang.org/docs/handbook/2/objects.html
---

`?` marks a field that may be missing, so check it or use `??`. `Record<K, V>` types a dictionary.

```typescript
interface User {
  readonly id: number;
  name: string;
  email?: string;
}
const show = (u: User): string => `${u.id}:${u.name}:${u.email ?? "none"}`;
console.log(show({ id: 1, name: "ana" }));
const stock: Record<string, number> = { tea: 3 };
console.log(stock["tea"] ?? 0, stock["milk"] ?? 0);
```

```output
1:ana:none
3 0
```
