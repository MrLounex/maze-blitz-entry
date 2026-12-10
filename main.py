"""64-Maze Blitz entry: breadth-first search per maze on a flat grid."""
import os
from collections import deque


def solve_one(rows, r, c):
    grid = b"".join(rows)
    start = grid.find(b"S")
    goal = grid.find(b"E")
    dist = [-1] * (r * c)
    dist[start] = 0
    dq = deque([start])
    while dq:
        u = dq.popleft()
        if u == goal:
            return dist[u]
        d = dist[u] + 1
        col = u % c
        if col > 0:
            v = u - 1
            if dist[v] < 0 and grid[v] != 35:
                dist[v] = d; dq.append(v)
        if col + 1 < c:
            v = u + 1
            if dist[v] < 0 and grid[v] != 35:
                dist[v] = d; dq.append(v)
        v = u - c
        if v >= 0 and dist[v] < 0 and grid[v] != 35:
            dist[v] = d; dq.append(v)
        v = u + c
        if v < r * c and dist[v] < 0 and grid[v] != 35:
            dist[v] = d; dq.append(v)
    return -1


def main():
    in_dir = os.environ.get("INPUT_DIR", "/input")
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        lines = f.read().splitlines()
    if not lines:
        return
    t = int(lines[0])
    idx = 1
    out = []
    for _ in range(t):
        r, c = map(int, lines[idx].split()); idx += 1
        rows = lines[idx:idx + r]; idx += r
        out.append(str(solve_one(rows, r, c)))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
        f.write("\n".join(out) + ("\n" if out else ""))


if __name__ == "__main__":
    main()
