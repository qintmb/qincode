#!/usr/bin/env python3
"""Cuts every QinCode icon from the one master rendering, and packs the .icns.

The icon is no longer drawn here: it is `site/icon-master.png`, a finished rendering,
and this script's whole job is the *cut* — masking everything outside the mark's own
rounded square to transparency, which takes the outer glow with it, and then exporting
each size from that one cleaned image so none of them can drift from the others. Run it
after the master changes, from anywhere:

    python3 assets/icon/make-icon.py        # needs Pillow; iconutil ships with macOS

It writes:
  assets/icon/qincode.png   the 1024 app-icon master: the mark on Apple's icon grid
                             (the rounded square at 824 of 1024), transparent margins —
                             what a macOS icon is expected to be shaped like
  assets/icon/Qincode.icns  what the app bundle uses, and what --install-app has
                             compiled into it
  site/qincode_*.icns       the site's own .icns, cut from the same rendering

The favicons in site/ (icon-32, icon-180, icon-512) are not written here: they are
committed assets, cut from the artwork by the site's own tooling, and this script has no
business replacing them.
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
MASTER = os.path.join(ROOT, "site", "icon-master.png")

# Supersampling for the mask: drawn at 4x and downsampled, so the cut edge is as smooth
# as the rim it follows.
SS = 4
# What counts as the mark's own colour, for the measurements below: the artwork is a
# rounded square of one saturated colour, and the halo around it is the same colour
# faded to nothing. A pixel is "the mark" when it carries enough of that colour to
# have been painted deliberately.
BLUE_MIN = 30


def measure(img):
    """The mark's rounded square, measured off the rendering rather than hardcoded.

    The artwork changes; the numbers that describe it must not be left behind in this
    file, or the next master is cut with the last one's geometry and comes out wrong.
    So the square is found by its colour and its corner radius is read off the curve:
    the topmost painted row starts the radius away from the square's own left edge.
    """
    px = img.load()

    def is_mark(x, y):
        r, g, b, a = px[x, y]
        return a > 16 and b > r + BLUE_MIN and b > 80

    xs = [x for x in range(img.width) if any(is_mark(x, y) for y in range(img.height))]
    ys = [y for y in range(img.height) if any(is_mark(x, y) for x in range(img.width))]
    if not xs or not ys:
        raise SystemExit("make-icon: the master has no mark in it")
    left, right = min(xs), max(xs)
    top, bottom = min(ys), max(ys)
    # Two pixels of slack, so the edge keeps its antialiasing.
    box = (max(left - 2, 0), max(top - 2, 0), min(right + 2, img.width), min(bottom + 2, img.height))
    # The radius: how far the topmost painted row's left edge sits from the square's
    # own left edge. A rounded square's corner curves exactly that far.
    radius = 0
    for y in range(top, bottom + 1):
        row = [x for x in range(left, right + 1) if is_mark(x, y)]
        if not row:
            continue
        radius = max(radius, min(row) - left)
    return box, radius


def cleaned():
    """The master with everything outside its rounded square made transparent."""
    img = Image.open(MASTER).convert("RGBA")
    box, radius = measure(img)
    mask = Image.new("L", (img.width * SS, img.height * SS), 0)
    x0, y0, x1, y1 = (v * SS for v in box)
    ImageDraw.Draw(mask).rounded_rectangle([x0, y0, x1, y1], radius=radius * SS, fill=255)
    img.putalpha(mask.resize(img.size, Image.LANCZOS))
    return img.crop(box)


def on_apple_grid(mark):
    """The mark placed as a macOS app icon: 824 of a transparent 1024, centred.

    The margin is not padding for its own sake — it is Apple's icon grid, the frame every
    Dock icon is drawn in, and a full-bleed icon sits visibly oversized beside them.
    """
    side = 824
    scale = side / max(mark.size)
    fitted = mark.resize((round(mark.width * scale), round(mark.height * scale)), Image.LANCZOS)
    canvas = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    canvas.paste(fitted, ((1024 - fitted.width) // 2, (1024 - fitted.height) // 2), fitted)
    return canvas


def square(mark, side):
    """The mark full-bleed at `side`, on a transparent square — the favicon shape."""
    scale = side / max(mark.size)
    fitted = mark.resize((round(mark.width * scale), round(mark.height * scale)), Image.LANCZOS)
    canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    canvas.paste(fitted, ((side - fitted.width) // 2, (side - fitted.height) // 2), fitted)
    return canvas


def main():
    mark = cleaned()
    master_img = Image.open(MASTER).convert("RGBA")

    png = os.path.join(HERE, "qincode.png")
    master = on_apple_grid(mark)
    master.save(png)
    print(f"wrote {png}")

    if sys.platform != "darwin":
        print("skipping the .icns: iconutil is macOS-only")
        return
    with tempfile.TemporaryDirectory() as tmp:
        iconset = os.path.join(tmp, "Qincode.iconset")
        os.makedirs(iconset)
        # The sizes Finder, the Dock, Launchpad and the Get Info panel actually ask for.
        for size in (16, 32, 128, 256, 512):
            master.resize((size, size), Image.LANCZOS).save(os.path.join(iconset, f"icon_{size}x{size}.png"))
            master.resize((size * 2, size * 2), Image.LANCZOS).save(
                os.path.join(iconset, f"icon_{size}x{size}@2x.png")
            )
        icns = os.path.join(HERE, "Qincode.icns")
        subprocess.run(["iconutil", "-c", "icns", iconset, "-o", icns], check=True)
        print(f"wrote {icns} ({os.path.getsize(icns) // 1024} KB)")

        # The site's own .icns, full-bleed at the two sizes they are cut at. They sit
        # beside the favicons in site/ and are named after the product.
        for side in (32, 512):
            site_iconset = os.path.join(tmp, f"site-{side}.iconset")
            os.makedirs(site_iconset)
            art = master_img.resize((side, side), Image.LANCZOS)
            for size in (16, 32, 128, 256, 512):
                art.resize((size, size), Image.LANCZOS).save(
                    os.path.join(site_iconset, f"icon_{size}x{size}.png")
                )
            site_icns = os.path.join(ROOT, "site", f"qincode_{side}x{side}_{side}x{side}.icns")
            subprocess.run(["iconutil", "-c", "icns", site_iconset, "-o", site_icns], check=True)
            print(f"wrote {site_icns}")


if __name__ == "__main__":
    main()
