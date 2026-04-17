#!/usr/bin/env python3
"""ft_a_maze_ing.py – Interactive terminal loop for A-Maze-ing (42 Network)."""

import sys
import os

from mazegen.ft_config_parser import parse_config_file, ConfigDict
from mazegen.ft_generator import MazeGenerator
from mazegen.ft_solver import bfs_solve, path_to_directions
from mazegen.ft_visualizer import render_maze, export_maze
from mazegen.ft_colors import next_color, COLOR_NAMES


def _clear() -> None:
    """Clear the terminal screen."""
    os.system("cls" if os.name == "nt" else "clear")


def _generate_and_solve(
    cfg: ConfigDict,
) -> tuple[list[list[int]], list[tuple[int, int]], str]:
    """Generate maze and compute solution; return (grid, path, directions)."""
    gen = MazeGenerator(
        width=cfg["WIDTH"],
        height=cfg["HEIGHT"],
        entry=cfg["ENTRY"],
        exit_=cfg["EXIT"],
        perfect=cfg["PERFECT"],
        seed=cfg.get("SEED", None)
    )
    grid = gen.generate()
    path = bfs_solve(grid, cfg["ENTRY"], cfg["EXIT"])
    directions = path_to_directions(path)
    return grid, path, directions


def _display(
    cfg: ConfigDict,
    grid: list[list[int]],
    path: list[tuple[int, int]],
    show_path: bool,
    wall_color: str,
) -> None:
    """Clear screen and print the maze plus the interactive menu."""
    _clear()
    print(
        render_maze(
            grid,
            cfg["WIDTH"],
            cfg["HEIGHT"],
            path,
            cfg["ENTRY"],
            cfg["EXIT"],
            show_path,
            wall_color,
        )
    )
    path_status = "ON" if show_path else "OFF"
    print(
        f"\n  Maze {cfg['WIDTH']}x{cfg['HEIGHT']}  |  "
        f"Path: {path_status}  |  Color: {wall_color}"
    )
    print(
        "  [G] New maze   [P] Toggle path   "
        "[C] Change color   [Q] Quit"
    )


def _read_key() -> str:
    """Read a single character from stdin (cross-platform)."""
    try:
        import tty
        import termios
        fd = sys.stdin.fileno()

        # 1. Save normal terminal
        old = termios.tcgetattr(fd)
        try:
            # 2. Switch to game mode
            tty.setraw(fd)
            ch = sys.stdin.read(1)
        finally:
            # 4. Restore normal terminal
            termios.tcsetattr(fd, termios.TCSADRAIN, old)
        return ch.lower()
    except Exception:
        # Fallback: use regular input (e.g., non-TTY environments)
        try:
            line = input("Enter command (G/P/C/Q): ")
            return line.strip().lower()[:1] if line.strip() else ""
        except EOFError:
            return "q"


def interactive_loop(cfg: ConfigDict) -> None:
    """Run the interactive terminal loop."""
    wall_color = COLOR_NAMES[1]
    show_path = False

    try:
        grid, path, directions = _generate_and_solve(cfg)
    except ValueError as e:
        print(f"Error generating maze: {e}")
        sys.exit(1)

    except RuntimeError as e:
        print(f"[!] Generation Failed: {e}")
        print("Tip: Try increasing the width/height or set PERFECT=True.")
        return

    # Export initial maze
    try:
        export_maze(
            grid,
            cfg["WIDTH"],
            cfg["HEIGHT"],
            cfg["ENTRY"],
            cfg["EXIT"],
            directions,
            cfg["OUTPUT_FILE"],
        )
    except OSError as e:
        print(f"Warning: could not write output file: {e}")

    while True:
        _display(cfg, grid, path, show_path, wall_color)

        key = _read_key()

        if key == "q":
            _clear()
            print("\nGoodbye!")
            break

        elif key == "g":
            try:
                grid, path, directions = _generate_and_solve(cfg)
                try:
                    export_maze(
                        grid,
                        cfg["WIDTH"],
                        cfg["HEIGHT"],
                        cfg["ENTRY"],
                        cfg["EXIT"],
                        directions,
                        cfg["OUTPUT_FILE"],
                    )
                except OSError as e:
                    print(f"Warning: could not write output file: {e}")
            except ValueError as e:
                print(f"Error: {e}")

        elif key == "p":
            show_path = not show_path

        elif key == "c":
            wall_color = next_color(wall_color)


def main() -> None:
    """Entry point: parse config and start interactive loop."""
    if len(sys.argv) != 2:
        print("Usage: python3 ft_a_maze_ing.py <config_file>")
        sys.exit(1)

    config_path = sys.argv[1]

    try:
        cfg = parse_config_file(config_path)
    except (OSError, ValueError) as e:
        print(f"Configuration error: {e}")
        sys.exit(1)

    interactive_loop(cfg)


if __name__ == "__main__":
    main()
