---
title: vector, map and range-for
kind: step
step: 2
tags: [vector, map, unordered_map, range, for, sort]
source: https://en.cppreference.com/w/cpp/container
---

Loop with `const auto&` to avoid copies. `map[key]` inserts a missing key; use `contains` or `find` to only look.

```cpp
#include <algorithm>
#include <iostream>
#include <map>
#include <string>
#include <vector>

int main() {
    std::vector<int> nums{3, 1, 2};
    nums.push_back(5);
    std::sort(nums.begin(), nums.end());
    for (const auto& n : nums) std::cout << n << ' ';
    std::cout << '\n';
    std::map<std::string, int> counts;
    for (const auto& w : {"b", "a", "b"}) ++counts[w];
    for (const auto& [word, n] : counts) std::cout << word << n << ' ';
    std::cout << counts.contains("z") << '\n';
}
```

```output
1 2 3 5 
a1 b2 0
```
