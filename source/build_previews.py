#!/usr/bin/env python3
"""Render every preview image of the repository with a transparent background.

All images are rendered straight from the capes in theme/ (and, for the
Windows role sheet, from the files in windows/). There is no page
background and there are no white cards. The only filled areas are the
light/dark "stage" panels the cursors are shown on, because those
demonstrate contrast. Text uses neutral grays that stay readable on both
GitHub's light and dark themes. Animations are written as APNG (``.png``)
because GIF only supports 1-bit transparency, which would leave jagged
edges and halos.

Outputs (written to assets/ and mirrored into MonoRound-Compact/assets/):

  assets/social-preview.png
  assets/previews/hero.png
  assets/previews/all-cursors-{split,light,dark}.png
  assets/previews/all-cursors-lightcape-split.png
  assets/previews/all-cursors-{dark,light}-{small,large}-split.png
  assets/previews/size-comparison.png
  assets/previews/dark-vs-light.png
  assets/previews/size-variants-{dark,light}.png
  assets/previews/individual/<cursor>.png          (dark theme, 42)
  assets/previews/individual-light/<cursor>.png    (light theme, 42)
  assets/previews/animations/<cursor>[-light].png  (animated APNG)
  assets/previews/animations/status-cursors[-light].png
  assets/previews/readme/{dark-vs-light,size-variants,windows-roles}.png
  assets/previews/readme/{status-cursors,counting-hands}.png (APNG)

Usage:
  python3 source/build_previews.py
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
ASSET_ROOTS = [ROOT / "assets", ROOT / "MonoRound-Compact" / "assets"]

# Neutral grays: ~4:1 contrast on white and on GitHub's dark (#0d1117).
TITLE = (122, 122, 122, 255)
TEXT = (138, 138, 138, 255)
FAINT = (138, 138, 138, 110)
LIGHT_HALF = lb.LIGHT_HALF
DARK_HALF = lb.DARK_HALF
LIGHT_TAG = lb.LIGHT_TAG + (255,)
DARK_TAG = lb.DARK_TAG + (255,)

ANIMATED = ("wait", "busybutclickable", "countinguphand", "countingdownhand",
            "countingupandownhand")


# --------------------------------------------------------------------------
# Drawing primitives (all alpha-correct on a transparent canvas)
# --------------------------------------------------------------------------

def blank(width: int, height: int) -> Image.Image:
    return Image.new("RGBA", (width, height), (0, 0, 0, 0))


def text(image: Image.Image, xy, value: str, size: int, bold: bool = False,
         color=TEXT, anchor: str = "la", spacing: int = 0) -> None:
    """Draw anti-aliased text without dark fringes on transparency."""
    font = lb.font(size, bold)
    if spacing:
        x, y = xy
        for char in value:
            text(image, (x, y), char, size, bold, color, anchor)
            x += font.getlength(char) + spacing
        return
    mask = Image.new("L", image.size, 0)
    ImageDraw.Draw(mask).text(xy, value, fill=255, font=font, anchor=anchor)
    box = mask.getbbox()
    if not box:
        return
    mask = mask.crop(box)
    layer = Image.new("RGBA", mask.size, color[:3] + (0,))
    alpha = np.asarray(mask, dtype=np.float32) * (color[3] / 255.0)
    layer.putalpha(Image.fromarray(alpha.round().astype(np.uint8), "L"))
    image.alpha_composite(layer, box[:2])


def hline(image: Image.Image, x0: int, x1: int, y: int, color=FAINT) -> None:
    layer = Image.new("RGBA", (x1 - x0, 1), color)
    image.alpha_composite(layer, (x0, y))


def panel(image: Image.Image, box, mode: str = "split", radius: int = 12) -> None:
    """Rounded stage panel: 'split' (light|dark), 'light' or 'dark'."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    if mode == "split":
        stage = lb.split_background(w, h, radius)
    else:
        color = LIGHT_HALF if mode == "light" else DARK_HALF
        stage = Image.new("RGBA", (w, h), color + (255,))
        mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1),
                                               radius=radius, fill=255)
        stage.putalpha(mask)
    image.alpha_composite(stage, (x0, y0))


def place(image: Image.Image, cursor: Image.Image, cx: float, cy: float) -> None:
    image.alpha_composite(cursor, (round(cx - cursor.width / 2),
                                   round(cy - cursor.height / 2)))


def frame(cape: dict, name: str, index: int = 0, scale: float = 4) -> Image.Image:
    return lb.cursor_frame(cape, name, frame=index, scale=scale)


def on_panel(image: Image.Image, box, cursor: Image.Image, mode: str) -> None:
    """Cursor centered in each half (split) or in the whole panel."""
    x0, y0, x1, y1 = box
    cy = (y0 + y1) / 2
    if mode == "split":
        w = x1 - x0
        place(image, cursor, x0 + w / 4, cy)
        place(image, cursor, x0 + 3 * w / 4, cy)
    else:
        place(image, cursor, (x0 + x1) / 2, cy)


def header(image: Image.Image, title: str, subtitle: str | None,
           x: int = 24) -> None:
    text(image, (x, 26), title, 30, True, TITLE)
    if subtitle:
        text(image, (x, 68), subtitle, 16, False, TEXT)


def columns(width: int, count: int, margin: int = 24, gap: int = 16):
    col_w = (width - 2 * margin - (count - 1) * gap) // count
    return [(margin + i * (col_w + gap), col_w) for i in range(count)]


# --------------------------------------------------------------------------
# Static images
# --------------------------------------------------------------------------

def hero(dark: dict) -> Image.Image:
    image = blank(1600, 640)
    text(image, (82, 62), "CURSOR THEME  /  macOS · Windows", 17, True, TEXT)
    hline(image, 80, 660, 100)
    text(image, (76, 132), "MONO", 104, True, TITLE)
    text(image, (76, 236), "ROUND", 104, True, TITLE)
    text(image, (84, 366), "COMPACT", 28, True, TEXT, spacing=12)
    text(image, (84, 444),
         "42 ARTWORKS   ·   47 SYSTEM ROLES   ·   DARK + LIGHT   ·   HiDPI",
         17, True, TEXT)
    text(image, (84, 490),
         "Smooth monochrome cursors for light and dark desktops.", 19,
         False, TEXT)
    place(image, frame(dark, "arrow", scale=12), 1180, 290)
    place(image, frame(dark, "pointinghand", scale=6), 1000, 480)
    place(image, frame(dark, "wait", scale=6), 1370, 478)
    return image


def social_preview(dark: dict, light: dict) -> Image.Image:
    image = blank(1280, 640)
    text(image, (100, 150), "Mono Round", 64, True, TITLE)
    text(image, (100, 230), "Compact", 64, True, TITLE)
    text(image, (104, 336), "Compact cursor theme for macOS and Windows", 26,
         False, TEXT)
    text(image, (104, 386), "42 artworks  ·  dark + light  ·  3 sizes  ·  HiDPI",
         20, False, TEXT)
    place(image, frame(dark, "arrow", scale=7), 860, 190)
    place(image, frame(dark, "pointinghand", scale=6), 1065, 190)
    place(image, frame(light, "wait", scale=6), 860, 435)
    place(image, frame(light, "move", scale=6), 1065, 435)
    return image


def grid(cape: dict, title: str, subtitle: str, mode: str = "split",
         scale: float = 4) -> Image.Image:
    cols, rows = 6, 7
    margin, gap = 24, 12
    cell_w, cell_h = 201, 168
    head = 100
    width = margin * 2 + cols * cell_w + (cols - 1) * gap
    height = head + rows * cell_h + (rows - 1) * gap + margin
    image = blank(width, height)
    header(image, title, subtitle)
    for index, name in enumerate(lb.CURSOR_ORDER):
        col, row = index % cols, index // cols
        x = margin + col * (cell_w + gap)
        y = head + row * (cell_h + gap)
        box = (x, y, x + cell_w, y + 132)
        panel(image, box, mode, radius=12)
        # One cursor centered on the panel (straddling the split), as in the
        # original gallery, so wide status cursors keep their room.
        place(image, frame(cape, name, scale=scale), x + cell_w / 2, y + 66)
        text(image, (x + cell_w / 2, y + 142), name, 13, False, TEXT, "ma")
    return image


def individual(cape: dict, name: str) -> Image.Image:
    image = blank(900, 470)
    text(image, (30, 26), name, 30, True, TITLE)
    w_pt, h_pt = lb.visible_size(cape, name)
    frames = cape["Cursors"][lb.NAME_TO_ID[name]]["FrameCount"]
    text(image, (30, 68), f"{w_pt} × {h_pt} visible pt  ·  {frames} frame"
         + ("s" if frames != 1 else "") + "  ·  shown at 8×", 16, False, TEXT)
    box = (30, 110, 870, 440)
    panel(image, box, "split", radius=24)
    on_panel(image, box, frame(cape, name, scale=8), "split")
    text(image, (box[0] + 22, box[1] + 18), "LIGHT", 13, True, LIGHT_TAG)
    text(image, (box[2] - 22, box[1] + 18), "DARK", 13, True, DARK_TAG, "ra")
    return image


def size_comparison(dark: dict) -> Image.Image:
    image = blank(1250, 420)
    text(image, (35, 26), "Optical size comparison · fixed 9× scale", 30, True,
         TITLE)
    box = (30, 85, 1220, 385)
    panel(image, box, "split", radius=24)
    names = ["arrow", "pointinghand", "openhand", "closedhand", "wait"]
    mid = (box[0] + box[2]) / 2
    for i, name in enumerate(names):
        cx = 130 + i * 235
        place(image, frame(dark, name, scale=9), cx, 225)
        color = LIGHT_TAG if cx < mid else DARK_TAG
        text(image, (cx, 346), name, 13, True, color, "ma")
    return image


def dark_vs_light_small(dark: dict, light: dict) -> Image.Image:
    image = blank(900, 360)
    text(image, (30, 24), "Dark vs. Light", 30, True, TITLE)
    text(image, (30, 66), "Same geometry — black fill with white outline vs. "
         "white fill with black outline.", 16, False, TEXT)
    for cape, box, tag in ((dark, (30, 110, 430, 330), "DARK"),
                           (light, (470, 110, 870, 330), "LIGHT")):
        panel(image, box, "split", radius=24)
        on_panel(image, box, frame(cape, "arrow"), "split")
        text(image, (box[0] + 22, box[1] + 18), tag, 13, True, LIGHT_TAG)
    return image


def size_variants_small(capes: dict, color: str) -> Image.Image:
    names = ["arrow", "pointinghand", "wait"]
    sizes = [("small", "Small · 0.75×"), ("medium", "Medium · 1×"),
             ("large", "Large · 1.5×")]
    margin, gap, cell_w, cell_h, head = 30, 16, 280, 170, 110
    image = blank(margin * 2 + 3 * cell_w + 2 * gap,
                  head + 3 * cell_h + 2 * gap + margin)
    text(image, (margin, 24), f"Size variants · {color.capitalize()}", 30, True,
         TITLE)
    text(image, (margin, 66), "Small, medium (current) and large at the same "
         "3× preview scale.", 16, False, TEXT)
    for row, name in enumerate(names):
        for col, (key, caption) in enumerate(sizes):
            x = margin + col * (cell_w + gap)
            y = head + row * (cell_h + gap)
            box = (x, y, x + cell_w, y + cell_h - 36)
            panel(image, box, "split", radius=12)
            on_panel(image, box, frame(capes[(color, key)], name, scale=3), "split")
            text(image, (x + cell_w / 2, y + cell_h - 28), f"{name} · {caption}",
                 13, False, TEXT, "ma")
    return image


def readme_dark_vs_light(dark: dict, light: dict) -> Image.Image:
    width, head, panel_h = 1316, 104, 220
    image = blank(width, head + panel_h + 44)
    header(image, "Dark and light", "Identical geometry — black fill with a "
           "white outline, or white fill with a black outline. Shown at 3×.")
    names = ["arrow", "pointinghand", "ibeam", "wait"]
    for (x, w), cape, caption in zip(columns(width, 2), (dark, light),
                                     ("Dark · Mono Round Compact",
                                      "Light · Mono Round Compact Light")):
        box = (x, head, x + w, head + panel_h)
        panel(image, box, "split", radius=14)
        half = w / 2
        slot = half / len(names)
        for side in range(2):
            for i, name in enumerate(names):
                place(image, frame(cape, name, scale=3),
                      x + side * half + slot * i + slot / 2, head + panel_h / 2)
        text(image, (x + w / 2, head + panel_h + 14), caption, 15, True, TEXT, "ma")
    return image


def readme_size_variants(capes: dict) -> Image.Image:
    width, head, panel_h, gap = 1316, 104, 200, 22
    sizes = [("small", "Small · 0.75×"), ("medium", "Medium · 1×"),
             ("large", "Large · 1.5×")]
    image = blank(width, head + 2 * (panel_h + 44) + gap)
    header(image, "Three sizes, two colors", "Small, Medium (the original "
           "compact scale) and Large — every panel uses the same 2.5× preview "
           "scale.")
    names = ["arrow", "pointinghand"]
    for row, color in enumerate(("dark", "light")):
        y = head + row * (panel_h + 44 + gap)
        for (x, w), (key, caption) in zip(columns(width, 3), sizes):
            box = (x, y, x + w, y + panel_h)
            panel(image, box, "split", radius=14)
            half = w / 2
            slot = half / len(names)
            for side in range(2):
                for i, name in enumerate(names):
                    place(image, frame(capes[(color, key)], name, scale=2.5),
                          x + side * half + slot * i + slot / 2, y + panel_h / 2)
            text(image, (x + w / 2, y + panel_h + 14),
                 f"{color.capitalize()} · {caption}", 15, True, TEXT, "ma")
    return image


def decode_cur(data: bytes, index: int) -> Image.Image:
    w, _, _, _, _, _, _, offset = struct.unpack_from("<BBBBHHII", data, 6 + 16 * index)
    size = w or 256
    pixels = np.frombuffer(data, np.uint8, size * size * 4, offset + 40)
    pixels = pixels.reshape(size, size, 4)[::-1][:, :, [2, 1, 0, 3]]
    return Image.fromarray(pixels.copy(), "RGBA")


def readme_windows_roles() -> Image.Image:
    roles = [(name, key) for slot, name, key in wb.SCHEME_ORDER
             if not (key == "pointer" and slot != "Arrow")]
    width, head, per_row, cell_h, gap = 1316, 104, 7, 140, 16
    rows = (len(roles) + per_row - 1) // per_row
    section_h = 44 + rows * (cell_h + gap)
    image = blank(width, head + 2 * section_h)
    header(image, "Windows pointer roles", "Decoded from the medium .cur/.ani "
           "files at 2× (64 px box). Handwriting, Location and Person Select "
           "use Normal Select.")
    for sec, (stem, caption) in enumerate((("MonoRound-Compact", "Dark"),
                                           ("MonoRound-Compact-Light", "Light"))):
        y0 = head + sec * section_h
        text(image, (24, y0 + 8), caption, 18, True, TITLE)
        for i, (name, key) in enumerate(roles):
            x, w = columns(width, per_row)[i % per_row]
            y = y0 + 44 + (i // per_row) * (cell_h + gap)
            path = ROOT / "windows" / stem / (
                f"{key}.ani" if key in ("working", "busy") else f"{key}.cur")
            data = path.read_bytes()
            if path.suffix == ".ani":
                data = wb.parse_ani(data)[1][0]
            cursor = decode_cur(data, wb.SIZES.index(64))
            cursor = cursor.crop(cursor.getchannel("A").getbbox())
            box = (x, y, x + w, y + cell_h - 34)
            panel(image, box, "split", radius=12)
            on_panel(image, box, cursor, "split")
            text(image, (x + w / 2, y + cell_h - 26), name, 12, True, TEXT, "ma")
    return image


# --------------------------------------------------------------------------
# Animations (APNG)
# --------------------------------------------------------------------------

def timing(cape: dict, names) -> tuple[int, int]:
    entries = [cape["Cursors"][lb.NAME_TO_ID[n]] for n in names]
    counts = [int(e["FrameCount"]) for e in entries]
    durations = {round(float(e["FrameDuration"]), 3)
                 for e, c in zip(entries, counts) if c > 1}
    assert len(durations) == 1, "animated panels need one frame duration"
    return lcm(*counts), round(durations.pop() * 1000)


def single_animation(cape: dict, name: str):
    total, duration = timing(cape, [name])
    frames = []
    for step in range(total):
        image = blank(420, 230)
        text(image, (10, 8), name, 20, True, TITLE)
        box = (10, 40, 410, 220)
        panel(image, box, "split", radius=16)
        on_panel(image, box, frame(cape, name, step), "split")
        frames.append(image)
    return frames, duration


def status_animation(cape: dict):
    names = ["wait", "busybutclickable", "notallowed"]
    total, duration = timing(cape, names)
    frames = []
    for step in range(total):
        image = blank(900, 300)
        text(image, (10, 8), "Status cursors · shared visual language", 20, True,
             TITLE)
        for name, box in zip(names, [(10, 50, 290, 290), (305, 50, 585, 290),
                                     (600, 50, 880, 290)]):
            panel(image, box, "split", radius=16)
            count = cape["Cursors"][lb.NAME_TO_ID[name]]["FrameCount"]
            on_panel(image, box, frame(cape, name, step % count), "split")
            text(image, (box[0] + 14, box[1] + 12), name, 13, True, LIGHT_TAG)
        frames.append(image)
    return frames, duration


def wide_animation(cape: dict, names, captions, title: str, subtitle: str):
    total, duration = timing(cape, names)
    width, head, panel_h = 1316, 104, 240
    frames = []
    for step in range(total):
        image = blank(width, head + panel_h + 44)
        header(image, title, subtitle)
        for (x, w), name, caption in zip(columns(width, len(names)), names,
                                         captions):
            box = (x, head, x + w, head + panel_h)
            panel(image, box, "split", radius=14)
            count = cape["Cursors"][lb.NAME_TO_ID[name]]["FrameCount"]
            on_panel(image, box, frame(cape, name, step % count), "split")
            text(image, (x + w / 2, head + panel_h + 14), caption, 15, True,
                 TEXT, "ma")
        frames.append(image)
    return frames, duration


# --------------------------------------------------------------------------

def save_png(image: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, optimize=True)


def save_apng(frames: list[Image.Image], duration: int, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(path, save_all=True, append_images=frames[1:],
                   duration=duration, loop=0, disposal=0, blend=0,
                   optimize=True)


def load(stem: str) -> dict:
    with (ROOT / "theme" / f"{stem}.cape").open("rb") as handle:
        return plistlib.load(handle)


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
    four = "Every cursor uses the same fixed 4× preview scale."
    statics: dict[str, Image.Image] = {
        "social-preview.png": social_preview(dark, light),
        "previews/hero.png": hero(dark),
        "previews/all-cursors-split.png":
            grid(dark, "Complete cursor set · Light / Dark", four),
        "previews/all-cursors-light.png":
            grid(dark, "Complete cursor set · Light", four, "light"),
        "previews/all-cursors-dark.png":
            grid(dark, "Complete cursor set · Dark", four, "dark"),
        "previews/all-cursors-lightcape-split.png":
            grid(light, "Complete cursor set · Light theme", four),
        "previews/size-comparison.png": size_comparison(dark),
        "previews/dark-vs-light.png": dark_vs_light_small(dark, light),
        "previews/readme/dark-vs-light.png": readme_dark_vs_light(dark, light),
        "previews/readme/size-variants.png": readme_size_variants(capes),
        "previews/readme/windows-roles.png": readme_windows_roles(),
    }
    for color in ("dark", "light"):
        for key, scale in (("small", 4), ("large", 2.5)):
            statics[f"previews/all-cursors-{color}-{key}-split.png"] = grid(
                capes[(color, key)],
                f"Complete cursor set · {color.capitalize()} · {key.capitalize()}",
                f"Every cursor uses the same fixed {scale:g}× preview scale.",
                scale=scale)
        statics[f"previews/size-variants-{color}.png"] = size_variants_small(
            capes, color)
    for name in lb.CURSOR_ORDER:
        statics[f"previews/individual/{name}.png"] = individual(dark, name)
        statics[f"previews/individual-light/{name}.png"] = individual(light, name)

    animations: dict[str, tuple[list[Image.Image], int]] = {
        "previews/readme/status-cursors.png": wide_animation(
            dark, ["wait", "busybutclickable", "notallowed"],
            ["wait", "busybutclickable", "notallowed"], "Status cursors",
            "Shared open-ring animation; the status symbol sits beside an "
            "undistorted pointer. Shown at 4× on light and dark backgrounds."),
        "previews/readme/counting-hands.png": wide_animation(
            dark, ["countinguphand", "countingdownhand", "countingupandownhand"],
            ["Counting up", "Counting down", "Counting up and down"],
            "Counting hands", "All three animated hand sequences, shown at 4× "
            "on light and dark backgrounds."),
        "previews/animations/status-cursors.png": status_animation(dark),
        "previews/animations/status-cursors-light.png": status_animation(light),
    }
    for name in ANIMATED:
        animations[f"previews/animations/{name}.png"] = single_animation(dark, name)
        animations[f"previews/animations/{name}-light.png"] = single_animation(
            light, name)

    for root in ASSET_ROOTS:
        for rel, image in statics.items():
            if rel == "social-preview.png" and root != ASSET_ROOTS[0]:
                continue  # the mirror only carries previews/
            save_png(image, root / rel)
        for rel, (frames, duration) in animations.items():
            save_apng(frames, duration, root / rel)
    print(f"Wrote {len(statics)} images and {len(animations)} animations "
          f"(transparent) to {len(ASSET_ROOTS)} asset roots.")


if __name__ == "__main__":
    main()
