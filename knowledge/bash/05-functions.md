---
title: Functions and return values
kind: step
step: 5
tags: [function, local, return, argument, stdout, exit, status]
source: https://www.gnu.org/software/bash/manual/html_node/Shell-Functions.html
---

`return` sets only a 0-255 status. To return text, print it and capture it with `$(...)`. Declare variables `local`.

```bash
greet() {
  local name=${1:?name required}
  echo "hi $name ($# args)"
}
is_even() { (( $1 % 2 == 0 )); }
msg=$(greet "ana b" x)
echo "$msg"
if is_even 4; then echo even; fi
is_even 3 || echo "status $?"
```

```output
hi ana b (2 args)
even
status 1
```
