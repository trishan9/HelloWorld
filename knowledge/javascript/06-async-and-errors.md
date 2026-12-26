---
title: Promises, async/await and errors
kind: step
step: 6
tags: [async, await, promise, try, catch, throw, Promise.all]
source: https://developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Async_JS/Promises
---

Forgetting `await` gives you a Promise instead of a value. `Promise.all` runs work together and rejects on the first failure; `Promise.allSettled` waits for all.

```javascript
const wait = (ms, v) => new Promise((ok) => setTimeout(() => ok(v), ms));
async function load(id) {
  await wait(5);
  if (id < 0) throw new Error(`bad id ${id}`);
  return id * 2;
}
async function main() {
  console.log(await Promise.all([1, 2].map(load)));
  try {
    await load(-1);
  } catch (err) {
    console.log(err.message);
  }
}
main();
```

```output
[ 2, 4 ]
bad id -1
```
