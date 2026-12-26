---
title: Program shape, variables and printing
kind: step
step: 1
tags: [package, main, fmt, Printf, variable, const]
source: https://go.dev/tour/basics
---

Every program has `package main` and `func main()`. `:=` declares and infers a type inside functions. Unused variables and imports are compile errors.

```go
package main

import "fmt"

const rate = 1.5

func main() {
	name, qty := "tea", 4
	var total float64 = rate * float64(qty)
	fmt.Printf("%d x %s = %.2f\n", qty, name, total)
	fmt.Println(7/2, 7.0/2, 7%2, len(name))
}
```

```output
4 x tea = 6.00
3 3.5 1 3
```
