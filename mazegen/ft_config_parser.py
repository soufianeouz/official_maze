import sys
import os
from typing import Any


ConfigDict = dict[str, Any]


def _parse_coordinate(value: str) -> tuple[int, int]:
    """Manually extract x,y integers from a string like '0,0'."""
    comma_pos = value.find(",")
    if comma_pos == -1:
        raise ValueError(f"Invalid coordinate format: {value}")
    try:
        x = int(value[:comma_pos].strip())
        y = int(value[comma_pos + 1:].strip())
    except ValueError:
        raise ValueError(f"Coordinates must be integers: {value}")
    return (x, y)


def _validate_parameters(config: ConfigDict) -> None:
    """Check for missing keys and impossible maze logic."""
    mandatory = ["WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT"]
    for key in mandatory:
        if key not in config:
            raise ValueError(f"Missing mandatory key: {key}")

    w: int = config["WIDTH"]
    h: int = config["HEIGHT"]
    if w < 0 or h < 0:
        raise ValueError("WIDTH and HEIGHT can not be negative")
    for label in ("ENTRY", "EXIT"):
        x, y = config[label]
        if not (0 <= x < w and 0 <= y < h):
            raise ValueError(
                f"{label} {(x, y)} is outside {w}x{h} bounds"
            )

    if config["ENTRY"] == config["EXIT"]:
        raise ValueError("ENTRY and EXIT cannot be the same cell")


def parse_config_file(filepath: str) -> ConfigDict:
    """Read and parse a config file; return a validated settings dict."""
    config: ConfigDict = {}

    try:
        with open(filepath, "r") as f:
            for line in f:
                comment_idx = line.find("#")
                if comment_idx != -1:
                    line = line[:comment_idx]
                line = line.strip()
                if not line:
                    continue

                equal_idx = line.find("=")
                if equal_idx == -1:
                    raise ValueError(f"Syntax error (missing '='): {line}")

                key = line[:equal_idx].strip()
                val = line[equal_idx + 1:].strip()
                key = key.upper()
                if key in ("WIDTH", "HEIGHT"):
                    try:
                        config[key] = int(val)
                    except ValueError:
                        raise ValueError(f"{key} must be an integer: {val}")
                elif key in ("ENTRY", "EXIT"):
                    config[key] = _parse_coordinate(val)
                elif key == "PERFECT":
                    if val.lower() == "true":
                        config[key] = True
                    elif val.lower() == "false":
                        config[key] = False
                    else:
                        raise ValueError(
                            f"PERFECT must be True or False: {val}"
                        )
                elif key == "OUTPUT_FILE":
                    if not val.endswith(".txt"):
                        raise ValueError(
                            f"OUTPUT_FILE must be a .txt file: {val}"
                        )

                    if val == filepath:
                        raise ValueError(
                            "OUTPUT_FILE cannot have the same name as "
                            "the input config file"
                        )
                    config[key] = val

                elif key == "SEED":
                    try:
                        config[key] = int(val)
                    except ValueError:
                        raise ValueError(f"SEED must be an integer: {val}")
    except OSError as e:
        raise OSError(f"Cannot open config file '{filepath}': {e}") from e

    _validate_parameters(config)
    return config


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python3 ft_config_parser.py ft_config.txt")
        sys.exit(1)
    input_file = os.path.basename(sys.argv[1])
    try:
        settings = parse_config_file(input_file)
        print("Settings loaded successfully:")
        print(settings)
    except (OSError, ValueError) as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
