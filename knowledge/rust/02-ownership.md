---
title: Ownership and borrowing
kind: step
step: 2
tags: [ownership, borrow, reference, move, clone, '&str', String, mut]
source: https://doc.rust-lang.org/book/ch04-00-understanding-ownership.html
---

Passing a `String` or `Vec` by value moves it; the caller can no longer use it. Borrow with `&` to read or `&mut` to change. Allowed at one time: many `&`, or one `&mut`. Take `&str` rather than `&String`.

```rust
fn count(text: &str) -> usize {
    text.chars().count()
}
fn add_bang(text: &mut String) {
    text.push('!');
}
fn consume(text: String) -> String {
    text.to_uppercase()
}
fn main() {
    let mut s = String::from("hi");
    add_bang(&mut s);
    println!("{} {}", count(&s), s);
    let copy = s.clone();
    println!("{} {}", consume(s), copy);
}
```

```output
3 hi!
HI! hi!
```
