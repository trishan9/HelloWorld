---
title: Goroutines, channels and WaitGroup
kind: step
step: 6
tags: [goroutine, channel, sync, WaitGroup, Mutex, concurrent, select]
source: https://go.dev/tour/concurrency
---

`go f()` runs `f` concurrently. The sender closes a channel; `range` reads until it is closed. Protect shared data with a mutex or give it one owner.

```go
package main

import (
	"fmt"
	"sync"
)

func main() {
	results := make(chan int)
	var wg sync.WaitGroup
	for n := range 4 {
		wg.Add(1)
		go func() {
			defer wg.Done()
			results <- n * n
		}()
	}
	go func() {
		wg.Wait()
		close(results)
	}()
	sum := 0
	for r := range results {
		sum += r
	}
	fmt.Println(sum)
}
```

```output
14
```
