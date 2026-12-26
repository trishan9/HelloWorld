---
title: Cosine similarity search
kind: recipe
when: You search embeddings or find the most similar items
tags: [cosine, similarity, embedding, nearest, neighbour, vector, search, retrieval, rag, knn]
source: https://scikit-learn.org/stable/modules/metrics.html#cosine-similarity
---

Scale every vector to length 1 once; then a dot product is the cosine. `argpartition` finds the top k without a full sort. Embed queries and documents with the same model. Exact search is fine up to about a million vectors.

```python
import numpy as np

def unit(v):
    return v / np.clip(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12, None)

def top_k(query, docs, k):
    scores = unit(docs) @ unit(query)
    best = np.argpartition(-scores, k - 1)[:k]
    return [(int(i), round(float(scores[i]), 2)) for i in best[np.argsort(-scores[best])]]

docs = np.array([[1.0, 0.0], [0.0, 2.0], [3.0, 3.0], [-1.0, 0.0]])
print(top_k(np.array([10.0, 1.0]), docs, 2))
```

```output
[(0, 1.0), (2, 0.77)]
```
