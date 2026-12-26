---
title: Pick a first model
kind: recipe
when: You are starting a new prediction problem
tags: [choose, model, baseline, gradient, boosting, random, forest, linear, which, algorithm, tabular, text, image]
source: https://scikit-learn.org/stable/machine_learning_map.html
---

Start with a dummy baseline, then a linear model, then gradient boosting; for tables, boosting is hard to beat. Use pretrained models for text, images and audio rather than training from zero. Add complexity only when it beats the simpler model by more than the spread between folds.

```python
from sklearn.datasets import load_breast_cancer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X, y = load_breast_cancer(return_X_y=True)
models = {
    "dummy": DummyClassifier(),
    "linear": make_pipeline(StandardScaler(), LogisticRegression()),
    "boosting": HistGradientBoostingClassifier(max_iter=50, random_state=0),
}
scores = {name: cross_val_score(m, X, y, cv=3).mean() for name, m in models.items()}
print(round(scores["dummy"], 2), scores["linear"] > 0.9, scores["boosting"] > 0.9)
```

```output
0.63 True True
```
