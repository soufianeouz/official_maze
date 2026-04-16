"""mazegen – A-Maze-ing maze generation package."""

from mazegen.ft_generator import MazeGenerator
from mazegen.ft_solver import bfs_solve, path_to_directions
from mazegen.ft_config_parser import parse_config_file
from mazegen.ft_visualizer import render_maze, export_maze
from mazegen.ft_colors import next_color, COLOR_NAMES

__all__ = [
    "MazeGenerator",
    "bfs_solve",
    "path_to_directions",
    "parse_config_file",
    "render_maze",
    "export_maze",
    "next_color",
    "COLOR_NAMES",
]
