---
title: Records, sealed interfaces and patterns
kind: step
step: 4
since: '21'
tags: [record, sealed, interface, pattern, matching, switch, permits, data]
source: https://dev.java/learn/pattern-matching/
---

A `record` is an immutable data class with constructor, accessors (`p.x()`), `equals` and `toString`. A `switch` over a sealed interface needs no `default`.

```java
public class Main {
    sealed interface Shape permits Circle, Rect {}
    record Circle(double r) implements Shape {}
    record Rect(double w, double h) implements Shape {}

    static double area(Shape s) {
        return switch (s) {
            case Circle c -> 3 * c.r() * c.r();
            case Rect(double w, double h) -> w * h;
        };
    }
    public static void main(String[] args) {
        System.out.println(area(new Circle(2)) + " " + area(new Rect(2, 3)));
        System.out.println(new Rect(1, 2) + " " + new Rect(1, 2).equals(new Rect(1, 2)));
    }
}
```

```output
12.0 6.0
Rect[w=1.0, h=2.0] true
```
