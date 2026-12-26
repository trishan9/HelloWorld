---
title: Errors with Result and ?
kind: step
step: 5
tags: [Result, error, question, mark, Ok, Err, map_err, parse, Box, dyn]
source: https://doc.rust-lang.org/book/ch09-02-recoverable-errors-with-result.html
---

`?` returns early with the error, so it only works in functions that return `Result` (or `Option`). Avoid `unwrap()` outside tests.

```rust
use std::num::ParseIntError;

#[derive(Debug)]
enum PortError {
    NotNumber(ParseIntError),
    Reserved(u16),
}
impl From<ParseIntError> for PortError {
    fn from(e: ParseIntError) -> Self {
        PortError::NotNumber(e)
    }
}
fn port(text: &str) -> Result<u16, PortError> {
    let n: u16 = text.trim().parse()?;
    if n < 1024 {
        return Err(PortError::Reserved(n));
    }
    Ok(n)
}
fn main() {
    println!("{:?}", port(" 8080 "));
    println!("{:?}", port("80"));
    println!("{}", port("x").is_err());
}
```

```output
Ok(8080)
Err(Reserved(80))
true
```
