---
title: K-means clustering
kind: recipe
when: You want to group similar rows and have no labels
tags: [kmeans, clustering, centroid, unsupervised, group, segment, inertia, elbow]
source: https://scikit-learn.org/stable/modules/clustering.html#k-means
---

Assign each point to the nearest centre, move each centre to the mean of its points, repeat until nothing changes. Scale features first, or the largest unit decides everything. Bad starts give bad clusters, so run several and keep the lowest total distance. It assumes round groups.

```python
import numpy as np

def k_means(X, k, rng, rounds=50):
    centres = X[rng.choice(len(X), k, replace=False)]
    for _ in range(rounds):
        distance = ((X[:, None] - centres[None]) ** 2).sum(-1)
        label = distance.argmin(1)
        moved = np.array([X[label == j].mean(0) if (label == j).any() else centres[j] for j in range(k)])
        if np.allclose(moved, centres):
            break
        centres = moved
    return distance.min(1).sum(), label, centres

rng = np.random.default_rng(0)
X = np.concatenate([rng.normal(m, 0.2, size=(30, 2)) for m in (0, 5, 9)])
cost, label, centres = min((k_means(X, 3, rng) for _ in range(10)), key=lambda r: r[0])
print(np.sort(centres[:, 0]).round().tolist(), np.bincount(label).tolist())
```

```output
[-0.0, 5.0, 9.0] [30, 30, 30]
```
