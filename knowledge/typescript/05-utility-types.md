---
title: Derive types instead of repeating them
kind: step
step: 5
tags: [Partial, Pick, Omit, utility, type, satisfies, as, const]
source: https://www.typescriptlang.org/docs/handbook/utility-types.html
---

`Partial`, `Pick` and `Omit` build new types from old ones. `as const` keeps literal types, which can replace an enum.

```typescript
interface Task { id: number; title: string; done: boolean }
type NewTask = Omit<Task, "id">;
const update = (t: Task, patch: Partial<NewTask>): Task => ({ ...t, ...patch });
console.log(update({ id: 1, title: "a", done: false }, { done: true }));
const LEVELS = ["low", "high"] as const;
type Level = (typeof LEVELS)[number];
const level: Level = "high";
console.log(LEVELS.indexOf(level));
```

```output
{ id: 1, title: 'a', done: true }
1
```
