---
title: Parse dates directly into date and time objects
kind: api
since: '3.14'
tags: [datetime, date, time, strptime, parse, format]
source: https://docs.python.org/3/library/datetime.html#datetime.date.strptime
---

`date.strptime` and `time.strptime` avoid the old `datetime.strptime(...).date()` detour. Invalid input raises `ValueError`.

```python
from datetime import date, time

print(date.strptime("07/10/2025", "%d/%m/%Y"))
print(time.strptime("18:30", "%H:%M"))
```

```output
2025-10-07
18:30:00
```
