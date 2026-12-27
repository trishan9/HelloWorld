---
title: Parse input safely
kind: step
step: 6
tags: [strtol, fgets, parse, input, errno, error]
source: https://en.cppreference.com/w/c/string/byte/strtol
---

`atoi` cannot report errors and `gets` is unsafe. Read lines with `fgets` and convert with `strtol`, checking `errno` and the end pointer. Parse first and print after: C does not fix the order in which arguments are evaluated.

```c
#include <errno.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>

static bool parse(const char *s, long *out) {
    char *end;
    errno = 0;
    long n = strtol(s, &end, 10);
    if (end == s || *end != '\0' || errno == ERANGE) return false;
    *out = n;
    return true;
}
int main(void) {
    const char *tests[] = {"42", "4x", "", "99999999999999999999"};
    for (int i = 0; i < 4; i++) {
        long n = 0;
        bool ok = parse(tests[i], &n);
        printf("%d %ld\n", ok, n);
    }
    return 0;
}
```

```output
1 42
0 0
0 0
0 0
```
