from collections import deque


def steps(grid):
    start = next((r, c) for r, row in enumerate(grid) for c, x in enumerate(row) if x == "S")
    queue, seen = deque([(start, frozenset(), 0)]), {(start, frozenset())}
    while queue:
        (r, c), keys, dist = queue.popleft()
        if grid[r][c] == "E":
            return dist
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if not (0 <= nr < len(grid) and 0 <= nc < len(grid[0])):
                continue
            cell = grid[nr][nc]
            if cell == "#" or (cell in "ABCD" and cell.lower() not in keys):
                continue
            held = keys | {cell} if cell.islower() else keys
            if ((nr, nc), held) not in seen:
                seen.add(((nr, nc), held))
                queue.append(((nr, nc), held, dist + 1))
    return -1
