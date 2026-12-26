---
title: Structs, methods, traits and generics
kind: step
step: 6
tags: [struct, impl, trait, generic, derive, dyn, impl, Trait]
source: https://doc.rust-lang.org/book/ch10-00-generics.html
---

Methods live in `impl` blocks and take `&self` or `&mut self`. A generic must list the traits it needs. `derive` gives common traits for free.

```rust
trait Describe {
    fn name(&self) -> String;
    fn describe(&self) -> String {
        format!("<{}>", self.name())
    }
}
#[derive(Debug, Clone, PartialEq)]
struct User {
    name: String,
}
impl User {
    fn new(name: &str) -> Self {
        Self { name: name.to_string() }
    }
}
impl Describe for User {
    fn name(&self) -> String {
        self.name.clone()
    }
}
fn largest<T: PartialOrd + Copy>(items: &[T]) -> Option<T> {
    let mut best = *items.first()?;
    for &x in items {
        if x > best {
            best = x;
        }
    }
    Some(best)
}
fn main() {
    let u = User::new("ana");
    println!("{} {:?} {}", u.describe(), u, u == u.clone());
    println!("{:?} {:?}", largest(&[1.5, 9.0, 3.0]), largest::<i32>(&[]));
}
```

```output
<ana> User { name: "ana" } true
Some(9.0) None
```
