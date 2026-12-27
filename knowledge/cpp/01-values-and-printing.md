---
title: Variables, strings and output
kind: step
step: 1
tags: [iostream, string, auto, cout, format]
source: https://en.cppreference.com/w/cpp/string/basic_string
---

Use `std::string`, not `char*`. `auto` infers a type. Prefer `const` for values that do not change.

```cpp
#include <format>
#include <iostream>
#include <string>

int main() {
    const std::string name = "tea";
    int qty = 4;
    auto total = 3.5 * qty;
    std::cout << std::format("{} x {} = {:.2f}\n", qty, name, total);
    std::cout << 7 / 2 << ' ' << 7 / 2.0 << ' ' << name.size() << ' ' << name + "!" << '\n';
}
```

```output
4 x tea = 14.00
3 3.5 3 tea!
```
