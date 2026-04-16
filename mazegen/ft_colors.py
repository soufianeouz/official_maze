_ESC = "\033["
RESET = f"{_ESC}0m"

COLORS: dict[str, str] = {
    "red":     f"{_ESC}31m",
    "green":   f"{_ESC}32m",
    "yellow":  f"{_ESC}33m",
    "blue":    f"{_ESC}34m",
    "magenta": f"{_ESC}35m",
    "cyan":    f"{_ESC}36m",
    "white":   f"{_ESC}37m",
}

COLOR_NAMES: list[str] = list(COLORS.keys())

PATH_COLOR = f"{_ESC}93m"


def colorize(text: str, color: str) -> str:
    code = COLORS.get(color, "")
    if not code:
        return text
    return f"{code}{text}{RESET}"


def next_color(current: str) -> str:
    try:
        idx = COLOR_NAMES.index(current)
    except ValueError:
        return COLOR_NAMES[0]
    return COLOR_NAMES[(idx + 1) % len(COLOR_NAMES)]
