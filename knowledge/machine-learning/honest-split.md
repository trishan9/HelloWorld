---
title: Split data before you learn anything from it
kind: recipe
when: You train any model and want a score you can trust
tags: [train, test, split, leakage, pipeline, scaling, holdout, evaluate, stratify]
source: https://scikit-learn.org/stable/common_pitfalls.html
---

Fit scalers, encoders and feature selection on the training part only. A `Pipeline` does this for you, also inside cross-validation. Use `stratify=y` for classes. Split by time for forecasts, and by person if one person has several rows.

```python
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X, y = load_breast_cancer(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, stratify=y, random_state=0)
model = make_pipeline(StandardScaler(), LogisticRegression())
model.fit(X_train, y_train)
print(len(X_train), len(X_test), model.score(X_test, y_test) > 0.95)
```

```output
426 143 True
```
