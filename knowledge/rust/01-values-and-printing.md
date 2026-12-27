---
title: Variables, types and printing
kind: step
step: 1
tags: [let, mut, println, format, integer, string]
source: https://doc.rust-lang.org/book/ch03-01-variables-and-mutability.html
---

Variables are immutable unless marked `mut`. Number types never convert silently: use `as` or `from`. The last expression without `;` is the value of a block.

```rust
fn main() {
    let name = "tea";
    let mut qty: u32 = 4;
    qty += 1;
    let total = 3.5 * f64::from(qty);
    println!("{qty} x {name} = {total:.2}");
    println!("{} {} {}", 7 / 2, 7.0 / 2.0, 7 % 2);
    let size = if qty > 3 { "big" } else { "small" };
    println!("{size}");
}
```

```output
5 x tea = 17.50
3 3.5 1
big
```
