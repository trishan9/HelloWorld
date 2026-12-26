---
title: Check outside data with unknown
kind: step
step: 6
tags: [unknown, any, type, guard, is, catch, error, JSON, parse]
source: https://www.typescriptlang.org/docs/handbook/2/narrowing.html#using-type-predicates
---

Treat parsed JSON as `unknown`, never `any`, and narrow it with a type guard. Caught errors are `unknown` too.

```typescript
type Config = { port: number };
function isConfig(x: unknown): x is Config {
  return typeof x === "object" && x !== null && "port" in x && typeof x.port === "number";
}
function parse(text: string): Config {
  const data: unknown = JSON.parse(text);
  if (!isConfig(data)) throw new Error("bad config");
  return data;
}
console.log(parse('{"port": 80}').port);
try {
  parse("{}");
} catch (err) {
  console.log(err instanceof Error ? err.message : String(err));
}
```

```output
80
bad config
```
