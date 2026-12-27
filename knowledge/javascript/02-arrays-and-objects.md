---
title: Arrays, objects and destructuring
kind: step
step: 2
tags: [array, object, map, filter, reduce, spread, sort, destructuring]
source: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array
---

`sort()` compares as text and changes the array. Pass a compare function, and use `toSorted` to keep the original.

```javascript
const nums = [10, 9, 1];
console.log([...nums].sort(), nums.toSorted((a, b) => a - b));
console.log(nums.map((n) => n * 2), nums.filter((n) => n > 5), nums.reduce((a, b) => a + b, 0));
const user = { name: "ana", tags: ["x"] };
const { name, role = "guest" } = user;
console.log(name, role, { ...user, name: "bo" });
console.log(Object.entries({ a: 1, b: 2 }).map(([k, v]) => k + v));
```

```output
[ 1, 10, 9 ] [ 1, 9, 10 ]
[ 20, 18, 2 ] [ 10, 9 ] 20
ana guest { name: 'bo', tags: [ 'x' ] }
[ 'a1', 'b2' ]
```
