---
title: Functions, multiple returns and errors
kind: step
step: 4
tags: [error, return, wrap, errors.Is, fmt.Errorf, defer]
source: https://go.dev/blog/go1.13-errors
---

Go has no exceptions: return an `error` last and check it at once. Wrap with `%w`, then test with `errors.Is`.

```go
package main

import (
	"errors"
	"fmt"
	"strconv"
)

var ErrNegative = errors.New("negative")

func parse(s string) (int, error) {
	n, err := strconv.Atoi(s)
	if err != nil {
		return 0, fmt.Errorf("parse %q: %w", s, err)
	}
	if n < 0 {
		return 0, ErrNegative
	}
	return n, nil
}

func main() {
	defer fmt.Println("done")
	n, err := parse("42")
	fmt.Println(n, err)
	_, err = parse("-1")
	fmt.Println(errors.Is(err, ErrNegative))
	_, err = parse("x")
	fmt.Println(err)
}
```

```output
42 <nil>
true
parse "x": strconv.Atoi: parsing "x": invalid syntax
done
```
