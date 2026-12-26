---
title: Enums, Option and match
kind: step
step: 4
tags: [enum, match, Option, Some, None, if, let, pattern]
source: https://doc.rust-lang.org/book/ch06-00-enums.html
---

There is no null: a value that may be absent is `Option<T>`. `match` must cover every case.

```rust
enum Shape {
    Circle { r: f64 },
    Rect(f64, f64),
}
fn area(s: &Shape) -> f64 {
    match s {
        Shape::Circle { r } => 3.0 * r * r,
        Shape::Rect(w, h) => w * h,
    }
}
fn main() {
    println!("{} {}", area(&Shape::Circle { r: 2.0 }), area(&Shape::Rect(2.0, 3.5)));
    let words = ["a", "b"];
    if let Some(w) = words.get(1) {
        println!("{w}");
    }
    println!("{}", words.get(9).unwrap_or(&"none"));
}
```

```output
12 7
b
none
```
