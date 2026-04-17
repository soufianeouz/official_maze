import random

Grid = list[list[int]]


def _apply_42_stamp(
    visited: list[list[bool]], width: int, height: int
) -> set[tuple[int, int]]:
    """Mark cells for the '42' logo pattern as pre-visited."""
    digit_four = [
        (0, 0), (2, 0),
        (0, 1), (2, 1),
        (0, 2), (1, 2), (2, 2),
        (2, 3),
        (2, 4),
    ]
    digit_two = [
        (0, 0), (1, 0), (2, 0),
        (2, 1),
        (0, 2), (1, 2), (2, 2),
        (0, 3),
        (0, 4), (1, 4), (2, 4),
    ]

    if width < 9 or height < 7:
        raise ValueError("Maze too small for the '42' stamp.")

    x_offset = (width - 7) // 2
    y_offset = (height - 5) // 2

    stamp_coords = set()

    for x, y in digit_four:
        visited[y_offset + y][x_offset + x] = True
        stamp_coords.add((x_offset + x, y_offset + y))

    for x, y in digit_two:
        visited[y_offset + y][x_offset + x + 4] = True
        stamp_coords.add((x_offset + x + 4, y_offset + y))

    return stamp_coords


def _get_unvisited_neighbors(
    x: int,
    y: int,
    width: int,
    height: int,
    visited: list[list[bool]],
) -> list[tuple[int, int, int, int]]:
    """Return (nx, ny, wall_curr, wall_next) list for unvisited neighbors."""
    neighbors: list[tuple[int, int, int, int]] = []

    # "N": 1,   0001 -> North (Up)
    # "E": 2,   0010 -> East (Right)
    # "S": 4,   0100 -> South (Down)
    # "W": 8    1000 -> West (Left)

    if y > 0 and not visited[y - 1][x]:
        neighbors.append((x, y - 1, 1, 4))
    if y < height - 1 and not visited[y + 1][x]:
        neighbors.append((x, y + 1, 4, 1))
    if x < width - 1 and not visited[y][x + 1]:
        neighbors.append((x + 1, y, 2, 8))
    if x > 0 and not visited[y][x - 1]:
        neighbors.append((x - 1, y, 8, 2))
    return neighbors


def _carve_maze(
    grid: Grid,
    visited: list[list[bool]],
    start_pos: tuple[int, int],
    width: int,
    height: int,
    seed: int | None
) -> None:
    """Iterative DFS wall-carving starting from start_pos."""

    x, y = start_pos
    visited[y][x] = True
    stack: list[tuple[int, int]] = [(x, y)]
    while stack:
        curr_x, curr_y = stack[-1]
        neighbors = _get_unvisited_neighbors(
            curr_x, curr_y, width, height, visited
        )
        if neighbors:
            nx, ny, wall_curr, wall_next = random.choice(neighbors)
            grid[curr_y][curr_x] -= wall_curr
            grid[ny][nx] -= wall_next
            visited[ny][nx] = True
            stack.append((nx, ny))
        else:
            stack.pop()


def _make_imperfect(
    grid: Grid,
    width: int,
    height: int,
    stamp_coords: set[tuple[int, int]]
) -> None:
    if width < 3 or height < 3:
        return

    walls_to_remove = (width * height) // 20
    removed = 0
    attempts = 0
    max_attempts = 1000

    while removed < walls_to_remove and attempts < max_attempts:
        attempts += 1
        x = random.randint(1, width - 2)
        y = random.randint(1, height - 2)

        if (x, y) in stamp_coords or (x, y - 1) in stamp_coords:
            continue

        if grid[y][x] & 1:
            grid[y][x] -= 1
            grid[y - 1][x] -= 4
            removed += 1
    if attempts >= max_attempts and removed < walls_to_remove:
        raise RuntimeError(
            "Maze geometry too restricted."
        )


class MazeGenerator:
    """Encapsulates maze generation using iterative DFS wall-carving."""

    def __init__(
        self,
        width: int,
        height: int,
        entry: tuple[int, int],
        exit_: tuple[int, int],
        perfect: bool,
        seed: int | None = None
    ) -> None:
        self.width = width
        self.height = height
        self.entry = entry
        self.exit_ = exit_
        self.perfect = perfect
        self.grid: Grid = []
        self.seed = seed

    def generate(self) -> Grid:
        """Generate and return the maze grid (grid[y][x], bitmask walls)."""
        grid = []

        for i in range(self.height):
            row = []
            for j in range(self.width):
                row.append(15)
            grid.append(row)

        visited = []

        for i in range(self.height):
            row = []
            for j in range(self.width):
                row.append(False)
            visited.append(row)
        stamp_coords = _apply_42_stamp(visited, self.width, self.height)

        # Ensure entry/exit are not inside the blocked "42" area
        # (otherwise maze is invalid)
        ex, ey = self.entry
        if visited[ey][ex]:
            raise ValueError("Entry coordinate is blocked by the 42 stamp.")

        ex, ey = self.exit_
        if visited[ey][ex]:
            raise ValueError("Exit coordinate is blocked by the 42 stamp.")

        if self.seed is not None:
            random.seed(self.seed)

        _carve_maze(
            grid, visited, self.entry, self.width, self.height, self.seed
        )

        if not self.perfect:
            _make_imperfect(grid, self.width, self.height, stamp_coords)

        self.grid = grid
        return grid
