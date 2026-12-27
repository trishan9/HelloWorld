---
title: Program shape, types and printf
kind: step
step: 1
tags: [main, printf, int, double, char, include]
source: https://en.cppreference.com/w/c/io/fprintf
---

Match the format to the type: `%d` int, `%zu` size_t, `%f` double, `%s` string, `%c` char. Uninitialised variables hold garbage.

```c
#include <stdio.h>

int main(void) {
    int qty = 4;
    double price = 3.5;
    const char *name = "tea";
    printf("%d x %s = %.2f\n", qty, name, price * qty);
    printf("%d %.1f %d %zu\n", 7 / 2, 7 / 2.0, 7 % 2, sizeof(char));
    return 0;
}
```

```output
4 x tea = 14.00
3 3.5 1 1
```
