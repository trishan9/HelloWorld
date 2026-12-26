---
title: Slices and maps
kind: step
step: 2
tags: [slice, map, append, range, make, delete, slices]
source: https://go.dev/tour/moretypes/7
---

`append` returns the new slice, so assign it back. Reading a missing map key gives the zero value; use `v, ok := m[k]` to tell. Map order is random.

```go
package main

import (
	"fmt"
	"maps"
	"slices"
)

func main() {
	nums := []int{3, 1}
	nums = append(nums, 2)
	slices.Sort(nums)
	fmt.Println(nums, nums[1:], len(nums))
	stock := map[string]int{"tea": 3}
	stock["milk"]++
	_, ok := stock["jam"]
	fmt.Println(stock["milk"], ok)
	for _, k := range slices.Sorted(maps.Keys(stock)) {
		fmt.Println(k, stock[k])
	}
}
```

```output
[1 2 3] [2 3] 3
1 false
milk 1
tea 3
```
