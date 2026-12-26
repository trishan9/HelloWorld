def sort_versions(versions):
    def key(version):
        core, _, pre = version.split("+")[0].partition("-")
        parts = (
            [(0, int(p), "") if p.isdigit() else (1, 0, p) for p in pre.split(".")] if pre else []
        )
        return [int(n) for n in core.split(".")], not pre, parts

    return sorted(versions, key=key)
