def spiral(grid):
    rows, out = [list(r) for r in grid], []
    while rows and rows[0]:
        out += rows.pop(0)
        rows = [list(r) for r in zip(*rows)][::-1]
    return out
