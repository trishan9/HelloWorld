---
title: Exceptions and try-with-resources
kind: step
step: 6
tags: [try, catch, finally, throw, exception, AutoCloseable]
source: https://dev.java/learn/exceptions/
---

Checked exceptions must be caught or declared with `throws`; subclasses of `RuntimeException` need not be. Resources in `try (...)` close themselves.

```java
public class Main {
    static class Conn implements AutoCloseable {
        public void close() { System.out.println("closed"); }
    }
    static int parse(String s) {
        try {
            return Integer.parseInt(s);
        } catch (NumberFormatException e) {
            throw new IllegalArgumentException("bad number: " + s, e);
        }
    }
    public static void main(String[] args) {
        try (var c = new Conn()) {
            System.out.println(parse("42"));
            parse("x");
        } catch (IllegalArgumentException e) {
            System.out.println(e.getMessage());
        }
    }
}
```

```output
42
closed
bad number: x
```
