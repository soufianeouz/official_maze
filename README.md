*This project has been created as part of the 42 curriculum by Selouizg, Ycherraj.*

# A-Maze-ing

A Python maze generator that reads a configuration file, generates a maze (perfect or imperfect), displays it interactively in the terminal, and exports it to a text file. The generation logic is also packaged as a reusable Python module (`mazegen`).

---

## Description

A-Maze-ing generates grid-based mazes using an **iterative DFS wall-carving** algorithm (recursive backtracker). Each maze cell is stored as a wall bitmask. The maze optionally embeds a visible **"42" pattern** made of fully closed cells, supports a **perfect** mode (single unique path) and an **imperfect** mode (loops allowed), and always computes the shortest solution via **BFS**.

The interactive terminal loop lets you regenerate, show/hide the solution path, and change wall colors — all without restarting the program.

---

## Instructions

### Requirements

- Python 3.10 or later
- Dependencies listed in `requirements.txt`

### Install dependencies

```bash
make install
# or manually:
pip install -r requirements.txt
```

### Run

```bash
make run
# or directly:
python3 a_maze_ing.py config.txt
```

### Interactive controls

| Key | Action |
|-----|--------|
| `G` | Generate a new maze |
| `P` | Toggle solution path on/off |
| `C` | Cycle wall color |
| `Q` | Quit |

### Debug

```bash
make debug
```

### Lint

```bash
make lint
```

### Clean

```bash
make clean
```

### Build the reusable package

```bash
pip install --upgrade build
python -m build
# artifacts appear in dist/
```

---

## Configuration file format

The program takes a single `.txt` config file as argument. One `KEY=VALUE` per line. Lines starting with `#` are comments and are ignored. Keys are **case-insensitive**.

| Key | Type | Description | Example |
|-----|------|-------------|---------|
| `WIDTH` | int | Number of columns | `WIDTH=25` |
| `HEIGHT` | int | Number of rows | `HEIGHT=25` |
| `ENTRY` | x,y | Entry cell coordinates | `ENTRY=0,0` |
| `EXIT` | x,y | Exit cell coordinates | `EXIT=24,24` |
| `OUTPUT_FILE` | path | Output filename (must end in `.txt`) | `OUTPUT_FILE=maze_output.txt` |
| `PERFECT` | bool | `true` = single solution path, `false` = loops allowed | `PERFECT=true` |
| `SEED` | int | Optional. Fixes randomness for reproducible output | `SEED=42` |

**Validation rules:**
- `WIDTH` and `HEIGHT` must be positive integers.
- `ENTRY` and `EXIT` must lie inside the maze bounds and cannot be the same cell.
- `OUTPUT_FILE` must end in `.txt` and cannot share the same name as the config file.
- Neither `ENTRY` nor `EXIT` may fall inside the "42" stamp area.
- The "42" stamp requires at least 9×7. Smaller mazes skip the stamp and print a warning.

**Default config file (`config.txt`):**
```text
WIDTH=25
HEIGHT=25
ENTRY=0,0
EXIT=24,24
OUTPUT_FILE=maze_output.txt
PERFECT=true
SEED=42
```

---

## Maze generation algorithm

The generator uses **iterative DFS wall-carving** (the *recursive backtracker*):

1. Pre-mark cells that form the "42" pattern as already visited.
2. Start at `ENTRY`. Mark it visited. Push it onto a stack.
3. While the stack is not empty:
   - Look at the top cell.
   - If it has unvisited neighbors, pick one at random, carve the wall between them, mark the neighbor visited, push it.
   - Otherwise, pop the stack (backtrack).
4. If `PERFECT=false`, a post-processing pass randomly removes additional north walls to introduce loops.

### Why this algorithm?

- **Simple and short** — easy to read, maintain, and reason about.
- **O(N) time and space** — linear in the number of cells.
- **Produces a perfect maze by construction** — the spanning-tree property comes for free.
- **Easy to extend** — imperfect mode required only a small post-processing step.
- **Good aesthetic output** — tends to produce long, winding corridors that look great in the terminal.

---

## Output file format

One uppercase hexadecimal character per cell encodes closed walls as a 4-bit bitmask:

| Bit | Value | Direction |
|-----|-------|-----------|
| 0 (LSB) | 1 | North |
| 1 | 2 | East |
| 2 | 4 | South |
| 3 | 8 | West |

A set bit means the wall is **closed**. Cells are written row by row, one row per line. After a blank line, three more lines follow: entry coordinates, exit coordinates, and the shortest path as a string of `N`, `E`, `S`, `W` characters.

```
9F9F...
...

0,0
24,24
SSEENNESS...
```

---

## Reusable module — `mazegen`

The `mazegen/` directory is a standalone Python package installable via pip. It exposes the full generation, solving, rendering, and config-parsing stack. See `mazegen/README.md` for the full API reference.

### Install from the built artifact

```bash
pip install dist/mazegen-0.1.0-py3-none-any.whl
# or from the tarball:
pip install dist/mazegen-0.1.0.tar.gz
```

### Quick example

```python
from mazegen import MazeGenerator, bfs_solve, path_to_directions, render_maze

gen = MazeGenerator(
    width=21,
    height=21,
    entry=(0, 0),
    exit_=(20, 20),
    perfect=True,
    seed=42,          # omit for a random maze
)
grid = gen.generate()

path = bfs_solve(grid, gen.entry, gen.exit_)
print(path_to_directions(path))   # e.g. "SSEENESSWW..."

print(render_maze(
    grid, gen.width, gen.height,
    path, gen.entry, gen.exit_,
    show_path=True,
    wall_color="cyan",
))
```

### Grid structure

`gen.grid` is a `list[list[int]]` indexed as `grid[y][x]`. Each integer is a bitmask where bit 0 = north wall, bit 1 = east wall, bit 2 = south wall, bit 3 = west wall. A set bit means the wall is closed.

---

## Team & project management

### Roles

Both team members (wabdi, ayafit) collaborated equally on all parts: planning, implementation, debugging, packaging, and documentation.

### Planning

1. Config parsing and validation
2. Perfect maze generation (DFS wall-carving)
3. BFS solver
4. Terminal renderer and file exporter
5. Imperfect mode (loop removal)
6. Interactive runner and pip packaging

### How it evolved

- The "42 stamp" constraint required pre-marking cells before carving, plus additional entry/exit placement validation and a minimum-size check.
- The imperfect mode needed a stamp-aware wall-removal step with a safety attempt limit to avoid breaking the "42" shape.
- The seed feature needed to be placed at the top of `generate()` to cover both the carving pass and the imperfect post-processing.

### What worked well

- Separating the library (`mazegen/`) from the runner (`a_maze_ing.py`) kept each layer focused.
- A strict config schema with clear error messages caught bad inputs early.

### What could be improved

- Add automated unit tests (pytest) covering config parsing, generation invariants, and BFS correctness.
- Support multiple generation algorithms (Prim's, Kruskal's) selectable via config.
- Provide image export (PNG) in addition to terminal rendering.

### Tools used

- Python 3.12, standard library only (no third-party runtime dependencies)
- `pip` + `python -m build` for packaging
- `flake8` and `mypy` for linting and type checking

---

## Resources

### References

- Maze generation algorithms: https://en.wikipedia.org/wiki/Maze_generation_algorithm
- Recursive backtracker (DFS): https://weblog.jamisbuck.org/2010/12/27/maze-generation-recursive-backtracking
- Breadth-First Search: https://en.wikipedia.org/wiki/Breadth-first_search
- Python packaging guide: https://packaging.python.org/en/latest/tutorials/packaging-projects/
- `build` documentation: https://pypa-build.readthedocs.io/

### AI usage

AI tools were used only for **review and wording feedback** — proofreading explanations, flagging potential edge cases, and suggesting clearer phrasing for documentation. No AI was used to write or design the core algorithm, data structures, or architecture. All technical decisions (bitmask representation, DFS carving, BFS solving, stamp pre-marking, module split) are the authors' own work.
