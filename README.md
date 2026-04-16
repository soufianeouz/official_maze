*This project has been created as part of the 42 curriculum by wabdi, ayafit.*

# A-Maze-ing

## Abstract
This report presents **A-Maze-ing**, a Python project focused on **procedural maze generation**, **pathfinding**, and **terminal visualization/export**. The objective is to generate a maze based on a user-defined configuration, optionally introduce loops to create *imperfect* mazes, compute a solution path using **Breadth-First Search (BFS)**, and provide both an interactive terminal experience and a reusable Python module.

The repository also ships a reusable Python package named **`mazegen-walidooo3e`** (importable as `mazegen`) that can be built into standard artifacts (`.whl` and `.tar.gz`) using `python -m build`.

---

## 1. Introduction
Maze generation is a classic problem in computer science and procedural content generation. A maze can be modeled as a graph where each cell is a node and open passages are edges. Maze generation becomes the construction of a graph with desirable properties (e.g., a spanning tree for a perfect maze), while solving becomes finding a path in that graph.

This project targets:
- A **deterministic configuration interface** (simple `KEY=VALUE` file).
- A **maze generation algorithm** that is efficient and easy to reason about.
- A **solver** that returns a shortest path.
- A **rendering/export layer** for human-readable output.
- A **reusable module** (packaged for installation with pip).

---

## 2. Project overview
### 2.1 Deliverables
- An interactive program: `a_maze_ing.py`
- A reusable package: `mazegen/` (installed via distribution name `mazegen-walidooo3e`)
- A root-level `README.md` documenting:
  - the config format,
  - the generation algorithm and rationale,
  - reusability,
  - and team/project management.

### 2.2 High-level workflow
1. Parse and validate configuration file (`mazegen.config_parser`)
2. Generate maze (`mazegen.ft_generator.MazeGenerator`)
3. Solve maze with BFS (`mazegen.ft_solver.bfs_solve`)
4. Render and export (`mazegen.ft_visualizer`)
5. Provide an interactive loop (`a_maze_ing.py`)

---

## 3. Configuration file specification (complete structure + format)
The config file uses a simple format:
- one setting per line,
- comments supported using `#`,
- values are parsed and validated.

### 3.1 Mandatory keys
```text
WIDTH=<int>
HEIGHT=<int>
ENTRY=<x>,<y>
EXIT=<x>,<y>
OUTPUT_FILE=<path>
PERFECT=<true|false>
```

### 3.2 Example
```text
WIDTH=25
HEIGHT=25
ENTRY=21,24
EXIT=0,0
OUTPUT_FILE=maze_output.txt
PERFECT=false
```

### 3.3 Validation rules (behavioral contract)
- `WIDTH` and `HEIGHT` must be integers.
- `ENTRY` and `EXIT` must be integer coordinates formatted as `x,y`.
- Coordinates must satisfy:
  - `0 <= x < WIDTH`
  - `0 <= y < HEIGHT`
- `ENTRY` and `EXIT` cannot be the same cell.
- `PERFECT` must be `true` or `false`.

---

## 4. Methodology

### 4.1 Maze representation (wall bitmask)
Each maze cell is represented as an integer bitmask encoding the presence of its walls:
- `1` = top wall
- `2` = right wall
- `4` = bottom wall
- `8` = left wall

A fully closed cell starts at `15` (all walls present). Carving a passage between adjacent cells subtracts the corresponding wall bit in both cells.

### 4.2 Maze generation algorithm chosen
The generator uses **iterative DFS wall-carving** (a “recursive backtracker” implemented with an explicit stack):
- Start at `ENTRY`
- Randomly explore unvisited neighbors
- Remove the wall between current cell and chosen neighbor
- Backtrack when stuck

This produces a **perfect maze** (a spanning tree) before any optional post-processing.

### 4.3 “42 stamp” constraint
The generator reserves a centered “42” pattern by **pre-marking some cells as visited**, preventing the carving algorithm from using them. This forces a recognizable shape inside the maze.

Because of that constraint:
- the maze must be large enough for the stamp,
- the `ENTRY` must not be inside the stamp (otherwise generation fails).

### 4.4 Imperfect mazes (advanced feature)
When `PERFECT=false`, a post-processing step removes additional random walls to create **cycles** (multiple routes).
This makes the maze less tree-like and often more interesting to solve visually.

A safety mechanism limits the number of attempts when removing walls to avoid pathological cases where the geometry becomes too constrained.

---

## 5. Why this algorithm
Iterative DFS wall-carving was selected because:
- **Simplicity:** short, maintainable implementation with clear invariants.
- **Efficiency:** linear-time behavior on grid size for generation (`O(W*H)`).
- **Quality of output:** tends to produce long corridors and aesthetically pleasing mazes.
- **Natural “perfect maze” property:** produces a spanning tree without extra work.
- **Compatibility with extensions:** allows easy addition of loops afterwards to create imperfect mazes.

---

## 6. Solver and output

### 6.1 BFS solver
The solver uses **Breadth-First Search** to compute a shortest path between `ENTRY` and `EXIT` in an unweighted grid graph.

BFS is appropriate because:
- all moves have the same cost,
- it guarantees the shortest path (in number of steps),
- it is straightforward to implement and debug.

### 6.2 Visualization and export
The project supports:
- **terminal rendering** (with optional path overlay)
- **export to a text file** at `OUTPUT_FILE`

The interactive loop (`a_maze_ing.py`) lets the user:
- generate a new maze,
- toggle path display,
- change wall color,
- quit.

---

## 7. Reusable module (what is reusable, and how)
This repository ships a reusable Python package under `mazegen/`.

### 7.1 Reusable code (library)
Importable symbols are exposed in `mazegen/__init__.py`. The reusable components include:
- `MazeGenerator` (maze generation)
- `bfs_solve` and path utilities (maze solving)
- `parse_config_file` (config parsing + validation)
- rendering/export utilities
- color helpers

Example:
```python
from mazegen import MazeGenerator, bfs_solve, path_to_directions, render_maze

gen = MazeGenerator(width=21, height=21, entry=(1, 1), exit_=(19, 19), perfect=True)
grid = gen.generate()
path = bfs_solve(grid, (1, 1), (19, 19))
print(path_to_directions(path))
print(render_maze(grid, 21, 21, path, show_path=True, wall_color="cyan"))
```

### 7.2 Non-reusable layer (application/UI)
- `a_maze_ing.py` is the interactive application wrapper around the library.
It is useful as a demo/runner but is not the “core reusable module”.

---

## 8. Packaging (build .whl / .tar.gz)
This repo is buildable with standard Python tooling.

### 8.1 Build (evaluation workflow)
```bash
python -m pip install --upgrade pip
python -m pip install --upgrade build
python -m build
```

Artifacts are created in `dist/`:
- `mazegen-walidooo3e-<version>-py3-none-any.whl`
- `mazegen-walidooo3e-<version>.tar.gz`

### 8.2 Run after installation (optional CLI)
If `pyproject.toml` defines the script entry point:
```bash
a-maze-ing config.txt
```

---

## 9. Complexity analysis
Let `N = WIDTH * HEIGHT`.

### 9.1 Generation
- DFS generation visits each cell at most once and checks a constant number of neighbors.
- Time complexity: **O(N)**
- Space complexity: **O(N)** for visited + stack in the worst case.

### 9.2 Solving (BFS)
- BFS explores each reachable cell once.
- Time complexity: **O(N)**
- Space complexity: **O(N)** for queue + predecessor map.

### 9.3 Imperfect-wall removal
- Bounded by a fixed maximum attempt count (safety cap), but in typical cases proportional to `N`.
- Practical behavior: near **O(N)**.

---

## 10. Team & project management

### 10.1 Team and roles
- we both collaborated on planning, implementation, testing, packaging, and documentation—sharing tasks and tackling them together as a team

### 10.2 Anticipated plan
1. Define config format + validation
2. Implement perfect maze generation (DFS carving)
3. Add BFS solver
4. Add renderer + exporter
5. Add imperfect option (loop creation)
6. Add interactive runner + packaging

### 10.3 How the plan evolved
- The “42 stamp” feature introduced additional constraints:
  - minimum maze dimensions,
  - entry/exit placement validation,
  - and additional failure modes that needed clear errors.
- The imperfect mode required an attempt limit and stamp-aware checks to avoid breaking the “42” shape.

### 10.4 What worked well
- Splitting code into a package (`mazegen/`) plus a thin runner (`a_maze_ing.py`) kept responsibilities clear.
- A strict config schema reduced ambiguous behavior.

### 10.5 What could be improved
- Add automated testing (unit tests for config parsing, generation invariants, BFS correctness).
- Provide multiple generation algorithms (e.g., Prim’s, Kruskal’s) and compare outputs.
- Add more display/export options (e.g., image output).

### 10.6 Tools used
- Python 3
- `pip` + `build` for packaging and artifact generation
- Standard library only for runtime

---

## 11. Resources

### 11.1 References
- Maze generation algorithms (overview): https://en.wikipedia.org/wiki/Maze_generation_algorithm
- Depth-First Search: https://en.wikipedia.org/wiki/Depth-first_search
- Breadth-First Search: https://en.wikipedia.org/wiki/Breadth-first_search
- Python packaging tutorial (pyproject.toml): https://packaging.python.org/en/latest/tutorials/packaging-projects/
- `build` documentation: https://pypa-build.readthedocs.io/

### 11.2 Artificial Intelligence usage
Artificial Intelligence tools were used in a limited way, **only for review and feedback**, including:
- proofreading and improving clarity of text explanations,
- suggesting wording improvements and spotting inconsistencies,
- highlighting potential edge cases to double-check manually.

No AI was used to implement the core code, design the algorithms, or make technical decisions for this project.

The core implementation decisions (data representation with wall bitmasks, iterative DFS carving approach, stamp constraint concept, and overall module split) remain the author’s work.