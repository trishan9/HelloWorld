---
title: if, for and switch
kind: step
step: 3
tags: [for, range, if, switch, loop]
source: https://go.dev/tour/flowcontrol
---

`for` is the only loop. Conditions have no parentheses but always need braces. `switch` does not fall through.

```go
package main

import "fmt"

func main() {
	for i := range 3 {
		if sq := i * i; sq > 1 {
			fmt.Println("big", sq)
		}
	}
	for i, r := range "hé" {
		fmt.Println(i, string(r))
	}
	n := 5
	for n > 1 {
		n /= 2
	}
	switch {
	case n == 1:
		fmt.Println("one")
	default:
		fmt.Println("other")
	}
}
```

```output
big 4
0 h
1 é
one
```
