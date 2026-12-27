def flatten(data, prefix=""):
    out = {}
    for key, value in data.items():
        path = prefix + key.replace("\\", "\\\\").replace(".", "\\.")
        if isinstance(value, dict) and value:
            out |= flatten(value, path + ".")
        else:
            out[path] = value
    return out


def unflatten(flat):
    root, leaves, parents = {}, set(), set()
    for path, value in flat.items():
        parts = split(path)
        node = root
        for i, part in enumerate(parts[:-1], 1):
            parents.add(tuple(parts[:i]))
            if tuple(parts[:i]) in leaves:
                raise ValueError(path)
            node = node.setdefault(part, {})
        if tuple(parts) in parents:
            raise ValueError(path)
        leaves.add(tuple(parts))
        node[parts[-1]] = value
    return root


def split(path):
    parts, chars = [""], iter(path)
    for ch in chars:
        if ch == "\\":
            parts[-1] += next(chars)
        elif ch == ".":
            parts.append("")
        else:
            parts[-1] += ch
    return parts
