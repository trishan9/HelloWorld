---
title: Own memory with smart pointers
kind: step
step: 5
tags: [unique_ptr, shared_ptr, make_unique, move, RAII, virtual]
source: https://en.cppreference.com/w/cpp/memory/unique_ptr
---

Do not write `new` and `delete`. `unique_ptr` has one owner and must be moved, not copied. Base classes need a virtual destructor.

```cpp
#include <iostream>
#include <memory>
#include <vector>

struct Shape {
    virtual ~Shape() = default;
    virtual double area() const = 0;
};
struct Square : Shape {
    double s;
    explicit Square(double side) : s{side} {}
    double area() const override { return s * s; }
};
int main() {
    std::vector<std::unique_ptr<Shape>> shapes;
    auto sq = std::make_unique<Square>(3);
    shapes.push_back(std::move(sq));
    std::cout << shapes[0]->area() << ' ' << (sq == nullptr) << '\n';
}
```

```output
9 1
```
