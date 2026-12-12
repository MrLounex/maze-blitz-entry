# maze-blitz-entry

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/MrLounex/maze-blitz-entry/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/MrLounex/maze-blitz-entry/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Fast exact shortest-path solver for the
[64-Maze Blitz](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
bounty. It reads a batch of up to 64 grid mazes from `/input/<id>.in`
(first line `T`; per maze a line `R C` then `R` rows of `.` / `#` / `S` /
`E`) and writes one line per maze to `/output/<id>.out`: the fewest
4-directional steps from `S` to `E`, or `-1` if `E` is unreachable.

## How it works

Each maze is copied from the raw input bytes into a flat grid padded with
a one-cell wall border, so the search loop needs no bounds or row/column
checks and marks visited cells in the grid itself. Per maze, wall density
picks the search:

- **Mostly open mazes** — bidirectional BFS from `S` and `E`, always
  expanding the smaller frontier one layer at a time, stopping once the
  frontier distances prove the best meeting length found is optimal.
  This crosses open grids after visiting far fewer cells and proves a
  sealed-off `E` unreachable almost immediately.
- **Corridor mazes** (over 44% walls: serpentine / perfect mazes) —
  plain one-way BFS with a list queue and head index, stopping the
  moment `E` is first seen.

## Run it

```sh
python3 main.py   # reads /input/<id>.in, writes /output/<id>.out
```

`INPUT_DIR` / `OUTPUT_DIR` environment variables can point elsewhere for
local testing.

---

<sub>Entered on [make.fun](https://make.fun/?ref=lounex-v&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>
