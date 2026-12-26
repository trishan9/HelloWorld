---
title: References, const and lambdas
kind: step
step: 3
tags: [reference, const, lambda, capture, function]
source: https://en.cppreference.com/w/cpp/language/reference
---

Pass big objects as `const T&`, and use `T&` only to change the caller's value. Lambdas capture by copy `[=]` or by reference `[&]`; never keep a reference to a dead local.

```cpp
#include <algorithm>
#include <iostream>
#include <string>
#include <vector>

void shout(std::string& s) { s += "!"; }
std::size_t longest(const std::vector<std::string>& v) {
    std::size_t best = 0;
    for (const auto& s : v) best = std::max(best, s.size());
    return best;
}
int main() {
    std::string s = "hi";
    shout(s);
    std::cout << s << ' ' << longest({"a", "abc"}) << '\n';
    int limit = 2;
    std::vector<int> v{1, 2, 3, 4};
    std::cout << std::count_if(v.begin(), v.end(), [limit](int n) { return n > limit; }) << '\n';
}
```

```output
hi! 3
2
```
