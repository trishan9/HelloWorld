---
title: Templates, concepts and optional
kind: step
step: 6
tags: [template, concept, optional, variant, generic, nullopt]
source: https://en.cppreference.com/w/cpp/utility/optional
---

Return `std::optional` when there may be no result. Concepts such as `std::integral` give readable template errors.

```cpp
#include <concepts>
#include <iostream>
#include <optional>
#include <vector>

template <typename T>
std::optional<T> largest(const std::vector<T>& v) {
    if (v.empty()) return std::nullopt;
    T best = v[0];
    for (const T& x : v)
        if (x > best) best = x;
    return best;
}
template <std::integral T>
bool is_even(T n) { return n % 2 == 0; }

int main() {
    std::cout << *largest<int>({1, 9, 3}) << ' ' << largest<int>({}).value_or(-1) << '\n';
    std::cout << is_even(4) << '\n';
}
```

```output
9 -1
1
```
