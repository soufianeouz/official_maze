"""Maze visualization: terminal renderer and file exporter."""

from mazegen.ft_colors import colorize, PATH_COLOR, RESET

Grid = list[list[int]]

WALL_BLOCK = "██"
EMPTY_BLOCK = "  "


def render_maze(
    grid: Grid,
    width: int,
    height: int,
    path: list[tuple[int, int]],
    entry: tuple[int, int],
    exit_pos: tuple[int, int],
    show_path: bool,
    wall_color: str,
) -> str:
    """Render the maze as a multi-line string with ANSI colors.

    grid[y][x] holds bitmask walls: 1=N, 2=E, 4=S, 8=W.
    """
    path_set: set[tuple[int, int]] = set(path) if show_path else set()
    wall = colorize(WALL_BLOCK, wall_color)
    lines: list[str] = []

    # Top boundary
    lines.append(wall * (width * 2 + 1))

    for y in range(height):
        row_str = wall        # West boundary
        sub_str = wall        # South boundary row below

        for x in range(width):
            val = grid[y][x]

            if (x, y) == entry:
                cell_char = f"{PATH_COLOR} X{RESET}"    # entry = start = X
            elif (x, y) == exit_pos:
                cell_char = f"{PATH_COLOR} E{RESET}"    # exit = end = E
            elif show_path and (x, y) in path_set:
                cell_char = f"{PATH_COLOR}♣♣{RESET}"
            else:
                cell_char = EMPTY_BLOCK

            row_str += cell_char

            # East wall (bit 1 / value 2)
            row_str += wall if (val & 2) else EMPTY_BLOCK

            # South wall (bit 2 / value 4)
            sub_str += wall if (val & 4) else EMPTY_BLOCK

            # Corner pillar (always solid)
            sub_str += wall

        lines.append(row_str)
        lines.append(sub_str)

    return "\n".join(lines)


def export_maze(
    grid: Grid,
    width: int,
    height: int,
    entry: tuple[int, int],
    exit_: tuple[int, int],
    path_dirs: str,
    output_file: str,
) -> None:
    """Write the maze to output_file in the required format:

    - Rows of hex digits (0-F) indicating closed walls, space-separated
    - Empty line
    - Entry coordinates (x,y)
    - Exit coordinates (x,y)
    - Shortest path as cardinal directions (NESW) on a new line
    """
    lines: list[str] = []

    for y in range(height):
        row_hex = ""
        for x in range(width):
            row_hex += format(grid[y][x], "X")
        lines.append(row_hex)

    lines.append("")                              # empty line
    lines.append(f"{entry[0]},{entry[1]}")        # entry
    lines.append(f"{exit_[0]},{exit_[1]}")        # exit
    lines.append(path_dirs)                       # cardinal direction path

    content = "\n".join(lines) + "\n"

    try:
        with open(output_file, "w") as f:
            f.write(content)
    except OSError as e:
        raise OSError(
            f"Cannot write output file '{output_file}': {e}"
        ) from e
