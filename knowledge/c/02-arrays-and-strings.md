---
title: Arrays and strings
kind: step
step: 2
tags: [array, string, strlen, snprintf, strcmp, buffer, 'null', terminator]
source: https://en.cppreference.com/w/c/string/byte
---

A string ends with `'\0'`, so its buffer needs one extra byte. Compare with `strcmp`, not `==`. Write with `snprintf`, which cannot overflow. Arrays do not know their length once passed to a function.

```c
#include <stdio.h>
#include <string.h>

static int sum(const int *a, size_t n) {
    int total = 0;
    for (size_t i = 0; i < n; i++) total += a[i];
    return total;
}

int main(void) {
    int nums[] = {3, 1, 2};
    printf("%d\n", sum(nums, sizeof nums / sizeof nums[0]));
    char buf[8];
    snprintf(buf, sizeof buf, "%s-%d", "tea", 12345);
    printf("%s %zu %d\n", buf, strlen(buf), strcmp("a", "a") == 0);
    return 0;
}
```

```output
6
tea-123 7 1
```
