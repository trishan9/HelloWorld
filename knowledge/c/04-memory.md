---
title: malloc, realloc and free
kind: step
step: 4
tags: [malloc, free, realloc, heap, memory, leak, dynamic]
source: https://en.cppreference.com/w/c/memory
---

Check every allocation for `NULL`, and `free` each block exactly once. Give `realloc` a temporary pointer so a failure does not lose the old block.

```c
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    size_t cap = 2, len = 0;
    int *v = malloc(cap * sizeof *v);
    if (!v) return 1;
    for (int i = 0; i < 5; i++) {
        if (len == cap) {
            int *bigger = realloc(v, cap * 2 * sizeof *v);
            if (!bigger) { free(v); return 1; }
            v = bigger;
            cap *= 2;
        }
        v[len++] = i * i;
    }
    printf("%zu %zu %d\n", len, cap, v[4]);
    free(v);
    return 0;
}
```

```output
5 8 16
```
