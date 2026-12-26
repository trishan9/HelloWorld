---
title: Linear regression by gradient descent
kind: recipe
when: You need to write a training loop yourself, or explain how models learn
tags: [gradient, descent, linear, regression, loss, learning, rate, training, loop, numpy, from, scratch]
source: https://en.wikipedia.org/wiki/Gradient_descent
---

Repeat: predict, measure the error, step against the gradient. Loss that grows means the learning rate is too high; scale the features first. For the mean squared error the gradient is `2/n * X.T @ (X @ w - y)`. Check yours against a numerical estimate.

```python
import numpy as np

rng = np.random.default_rng(0)
X = np.c_[np.ones(200), rng.normal(size=(200, 1))]
y = X @ np.array([3.0, 2.0]) + rng.normal(scale=0.1, size=200)
loss = lambda w: np.mean((X @ w - y) ** 2)
grad = lambda w: 2 / len(y) * X.T @ (X @ w - y)

w = np.zeros(2)
step = np.array([1e-6, 0])
print(np.isclose((loss(w + step) - loss(w - step)) / 2e-6, grad(w)[0]))
for _ in range(200):
    w -= 0.1 * grad(w)
print(w.round(1))
```

```output
True
[3. 2.]
```
