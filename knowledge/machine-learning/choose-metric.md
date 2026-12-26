---
title: Choose a metric that matches the problem
kind: recipe
when: One class is rare, or some mistakes cost more than others
tags: [metric, accuracy, precision, recall, f1, imbalanced, confusion, matrix, rare, fraud]
source: https://scikit-learn.org/stable/modules/model_evaluation.html
---

With 1% fraud, always answering "no" is 99% accurate and useless. Precision: how many alarms were right. Recall: how many real cases were found. Always compare with a dummy baseline.

```python
from sklearn.metrics import accuracy_score, confusion_matrix, precision_score, recall_score

truth = [0] * 95 + [1] * 5
lazy = [0] * 100
useful = [0] * 92 + [1] * 3 + [1] * 4 + [0]
for name, guess in (("lazy", lazy), ("useful", useful)):
    print(
        name,
        accuracy_score(truth, guess),
        round(precision_score(truth, guess, zero_division=0), 2),
        recall_score(truth, guess),
    )
print(confusion_matrix(truth, useful).tolist())
```

```output
lazy 0.95 0.0 0.0
useful 0.96 0.57 0.8
[[92, 3], [1, 4]]
```
