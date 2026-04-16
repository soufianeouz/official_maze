"""BFS maze solver and path-to-directions converter."""

from collections import deque

Grid = list[list[int]]

# Wall bitmask constants (matching generator.py convention: grid[y][x])
NORTH = 1   # y decreases
EAST = 2    # x increases
SOUTH = 4   # y increases
WEST = 8    # x decreases

# Map from (dy, dx) delta to cardinal direction letter
_DELTA_TO_DIR = {
    (1, 0):  "S",   # dy=+1 → South
    (-1, 0): "N",   # dy=-1 → North
    (0, 1):  "E",   # dx=+1 → East
    (0, -1): "W",   # dx=-1 → West
}


def bfs_solve(
    maze: Grid,
    start: tuple[int, int],
    end: tuple[int, int],
) -> list[tuple[int, int]]:
    """BFS solver; returns list of (x, y) coordinates from start to end.

    Coordinate convention: x is column (0..width-1), y is row (0..height-1).
    The maze grid is indexed as maze[y][x].
    Wall bits: 1=North, 2=East, 4=South, 8=West.
    """
    if start == end:
        return [start]

    height = len(maze)
    width = len(maze[0]) if height > 0 else 0

    parents: dict[tuple[int, int], tuple[int, int]] = {}
    visited: set[tuple[int, int]] = {start}
    to_visit: deque[tuple[int, int]] = deque([start])

    while to_visit:
        cx, cy = to_visit.popleft()
        # cy, cx = to_visit.popleft()
        cell = maze[cy][cx]

        if (cx, cy) == end:
            break

        # North: y decreases
        if not (cell & NORTH):
            nx, ny = cx, cy - 1
            if 0 <= nx < width and 0 <= ny < height:
                if (nx, ny) not in visited:
                    visited.add((nx, ny))
                    to_visit.append((nx, ny))
                    parents[(nx, ny)] = (cx, cy)

        # East: x increases
        if not (cell & EAST):
            nx, ny = cx + 1, cy
            if 0 <= nx < width and 0 <= ny < height:
                if (nx, ny) not in visited:
                    visited.add((nx, ny))
                    to_visit.append((nx, ny))
                    parents[(nx, ny)] = (cx, cy)

        # South: y increases
        if not (cell & SOUTH):
            nx, ny = cx, cy + 1
            if 0 <= nx < width and 0 <= ny < height:
                if (nx, ny) not in visited:
                    visited.add((nx, ny))
                    to_visit.append((nx, ny))
                    parents[(nx, ny)] = (cx, cy)

        # West: x decreases
        if not (cell & WEST):
            nx, ny = cx - 1, cy
            if 0 <= nx < width and 0 <= ny < height:
                if (nx, ny) not in visited:
                    visited.add((nx, ny))
                    to_visit.append((nx, ny))
                    parents[(nx, ny)] = (cx, cy)

    if end not in visited:
        return []

    path: deque[tuple[int, int]] = deque()
    current = end
    while current != start:
        path.appendleft(current)
        current = parents[current]
    path.appendleft(start)
    return list(path)


def path_to_directions(path: list[tuple[int, int]]) -> str:
    if len(path) < 2:
        return ""

    directions: list[str] = []
    for i in range(1, len(path)):
        cx, cy = path[i - 1]
        nx, ny = path[i]

        dx = nx - cx   # forward delta (current → next)
        dy = ny - cy

        direction = _DELTA_TO_DIR.get((dy, dx))  # dict is (dy, dx)

        if direction is None:
            raise ValueError(
                f"Invalid step from (x:{cx}, y:{cy}) to (x:{nx}, y:{ny}): "
                f"non-adjacent cells"
            )
        directions.append(direction)
    return "".join(directions)