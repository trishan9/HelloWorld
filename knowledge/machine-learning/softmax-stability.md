---
title: Softmax and cross-entropy without overflow
kind: recipe
when: You turn scores into probabilities or write a classification loss
tags: [softmax, cross, entropy, logits, numerical, stability, overflow, nan, log, probability, loss]
source: https://en.wikipedia.org/wiki/LogSumExp
---

`exp(1000)` overflows to infinity and gives `nan`. Subtract the maximum first; the result is the same. Compute the loss from raw scores with log-softmax. In PyTorch, `CrossEntropyLoss` expects raw scores, so do not apply softmax before it.

```python
import numpy as np

def log_softmax(scores):
    shifted = scores - scores.max(axis=-1, keepdims=True)
    return shifted - np.log(np.exp(shifted).sum(axis=-1, keepdims=True))

def cross_entropy(scores, labels):
    return -log_softmax(scores)[np.arange(len(labels)), labels].mean()

scores = np.array([[1000.0, 999.0], [0.0, 0.0]])
print(np.exp(log_softmax(scores)).round(3).tolist())
print(round(float(cross_entropy(scores, [0, 1])), 3))
```

```output
[[0.731, 0.269], [0.5, 0.5]]
0.503
```
