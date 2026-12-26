def merge(intervals):
    done, current = [], {}
    for start, end, label in sorted(intervals):
        if label in current and start <= current[label][1]:
            current[label][1] = max(current[label][1], end)
        else:
            current[label] = [start, end, label]
            done.append(current[label])
    return sorted(tuple(x) for x in done)
