def convert(rows, fn):
    out = []
    for index, row in enumerate(rows):
        try:
            out.append(fn(row))
        except Exception as exc:
            exc.add_note(f"row {index}: {row!r}")
            raise
    return out


def notes(exc):
    return list(getattr(exc, "__notes__", []))
