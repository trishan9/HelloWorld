---
title: Spot and fix overfitting
kind: recipe
when: Training scores are great but new data does badly
tags: [overfitting, regularization, bias, variance, underfitting, validation, early, stopping, ridge, depth]
source: https://scikit-learn.org/stable/auto_examples/model_selection/plot_underfitting_overfitting.html
---

Compare training and validation scores. Both poor: underfitting, so use a richer model or better features. A big gap: overfitting, so add data, simplify the model, regularise or stop early.

```python
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeRegressor

rng = np.random.default_rng(0)
X = rng.uniform(0, 6, size=(200, 1))
y = np.sin(X[:, 0]) + rng.normal(scale=0.4, size=200)
X_train, X_val, y_train, y_val = train_test_split(X, y, random_state=0)
results = {}
for depth in (1, 4, None):
    tree = DecisionTreeRegressor(max_depth=depth, random_state=0).fit(X_train, y_train)
    results[depth] = (tree.score(X_train, y_train), tree.score(X_val, y_val))
print("no limit fits training perfectly:", results[None][0] > 0.99)
print("best on new data:", max(results, key=lambda d: results[d][1]))
```

```output
no limit fits training perfectly: True
best on new data: 4
```
