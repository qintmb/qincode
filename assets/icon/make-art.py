#!/usr/bin/env python3
"""Cuts the splash drawing out of the icon master, as the half-block bitmap the TUI paints.

The About box and the splash carry a drawing of the mark, and that drawing is not read from
a file at run time: it is a bitmap held as one letter per pixel, six flat colours chosen by
how bright the pixel is, and a `.` wherever nothing is painted. This script makes that bitmap
from `site/icon-master.png` and prints it as the Rust constants `src/ui.rs` holds, so the two
can never drift apart: change the artwork, run this, paste what it prints.

    ~/.local/bin/uv run --with pillow python assets/icon/make-art.py

It writes the constants to stdout. `make-icon.py` is the other half of the same pipeline: it
cuts the .icns and the PNG the app bundle carries.
"""
import importlib.util
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

# The ladder the drawing is quantized to, darkest first, matching the colours `about_ink`
# in src/ui.rs paints them with.
LADDER = "emrs lp".replace(" ", "")

# The two sizes the drawing is kept in: the wide one beside the About box's text, the narrow
# one the splash shows on its own.
SIZES = {"ABOUT_ART_WIDE": (31, 27), "ABOUT_ART_NARROW": (27, 26)}


def icon_script():
    """`make-icon.py`, loaded by path: it owns the cut, this script must not cut twice."""
    spec = importlib.util.spec_from_file_location("make_icon", os.path.join(HERE, "make-icon.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def luminance(r, g, b):
    return 0.299 * r + 0.587 * g + 0.114 * b


def art_rows(mark, cols, rows):
    """The mark as one letter per pixel, fitted into the grid without being stretched."""
    scale = min(cols / mark.width, rows / mark.height)
    width = max(1, round(mark.width * scale))
    height = max(1, round(mark.height * scale))
    grid = mark.resize((width, height), Image.LANCZOS)
    # The drawing sits in the middle of its grid, the margins left unpainted.
    left = (cols - width) // 2
    top = (rows - height) // 2
    canvas = Image.new("RGBA", (cols, rows), (0, 0, 0, 0))
    canvas.paste(grid, (left, top), grid)

    pixels = list(canvas.get_flattened_data()) if hasattr(canvas, "get_flattened_data") else list(canvas.getdata())

    out = []
    for y in range(rows):
        line = []
        for x in range(cols):
            r, g, b, a = pixels[y * cols + x]
            if a <= 128:
                line.append(".")
                continue
            # Absolute brightness, not a stretch of the artwork's own range: the artwork's
            # darkest colour is its body, and stretching it to the bottom of the ladder
            # would paint the body the same shade as the background it sits on.
            step = round(luminance(r, g, b) / 255 * (len(LADDER) - 1))
            line.append(LADDER[max(0, min(len(LADDER) - 1, step))])
        out.append("".join(line))
    return out


def main():
    mark = icon_script().cleaned()
    for name, (cols, rows) in SIZES.items():
        print(f"const {name}: &[&str] = &[")
        for line in art_rows(mark, cols, rows):
            print(f'    "{line}",')
        print("];")
        print()


if __name__ == "__main__":
    main()
