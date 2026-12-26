---
title: Streams, lambdas and Optional
kind: step
step: 5
tags: [stream, lambda, map, filter, collect, groupingBy, Optional]
source: https://dev.java/learn/api/streams/
---

A stream can be used once. End it with `toList()`, `collect(...)`, `sum()` or similar; nothing runs until then.

```java
import java.util.*;
import java.util.stream.*;

public class Main {
    public static void main(String[] args) {
        var words = List.of("tea", "milk", "jam");
        System.out.println(words.stream().filter(w -> w.length() == 3).map(String::toUpperCase).toList());
        System.out.println(words.stream().mapToInt(String::length).sum());
        Map<Integer, Long> bySize = words.stream()
            .collect(Collectors.groupingBy(String::length, TreeMap::new, Collectors.counting()));
        System.out.println(bySize);
        Optional<String> hit = words.stream().filter(w -> w.startsWith("z")).findFirst();
        System.out.println(hit.orElse("none"));
    }
}
```

```output
[TEA, JAM]
10
{3=2, 4=1}
none
```
