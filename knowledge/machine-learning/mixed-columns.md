---
title: Prepare numbers, categories and gaps together
kind: recipe
when: A table has text categories, missing values and numbers
tags: [pandas, missing, values, one, hot, encoding, column, transformer, categorical, impute, table, features]
source: https://scikit-learn.org/stable/modules/compose.html#columntransformer-for-heterogeneous-data
---

Put each column type through its own steps in one `ColumnTransformer`. `handle_unknown="ignore"` stops new categories from crashing predictions. Tree models do not need scaling; linear models, k-means and nearest neighbours do.

```python
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

train = pd.DataFrame({"age": [20, np.nan, 40], "city": ["Pokhara", "Kathmandu", "Pokhara"]})
prepare = ColumnTransformer(
    [
        ("num", make_pipeline(SimpleImputer(strategy="median"), StandardScaler()), ["age"]),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), ["city"]),
    ]
)
print(prepare.fit_transform(train).round(2).tolist())
print(prepare.transform(pd.DataFrame({"age": [30], "city": ["Lalitpur"]})).round(2).tolist())
```

```output
[[-1.22, 0.0, 1.0], [0.0, 1.0, 0.0], [1.22, 0.0, 1.0]]
[[0.0, 0.0, 0.0]]
```
