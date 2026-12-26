---
title: Scaled dot-product attention
kind: recipe
when: You build, read or debug a transformer
tags: [attention, transformer, query, key, value, mask, causal, softmax, self, attention, llm]
source: https://arxiv.org/abs/1706.03762
---

Every token compares its query with all keys, then averages the values by those weights. Divide by √d or softmax becomes too sharp. A causal mask sets future positions to -inf **before** softmax. Shapes: `(tokens, d) @ (d, tokens)` gives `(tokens, tokens)`.

```python
import numpy as np

def attention(q, k, v, causal=False):
    scores = q @ k.T / np.sqrt(q.shape[-1])
    if causal:
        scores = np.where(np.tri(len(q), len(k), dtype=bool), scores, -np.inf)
    weights = np.exp(scores - scores.max(-1, keepdims=True))
    weights /= weights.sum(-1, keepdims=True)
    return weights @ v, weights

x = np.eye(3)
out, weights = attention(x, x, x, causal=True)
print(weights.round(2).tolist())
print(out.shape, bool(np.allclose(weights.sum(-1), 1)))
```

```output
[[1.0, 0.0, 0.0], [0.36, 0.64, 0.0], [0.26, 0.26, 0.47]]
(3, 3) True
```
