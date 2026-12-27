import re

UNITS = {"w": 604800, "d": 86400, "h": 3600, "m": 60, "s": 1}


def parse(text):
    match = re.fullmatch(r"\s*" + "".join(rf"(?:(\d+){u}\s*)?" for u in UNITS), text)
    if not match or not any(match.groups()):
        raise ValueError(text)
    return sum(int(n or 0) * size for n, size in zip(match.groups(), UNITS.values()))


def show(seconds):
    parts = []
    for unit, size in UNITS.items():
        count, seconds = divmod(seconds, size)
        if count:
            parts.append(f"{count}{unit}")
    return " ".join(parts) or "0s"
