---
title: List, Map and Set
kind: step
step: 2
tags: [List, ArrayList, Map, HashMap, Set, collection, sort, merge]
source: https://dev.java/learn/api/collections-framework/
---

Generics need object types: `Integer`, not `int`. `List.of` cannot be changed; wrap it in `new ArrayList<>(...)`. `HashMap` has no order; use `TreeMap` for sorted keys.

```java
import java.util.*;

public class Main {
    public static void main(String[] args) {
        List<Integer> nums = new ArrayList<>(List.of(3, 1, 2));
        nums.add(5);
        Collections.sort(nums);
        System.out.println(nums + " " + nums.get(0) + " " + nums.size());
        Map<String, Integer> counts = new TreeMap<>();
        for (String w : "b a b".split(" ")) counts.merge(w, 1, Integer::sum);
        System.out.println(counts + " " + counts.getOrDefault("z", 0));
    }
}
```

```output
[1, 2, 3, 5] 1 4
{a=1, b=2} 0
```
