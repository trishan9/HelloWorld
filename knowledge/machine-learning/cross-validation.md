---
title: Compare models with cross-validation
kind: recipe
when: Data is limited and you must choose between models or settings
tags: [cross, validation, kfold, compare, model, hyperparameter, grid, search, tuning, folds]
source: https://scikit-learn.org/stable/modules/cross_validation.html
---

Average over several splits and look at the spread, not only the mean. Tune settings on the training part, then use the test set once at the end. Picking a model by its test score makes that score too optimistic.

```python
from sklearn.datasets import load_iris
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_score
from sklearn.neighbors import KNeighborsClassifier

X, y = load_iris(return_X_y=True)
folds = StratifiedKFold(5, shuffle=True, random_state=0)
scores = cross_val_score(KNeighborsClassifier(), X, y, cv=folds)
print(len(scores), scores.mean() > 0.9, scores.std() < 0.1)
search = GridSearchCV(KNeighborsClassifier(), {"n_neighbors": [1, 5, 101]}, cv=folds).fit(X, y)
print(search.best_params_["n_neighbors"] != 101)
```

```output
5 True True
True
```
