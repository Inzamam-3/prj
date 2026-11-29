"""A tiny, colorful hello from Python."""

import os
import sys


def paint(text: str, color: int) -> str:
    """Wrap text in an ANSI color when the terminal supports it."""
    if not sys.stdout.isatty() or os.getenv("NO_COLOR"):
        return text
    return f"\033[1;{color}m{text}\033[0m"


def main() -> None:
    lines = [
        "╭──────────────────────────────────────────────╮",
        "│                                              │",
        "│       ✦  A little Python magic  ✦           │",
        "│                                              │",
        "│          Hello, world!                       │",
        "│                                              │",
        "│       Keep making curious things.            │",
        "│                                              │",
        "╰──────────────────────────────────────────────╯",
    ]

    for index, line in enumerate(lines):
        color = 36 if index in (0, 1, 8) else 35 if index in (2, 6) else 33
        if index == 4:
            line = line.replace("Hello, world!", paint("Hello, world!", 92))
            print(line)
        else:
            print(paint(line, color))


if __name__ == "__main__":
    main()
