---
title: Structs and linked data
kind: step
step: 5
tags: [struct, typedef, arrow, linked, list, node]
source: https://en.cppreference.com/w/c/language/struct
---

Use `.` on a struct and `->` on a pointer to one. Save `next` before freeing a node.

```c
#include <stdio.h>
#include <stdlib.h>

typedef struct Node { int value; struct Node *next; } Node;

static Node *push(Node *head, int value) {
    Node *n = malloc(sizeof *n);
    if (!n) exit(1);
    *n = (Node){.value = value, .next = head};
    return n;
}
int main(void) {
    Node *list = NULL;
    for (int i = 1; i <= 3; i++) list = push(list, i);
    for (Node *n = list; n; n = n->next) printf("%d ", n->value);
    printf("\n");
    while (list) {
        Node *next = list->next;
        free(list);
        list = next;
    }
    return 0;
}
```

```output
3 2 1
```
