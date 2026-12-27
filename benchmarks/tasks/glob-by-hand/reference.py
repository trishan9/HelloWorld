def matches(pattern, text):
    parts, i = [], 0
    while i < len(pattern):
        ch = pattern[i]
        if ch == "\\":
            i += 1
            parts.append(("set", {(pattern[i], pattern[i])}, False))
        elif ch == "[":
            end = pattern.index("]", i + 1)
            body = pattern[i + 1 : end]
            negate = body.startswith("!")
            body, ranges, j = body[negate:], set(), 0
            while j < len(body):
                if j + 2 < len(body) and body[j + 1] == "-":
                    ranges.add((body[j], body[j + 2]))
                    j += 3
                else:
                    ranges.add((body[j], body[j]))
                    j += 1
            parts.append(("set", ranges, negate))
            i = end
        elif ch in "*?":
            parts.append((ch, None, False))
        else:
            parts.append(("set", {(ch, ch)}, False))
        i += 1
    row = [True] + [False] * len(text)
    for kind, ranges, negate in parts:
        if kind == "*":
            for k in range(1, len(row)):
                row[k] = row[k] or row[k - 1]
            continue
        new = [False] * len(row)
        for k, ch in enumerate(text):
            hit = kind == "?" or any(a <= ch <= b for a, b in ranges) != negate
            new[k + 1] = row[k] and hit
        row = new
    return row[-1]
