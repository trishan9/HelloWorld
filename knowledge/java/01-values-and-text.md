---
title: Program shape, variables and strings
kind: step
step: 1
tags: [class, main, String, int, var, println, format]
source: https://dev.java/learn/language-basics/
---

Code lives in classes and starts at `main`. Compare strings with `.equals`, never `==`. Dividing two ints drops the fraction.

```java
public class Main {
    public static void main(String[] args) {
        int qty = 4;
        var name = "tea";
        double total = 3.5 * qty;
        System.out.println(String.format("%d x %s = %.2f", qty, name, total));
        System.out.println(7 / 2 + " " + 7 / 2.0 + " " + 7 % 2);
        System.out.println(name.equals("tea") + " " + name.length() + " " + name.charAt(0));
    }
}
```

```output
4 x tea = 14.00
3 3.5 1
true 3 t
```
