"""64-Maze Blitz: fastest exact shortest-path solver for a batch of mazes.

Input (the only file in /input, named <id>.in):
    line 1: T, the number of mazes (1..64)
    per maze: a line "R C" (2..120 each), then R lines of C characters
              '.' open, '#' wall, 'S' start, 'E' exit (one S, one E)
Output (/output/<id>.out): T lines, the fewest 4-directional steps from
'S' to 'E' per maze, or -1 when 'E' cannot be reached.

Method: breadth-first search on a flat grid padded with a one-cell wall
border. The padding means every neighbour of a reachable cell is inside
the array, so the inner loop needs no row/column or bounds checks, and
visited cells are marked in the grid itself.

Two searches share that grid, picked per maze by wall density (counted
with a C-speed scan of the raw input block):

* Mostly open mazes use bidirectional BFS: one search from 'S', one from
  'E', always expanding the smaller frontier a whole layer at a time.
  Open grids, rooms and caves are crossed after visiting far fewer cells
  than a one-way search, and an 'E' sealed in a small pocket is proved
  unreachable as soon as the small 'E' side runs out of cells. The first
  meeting of the two searches is not returned blindly: the best meeting
  length seen is kept, and the search stops only when the two frontier
  distances da and db satisfy da + db + 1 >= best, because any S-E path
  not yet seen must still cross from a frontier cell of one side to the
  other side, so it cannot be shorter than da + db + 1.
* Corridor mazes (serpentine / perfect mazes, roughly half walls) use
  plain one-way BFS instead: their frontiers stay a cell or two wide, so
  the bidirectional bookkeeping (a distance array, a fresh frontier list
  per layer) costs more than it saves. The one-way queue is a plain list
  consumed through a head index, one layer at a time, and the search
  stops the moment 'E' is first seen as a neighbour, which BFS layering
  guarantees is optimal.
"""
import os


def build_grid(data, pos, r, c):
    """Copy one maze from the raw input into a wall-padded flat grid.

    The maze's r rows of c characters (each followed by a newline) start
    at data[pos]; rows are copied straight from the raw bytes, so no
    per-line objects are ever created. Returns (grid, width, start, goal,
    block_end) with start/goal as flat indices into grid.
    """
    w = c + 2  # padded width
    grid = bytearray(b"#") * ((r + 2) * w)
    block_start = pos
    for i in range(r):
        dest = (i + 1) * w + 1
        grid[dest:dest + c] = data[pos:pos + c]
        pos += c + 1  # row plus its newline
    # Locate S and E in the raw block (C-speed search), then convert the
    # raw offset (row stride c+1) to a padded-grid index (stride w).
    sr, sc = divmod(data.find(b"S", block_start, pos) - block_start, c + 1)
    er, ec = divmod(data.find(b"E", block_start, pos) - block_start, c + 1)
    start = (sr + 1) * w + sc + 1
    goal = (er + 1) * w + ec + 1
    return grid, w, start, goal, pos


def solve_uni(grid, w, start, goal):
    """One-way BFS from start; visited cells are overwritten with '#'."""
    grid[start] = 35  # mark visited ('#')
    queue = [start]
    append = queue.append
    head = 0
    dist = 0
    while head < len(queue):
        dist += 1
        level_end = len(queue)
        while head < level_end:
            u = queue[head]
            head += 1
            v = u - 1
            if grid[v] != 35:
                if v == goal:
                    return dist
                grid[v] = 35
                append(v)
            v = u + 1
            if grid[v] != 35:
                if v == goal:
                    return dist
                grid[v] = 35
                append(v)
            v = u - w
            if grid[v] != 35:
                if v == goal:
                    return dist
                grid[v] = 35
                append(v)
            v = u + w
            if grid[v] != 35:
                if v == goal:
                    return dist
                grid[v] = 35
                append(v)
    return -1


def expand(grid, dist, frontier, mark, other, nd, w, best):
    """Expand one BFS layer of a bidirectional search.

    Cells this side visits are stamped `mark` in the grid and their
    distance nd recorded in dist. A neighbour stamped `other` is a
    meeting of the two searches with total length nd + dist[neighbour];
    the smallest such total is folded into best. Returns (next_frontier,
    best). Unvisited open cells still hold '.' (46); walls hold '#' (35)
    and match neither branch.
    """
    nxt = []
    append = nxt.append
    for u in frontier:
        v = u - 1
        x = grid[v]
        if x == 46:
            grid[v] = mark
            dist[v] = nd
            append(v)
        elif x == other:
            cand = nd + dist[v]
            if cand < best:
                best = cand
        v = u + 1
        x = grid[v]
        if x == 46:
            grid[v] = mark
            dist[v] = nd
            append(v)
        elif x == other:
            cand = nd + dist[v]
            if cand < best:
                best = cand
        v = u - w
        x = grid[v]
        if x == 46:
            grid[v] = mark
            dist[v] = nd
            append(v)
        elif x == other:
            cand = nd + dist[v]
            if cand < best:
                best = cand
        v = u + w
        x = grid[v]
        if x == 46:
            grid[v] = mark
            dist[v] = nd
            append(v)
        elif x == other:
            cand = nd + dist[v]
            if cand < best:
                best = cand
    return nxt, best


def solve_bidir(grid, w, start, goal):
    """Bidirectional BFS, always expanding the smaller frontier.

    Side A (from 'S') stamps cells 1, side B (from 'E') stamps cells 2.
    Stops when a frontier empties (unreachable, unless a meeting was
    already found) or when da + db + 1 >= best, which proves no unseen
    path can beat the best meeting length found so far.
    """
    grid[start] = 1
    grid[goal] = 2
    dist = [0] * len(grid)
    fa, fb = [start], [goal]
    da = db = 0  # distance of the cells in fa / fb
    best = 10 ** 9
    while fa and fb:
        if da + db + 1 >= best:
            break
        if len(fa) <= len(fb):
            da += 1
            fa, best = expand(grid, dist, fa, 1, 2, da, w, best)
        else:
            db += 1
            fb, best = expand(grid, dist, fb, 2, 1, db, w, best)
    return best if best != 10 ** 9 else -1


def solve_one(data, pos, r, c):
    """Shortest S->E step count for one maze, or -1 if unreachable."""
    grid, w, start, goal, block_end = build_grid(data, pos, r, c)
    walls = data.count(b"#", pos, block_end)
    if walls * 25 > r * c * 11:  # over 44% walls: corridor maze
        return solve_uni(grid, w, start, goal)
    return solve_bidir(grid, w, start, goal)


def read_int(data, pos):
    """Read a decimal integer at data[pos]; return (value, pos past the
    one delimiter byte that follows it: a space or a newline)."""
    value = 0
    while 48 <= data[pos] <= 57:  # '0'..'9'
        value = value * 10 + data[pos] - 48
        pos += 1
    return value, pos + 1


def main():
    in_dir = os.environ.get("INPUT_DIR", "/input")
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    if not data:
        return
    t, pos = read_int(data, 0)
    answers = []
    for _ in range(t):
        r, pos = read_int(data, pos)
        c, pos = read_int(data, pos)
        answers.append(str(solve_one(data, pos, r, c)))
        pos += r * (c + 1)  # skip the maze block solve_one just read
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
