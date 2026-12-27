---
title: Sort intervals or sweep over their edges
kind: recipe
when: 'You have ranges with a start and an end: bookings, meetings, overlaps or gaps'
tags: [interval, range, overlap, meeting, booking, schedule, sweep, start, end, calendar]
source: https://en.wikipedia.org/wiki/Sweep_line_algorithm
---

To find how many overlap at once, turn each range into +1 at its start and -1 at its end, then sort. Decide first whether touching counts as overlap: with tuples, -1 sorts before +1, so touching ranges do not overlap.

```python
def rooms_needed(meetings):
    edges = sorted([(s, 1) for s, _ in meetings] + [(e, -1) for _, e in meetings])
    busy = most = 0
    for _, change in edges:
        busy += change
        most = max(most, busy)
    return most

print(rooms_needed([(9, 10), (10, 11), (9, 12)]), rooms_needed([]))
```

```output
2 0
```
