---
title: Structs, methods and interfaces
kind: step
step: 5
tags: [struct, method, interface, pointer, receiver]
source: https://go.dev/tour/methods
---

Use a pointer receiver (`*T`) when the method changes the value. A type satisfies an interface just by having its methods. Capitalised names are exported.

```go
package main

import "fmt"

type Shape interface{ Area() float64 }

type Rect struct{ W, H float64 }

func (r Rect) Area() float64      { return r.W * r.H }
func (r *Rect) Scale(k float64)   { r.W *= k; r.H *= k }

func total(shapes ...Shape) (sum float64) {
	for _, s := range shapes {
		sum += s.Area()
	}
	return sum
}

func main() {
	r := Rect{W: 2, H: 3}
	r.Scale(2)
	fmt.Println(r, total(r, Rect{1, 1}))
}
```

```output
{4 6} 25
```
