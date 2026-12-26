def diff(old, new):
    out = []

    def walk(a, b, path):
        if type(a) is not type(b):
            out.append(("change", path, a, b))
            return
        if isinstance(a, dict):
            left, right = a, b
        elif isinstance(a, list):
            left, right = dict(enumerate(a)), dict(enumerate(b))
        else:
            if a != b:
                out.append(("change", path, a, b))
            return
        for key in left.keys() | right.keys():
            here = (*path, key)
            if key not in right:
                out.append(("remove", here, left[key], None))
            elif key not in left:
                out.append(("add", here, None, right[key]))
            else:
                walk(left[key], right[key], here)

    walk(old, new, ())
    return sorted(out, key=lambda d: tuple(map(repr, d[1])))
