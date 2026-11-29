#!/usr/bin/env python3
"""Build the full-width README preview images (1316 px wide).

All images share the width of the complete-gallery grids so the README
reads as one consistent column on GitHub:

  assets/previews/readme/dark-vs-light.png
  assets/previews/readme/size-variants.png
  assets/previews/readme/status-cursors.gif
  assets/previews/readme/counting-hands.gif
  assets/previews/readme/windows-roles.png   (decoded from windows/*.cur)

Requires the capes in theme/ and the Windows schemes in windows/
(run build_windows_cursors.py first).

Usage:
  python3 source/build_readme_previews.py
"""

from __future__ import annotations

import plistlib
import struct
from math import lcm
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import build_light_theme as lb
import build_windows_cursors as wb

ROOT = Path(__file__).resolve().parent.parent
OUT_DIRS = [
    ROOT / "assets" / "previews" / "readme",
    ROOT / "MonoRound-Compact" / "assets" / "previews" / "readme",
]
WIDTH = 1316
MARGIN = 24
GAP = 16
HEADER = 104


def load(stem: str) -> dict:
    with (ROOT / "theme" / f"{stem}.cape").open("rb") as handle:
        return plistlib.load(handle)


def canvas(height: int, title: str, subtitle: str) -> Image.Image:
    image = Image.new("RGB", (WIDTH, height), lb.PAGE_BG)
    draw = ImageDraw.Draw(image)
    draw.text((MARGIN, 26), title, fill=lb.TITLE_COLOR, font=lb.font(30, True))
    draw.text((MARGIN, 68), subtitle, fill=lb.SUBTITLE_COLOR, font=lb.font(16))
    return image


def card(image: Image.Image, box: tuple[int, int, int, int]) -> None:
    ImageDraw.Draw(image).rounded_rectangle(
        box, radius=18, fill=lb.CARD_WHITE, outline=lb.CARD_BORDER, width=1)


def split_panel(base: Image.Image, x: int, y: int, w: int, h: int,
                cursor: Image.Image | None = None,
                cursors: tuple[Image.Image, Image.Image] | None = None) -> None:
    """Split light/dark panel; same cursor on both halves (or a pair)."""
    bg = lb.split_background(w, h, radius=12)
    base.alpha_composite(bg, (x, y))
    left, right = cursors if cursors else (cursor, cursor)
    lb.paste_centered(base, left, x + w // 4, y + h // 2)
    lb.paste_centered(base, right, x + 3 * w // 4, y + h // 2)


def label(draw: ImageDraw.ImageDraw, text: str, cx: int, y: int,
          size: int = 14, bold: bool = False, color=None) -> None:
    font = lb.font(size, bold)
    bounds = draw.textbbox((0, 0), text, font=font)
    draw.text((cx - (bounds[2] - bounds[0]) / 2, y), text,
              fill=color or lb.LABEL_COLOR, font=font)


def columns(count: int) -> list[tuple[int, int]]:
    width = (WIDTH - 2 * MARGIN - (count - 1) * GAP) // count
    return [(MARGIN + i * (width + GAP), width) for i in range(count)]


# --------------------------------------------------------------------------

def dark_vs_light(dark: dict, light: dict) -> Image.Image:
    names = ["arrow", "pointinghand", "ibeam", "wait"]
    panel_h = 230
    height = HEADER + panel_h + 52 + MARGIN
    image = canvas(height, "Dark and light",
                   "Identical geometry — black fill with a white outline, or "
                   "white fill with a black outline. Shown at 3×.").convert("RGBA")
    for (x, w), cape, name in zip(columns(2), (dark, light), ("Dark", "Light")):
        card(image, (x, HEADER, x + w - 1, HEADER + panel_h + 44))
        inner_w = w - 20
        bg = lb.split_background(inner_w, panel_h - 10, radius=12)
        image.alpha_composite(bg, (x + 10, HEADER + 10))
        # Light half: four cursors, dark half: the same four.
        slot = inner_w // 2 // len(names)
        for half in range(2):
            for i, cur in enumerate(names):
                frame = lb.cursor_frame(cape, cur, scale=3)
                cx = x + 10 + half * inner_w // 2 + slot * i + slot // 2
                lb.paste_centered(image, frame, cx, HEADER + 10 + (panel_h - 10) // 2)
        draw = ImageDraw.Draw(image)
        label(draw, f"{name} · Mono Round Compact{'' if name == 'Dark' else ' Light'}",
              x + w // 2, HEADER + panel_h + 12, 15, True)
    return image.convert("RGB")


def size_variants(capes: dict) -> Image.Image:
    names = ["arrow", "pointinghand"]
    sizes = [("small", "Small · 0.75×"), ("medium", "Medium · 1×"),
             ("large", "Large · 1.5×")]
    row_h = 210
    height = HEADER + 2 * (row_h + 44) + GAP + MARGIN
    image = canvas(height, "Three sizes, two colors",
                   "Small, Medium (the original compact scale) and Large — "
                   "every panel uses the same 2.5× preview scale.").convert("RGBA")
    for row, color in enumerate(("dark", "light")):
        y = HEADER + row * (row_h + 44 + GAP)
        for (x, w), (size_key, size_label) in zip(columns(3), sizes):
            card(image, (x, y, x + w - 1, y + row_h + 43))
            inner_w, inner_h = w - 20, row_h - 10
            bg = lb.split_background(inner_w, inner_h, radius=12)
            image.alpha_composite(bg, (x + 10, y + 10))
            cape = capes[(color, size_key)]
            half = inner_w // 2
            for side in range(2):
                frames = [lb.cursor_frame(cape, n, scale=2.5) for n in names]
                slot = half // len(names)
                for i, frame in enumerate(frames):
                    lb.paste_centered(image, frame,
                                      x + 10 + side * half + slot * i + slot // 2,
                                      y + 10 + inner_h // 2)
            draw = ImageDraw.Draw(image)
            label(draw, f"{color.capitalize()} · {size_label}", x + w // 2,
                  y + row_h + 12, 15, True)
    return image.convert("RGB")


def animated_panels(cape_pairs, names, titles, title, subtitle, scale):
    """Animated GIF: one card per cursor on a split light/dark panel."""
    entries = [cape_pairs[0]["Cursors"][lb.NAME_TO_ID[n]] for n in names]
    counts = [int(e["FrameCount"]) for e in entries]
    durations = {round(float(e["FrameDuration"]), 3)
                 for e, c in zip(entries, counts) if c > 1}
    assert len(durations) == 1, "panels need a shared frame duration"
    total = lcm(*counts)
    duration_ms = max(20, round(durations.pop() * 1000 / 10) * 10)
    panel_h = 250
    height = HEADER + panel_h + 52 + MARGIN
    base = canvas(height, title, subtitle)
    frames = []
    for step in range(total):
        image = base.copy().convert("RGBA")
        for (x, w), name, caption, count in zip(columns(len(names)), names,
                                                titles, counts):
            card(image, (x, HEADER, x + w - 1, HEADER + panel_h + 44))
            frame = lb.cursor_frame(cape_pairs[0], name, frame=step % count,
                                    scale=scale)
            split_panel(image, x + 10, HEADER + 10, w - 20, panel_h - 10,
                        cursor=frame)
            draw = ImageDraw.Draw(image)
            label(draw, caption, x + w // 2, HEADER + panel_h + 12, 15, True)
        frames.append(image.convert("RGB"))
    return frames, duration_ms


def decode_cur(data: bytes, index: int) -> Image.Image:
    w, _, _, _, _, _, _, offset = struct.unpack_from("<BBBBHHII", data, 6 + 16 * index)
    size = w or 256
    pixels = np.frombuffer(data, np.uint8, size * size * 4, offset + 40)
    pixels = pixels.reshape(size, size, 4)[::-1][:, :, [2, 1, 0, 3]]
    return Image.fromarray(pixels.copy(), "RGBA")


def windows_roles() -> Image.Image:
    roles = [(slot, name, key) for slot, name, key in wb.SCHEME_ORDER
             if not (key == "pointer" and slot != "Arrow")]
    per_row = 7
    rows = (len(roles) + per_row - 1) // per_row
    cell_h = 150
    section_h = 40 + rows * (cell_h + GAP)
    height = HEADER + 2 * section_h + MARGIN
    image = canvas(height, "Windows pointer roles",
                   "Decoded from the medium .cur/.ani files at 2× (64 px box). "
                   "Handwriting, Location and Person Select use Normal Select."
                   ).convert("RGBA")
    for sec, (stem, caption) in enumerate((("MonoRound-Compact", "Dark"),
                                           ("MonoRound-Compact-Light", "Light"))):
        y0 = HEADER + sec * section_h
        ImageDraw.Draw(image).text((MARGIN, y0 + 6), caption,
                                   fill=lb.TITLE_COLOR, font=lb.font(18, True))
        for i, (_, name, key) in enumerate(roles):
            col, row = i % per_row, i // per_row
            x, w = columns(per_row)[col]
            y = y0 + 40 + row * (cell_h + GAP)
            card(image, (x, y, x + w - 1, y + cell_h - 1))
            path = ROOT / "windows" / stem / f"{key}{'.ani' if key in ('working', 'busy') else '.cur'}"
            data = path.read_bytes()
            if path.suffix == ".ani":
                data = wb.parse_ani(data)[1][0]
            cursor = decode_cur(data, wb.SIZES.index(64))
            cursor = cursor.crop(cursor.getchannel("A").getbbox())
            split_panel(image, x + 8, y + 8, w - 16, cell_h - 46, cursor=cursor)
            draw = ImageDraw.Draw(image)
            label(draw, name, x + w // 2, y + cell_h - 32, 12, True)
    return image.convert("RGB")


def save_gif(frames: list[Image.Image], duration_ms: int, path: Path) -> None:
    frames[0].save(path, save_all=True, append_images=frames[1:],
                   duration=duration_ms, loop=0, optimize=True)


def main() -> None:
    dark, light = load("MonoRound-Compact"), load("MonoRound-Compact-Light")
    capes = {
        ("dark", "small"): load("MonoRound-Compact-Small"),
        ("dark", "medium"): dark,
        ("dark", "large"): load("MonoRound-Compact-Large"),
        ("light", "small"): load("MonoRound-Compact-Light-Small"),
        ("light", "medium"): light,
        ("light", "large"): load("MonoRound-Compact-Light-Large"),
    }
    images = {
        "dark-vs-light.png": dark_vs_light(dark, light),
        "size-variants.png": size_variants(capes),
        "windows-roles.png": windows_roles(),
    }
    status = animated_panels(
        (dark,), ["wait", "busybutclickable", "notallowed"],
        ["wait", "busybutclickable", "notallowed"],
        "Status cursors",
        "Shared open-ring animation; the status symbol sits beside an "
        "undistorted pointer. Shown at 4× on light and dark backgrounds.",
        4)
    hands = animated_panels(
        (dark,), ["countinguphand", "countingdownhand", "countingupandownhand"],
        ["Counting up", "Counting down", "Counting up and down"],
        "Counting hands",
        "All three animated hand sequences, shown at 4× on light and dark "
        "backgrounds.",
        4)
    for out in OUT_DIRS:
        out.mkdir(parents=True, exist_ok=True)
        for name, image in images.items():
            image.save(out / name, optimize=True)
        save_gif(*status, out / "status-cursors.gif")
        save_gif(*hands, out / "counting-hands.gif")
    print(f"Wrote README previews ({WIDTH} px wide) to {len(OUT_DIRS)} folders.")
    for name in [*images, "status-cursors.gif", "counting-hands.gif"]:
        path = OUT_DIRS[0] / name
        with Image.open(path) as img:
            print(f"  {name:22} {img.size[0]}x{img.size[1]}  "
                  f"{getattr(img, 'n_frames', 1):>2} frames  "
                  f"{path.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
