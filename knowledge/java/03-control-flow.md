---
title: Loops and switch expressions
kind: step
step: 3
tags: [for, while, if, switch, arrow, enhanced, loop]
source: https://dev.java/learn/language-basics/switch-expression/
---

Arrow `switch` returns a value and does not fall through.

```java
public class Main {
    static String size(int n) {
        return switch (n) {
            case 0 -> "none";
            case 1, 2 -> "few";
            default -> "many";
        };
    }
    public static void main(String[] args) {
        for (int i = 0; i < 4; i++) System.out.print(size(i) + " ");
        System.out.println();
        for (char c : "ab".toCharArray()) System.out.println(c);
    }
}
```

```output
none few few many 
a
b
```
