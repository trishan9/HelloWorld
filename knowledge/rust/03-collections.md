---
title: Vec, HashMap and iterators
kind: step
step: 3
tags: [Vec, HashMap, iterator, map, filter, collect, entry, sort]
source: https://doc.rust-lang.org/book/ch08-00-common-collections.html
---

`iter()` borrows items, `into_iter()` consumes them. `collect()` needs a target type. HashMap order is random; use `BTreeMap` for sorted keys.

```rust
use std::collections::BTreeMap;

fn main() {
    let nums = vec![3, 1, 2];
    let big: Vec<i32> = nums.iter().filter(|n| **n > 1).map(|n| n * 10).collect();
    let total: i32 = nums.iter().sum();
    println!("{big:?} {total}");
    let mut counts: BTreeMap<char, u32> = BTreeMap::new();
    for c in "hello".chars() {
        *counts.entry(c).or_insert(0) += 1;
    }
    println!("{counts:?} {:?}", counts.get(&'z'));
}
```

```output
[30, 20] 6
{'e': 1, 'h': 1, 'l': 2, 'o': 1} None
```
