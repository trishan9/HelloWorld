from pathlib import Path


def find(root, pattern, skip=()):
    root, found = Path(root), []
    for folder, dirs, files in root.walk():
        dirs[:] = [d for d in dirs if d not in skip]
        for name in files:
            relative = (folder / name).relative_to(root)
            if relative.full_match(pattern):
                found.append(relative.as_posix())
    return sorted(found)
