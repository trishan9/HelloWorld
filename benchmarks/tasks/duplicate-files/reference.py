import hashlib


def duplicates(paths):
    groups = {}
    for path in sorted({str(p) for p in paths}):
        with open(path, "rb") as f:
            groups.setdefault(hashlib.file_digest(f, "sha256").digest(), []).append(path)
    return sorted(g for g in groups.values() if len(g) > 1)
