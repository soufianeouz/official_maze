# mazegen

A reusable Python package for grid-based maze generation, solving, rendering, and configuration parsing.

Install it with pip from the pre-built artifact at the root of the repository:

```bash
pip install mazegen-0.1.0-py3-none-any.whl
# or
pip install mazegen-0.1.0.tar.gz
```

---

## Public API

All symbols below are importable directly from `mazegen`:

```python
from mazegen import (
    MazeGenerator,
    bfs_solve,
    path_to_directions,
    render_maze,
    export_maze,
    parse_config_file,
    next_color,
    COLOR_NAMES,
)
```

---

## MazeGenerator

The main class. Encapsulates maze generation using iterative DFS wall-carving.

```python
class MazeGenerator:
    def __init__(
        self,
        width: int,
        height: int,
        entry: tuple[int, int],
        exit_: tuple[int, int],
        perfect: bool,
        seed: int | None = None,
    ) -> None: ...

    def generate(self) -> list[list[int]]: ...
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `width` | `int` | Number of columns (must be ≥ 9 for the "42" stamp) |
| `height` | `int` | Number of rows (must be ≥ 7 for the "42" stamp) |
| `entry` | `tuple[int, int]` | `(x, y)` of the entry cell |
| `exit_` | `tuple[int, int]` | `(x, y)` of the exit cell |
| `perfect` | `bool` | `True` = single path only; `False` = loops allowed |
| `seed` | `int \| None` | Optional random seed for reproducibility |

### `generate() -> list[list[int]]`

Generates and returns the maze grid. Also stores it in `self.grid`.

The grid is indexed as `grid[y][x]`. Each integer is a wall bitmask:

| Bit | Value | Wall direction |
|-----|-------|----------------|
| 0 (LSB) | 1 | North |
| 1 | 2 | East |
| 2 | 4 | South |
| 3 | 8 | West |

A **set** bit means the wall is **closed**. A **clear** bit means the wall is **open** (passage exists).

### Raises

- `ValueError` — if entry or exit falls inside the "42" stamp area.
- `RuntimeError` — if imperfect wall-removal cannot complete (maze too constrained).

---

## Basic usage example

```python
from mazegen import MazeGenerator, bfs_solve, path_to_directions

# 1. Instantiate
gen = MazeGenerator(
    width=21,
    height=21,
    entry=(0, 0),
    exit_=(20, 20),
    perfect=True,
)

# 2. Generate
grid = gen.generate()

# 3. Inspect a cell
cell = grid[0][0]
has_south_wall = bool(cell & 4)
print(f"Cell (0,0) south wall closed: {has_south_wall}")

# 4. Solve
path = bfs_solve(grid, gen.entry, gen.exit_)
print(f"Solution length: {len(path)} steps")

# 5. Get cardinal directions
directions = path_to_directions(path)
print(directions)   # e.g. "SSEENESWW..."
```

---

## Custom parameters — size and seed

```python
gen = MazeGenerator(
    width=35,
    height=20,
    entry=(0, 0),
    exit_=(34, 19),
    perfect=False,   # imperfect: loops allowed
    seed=1337,       # fixed seed → same maze every run
)
grid = gen.generate()
```

Omitting `seed` (or passing `None`) produces a different maze on each run.

---

## Accessing the generated structure and solution

```python
from mazegen import MazeGenerator, bfs_solve, path_to_directions, render_maze

gen = MazeGenerator(width=15, height=15, entry=(0, 0), exit_=(14, 14), perfect=True, seed=7)
grid = gen.generate()

# Raw grid (list[list[int]], indexed grid[y][x])
print(grid[0][0])           # bitmask for top-left cell
print(len(grid))            # height
print(len(grid[0]))         # width

# Solution path — list of (x, y) tuples from entry to exit
path = bfs_solve(grid, gen.entry, gen.exit_)
print(path[0])              # == gen.entry
print(path[-1])             # == gen.exit_

# Human-readable directions (string of N/E/S/W)
directions = path_to_directions(path)
print(directions)

# Terminal rendering
output = render_maze(
    grid,
    gen.width,
    gen.height,
    path,
    gen.entry,
    gen.exit_,
    show_path=True,
    wall_color="white",   # any name from COLOR_NAMES
)
print(output)
```

---

## Exporting to a file

```python
from mazegen import MazeGenerator, bfs_solve, path_to_directions, export_maze

gen = MazeGenerator(width=25, height=25, entry=(0, 0), exit_=(24, 24), perfect=True)
grid = gen.generate()
path = bfs_solve(grid, gen.entry, gen.exit_)
directions = path_to_directions(path)

export_maze(
    grid,
    gen.width,
    gen.height,
    gen.entry,
    gen.exit_,
    directions,
    "my_maze.txt",
)
```

The output file format is one uppercase hex digit per cell (row by row), followed by a blank line, then entry coordinates, exit coordinates, and the direction string — each on its own line.

---

## Available wall colors

```python
from mazegen import COLOR_NAMES, next_color

print(COLOR_NAMES)        # list of color name strings
color = next_color("white")   # cycles to the next color
```

---

## parse_config_file

```python
from mazegen import parse_config_file

cfg = parse_config_file("config.txt")
# cfg is a dict with keys: WIDTH, HEIGHT, ENTRY, EXIT, OUTPUT_FILE, PERFECT, and optionally SEED
print(cfg["WIDTH"], cfg["HEIGHT"])
print(cfg.get("SEED"))   # None if not set
```

---

## Module structure

| File | Contents |
|------|----------|
| `ft_generator.py` | `MazeGenerator` class, DFS carving, "42" stamp, imperfect post-processing |
| `ft_solver.py` | `bfs_solve`, `path_to_directions` |
| `ft_visualizer.py` | `render_maze`, `export_maze` |
| `ft_config_parser.py` | `parse_config_file`, `ConfigDict` |
| `ft_colors.py` | `colorize`, `next_color`, `COLOR_NAMES`, `PATH_COLOR`, `RESET` |
| `__init__.py` | Re-exports all public symbols |
