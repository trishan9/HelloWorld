def decode(text):
    stack, out, digits = [], "", ""
    for ch in text:
        if ch.isdigit():
            digits += ch
            continue
        if ch == "[":
            if not digits:
                raise ValueError("missing count")
            stack.append((out, int(digits)))
            out, digits = "", ""
            continue
        if digits:
            raise ValueError("count without group")
        if ch == "]":
            if not stack:
                raise ValueError("unexpected ]")
            before, count = stack.pop()
            out = before + out * count
        else:
            out += ch
    if stack or digits:
        raise ValueError("unfinished")
    return out
