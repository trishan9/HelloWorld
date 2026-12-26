---
title: Pointers and output parameters
kind: step
step: 3
tags: [pointer, address, dereference, swap, 'NULL']
source: https://en.cppreference.com/w/c/language/pointer
---

`&x` is the address of `x`; `*p` is the value at `p`. Pass a pointer when a function must change the caller's variable. Never return the address of a local variable.

```c
#include <stdbool.h>
#include <stdio.h>

static void swap(int *a, int *b) {
    int t = *a;
    *a = *b;
    *b = t;
}
static bool divide(int a, int b, int *out) {
    if (b == 0) return false;
    *out = a / b;
    return true;
}
int main(void) {
    int x = 1, y = 8, q = 0;
    swap(&x, &y);
    printf("%d %d\n", x, y);
    printf("%d %d\n", divide(x, 2, &q), q);
    printf("%d\n", divide(x, 0, &q));
    return 0;
}
```

```output
8 1
1 4
0
```
