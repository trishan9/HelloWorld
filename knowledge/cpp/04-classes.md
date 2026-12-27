---
title: Classes and constructors
kind: step
step: 4
tags: [class, constructor, private, member, const, method]
source: https://en.cppreference.com/w/cpp/language/classes
---

Set members in the initialiser list. Mark methods that change nothing `const`. If your members clean up after themselves, write no destructor.

```cpp
#include <iostream>
#include <stdexcept>

class Account {
public:
    explicit Account(int start) : balance_{start} {}
    void withdraw(int amount) {
        if (amount > balance_) throw std::runtime_error("too much");
        balance_ -= amount;
    }
    int balance() const { return balance_; }

private:
    int balance_;
};

int main() {
    Account a{10};
    a.withdraw(4);
    std::cout << a.balance() << '\n';
    try {
        a.withdraw(99);
    } catch (const std::exception& e) {
        std::cout << e.what() << '\n';
    }
}
```

```output
6
too much
```
