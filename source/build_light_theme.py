#!/usr/bin/env python3
"""Build the Light variant of Mono Round Compact from the dark cape.

The dark theme (black fill, white 1 pt outline) is inverted to a light
theme (white fill, black 1 pt outline). Because every cursor pixel is
grayscale, inverting the RGB channels while keeping alpha identical is
pixel-perfect equivalent to re-rendering with swapped fill/outline colors:
geometry, hotspots, frame counts and HiDPI representations are unchanged.

Outputs:
  - MonoRound-Compact-Light.cape (repo root, theme/, MonoRound-Compact/theme/)
  - Light preview grid, individual previews, animated GIFs and a
    dark-vs-light comparison under assets/previews/ (mirrored into
    MonoRound-Compact/assets/previews/)

Usage:
  python3 source/build_light_theme.py [--cape-only] [--previews-only]
"""

from __future__ import annotations

import argparse
import io
import plistlib
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
DARK_CAPE = ROOT / "theme" / "MonoRound-Compact.cape"
LIGHT_CAPE_NAME = "MonoRound-Compact-Light.cape"
LIGHT_CAPE_PATHS = [
    ROOT / LIGHT_CAPE_NAME,
    ROOT / "theme" / LIGHT_CAPE_NAME,
    ROOT / "MonoRound-Compact" / "theme" / LIGHT_CAPE_NAME,
]
PREVIEW_ROOTS = [
    ROOT / "assets" / "previews",
    ROOT / "MonoRound-Compact" / "assets" / "previews",
]

LIGHT_CAPE_NAME_STR = "Mono Round Compact Light"
LIGHT_IDENTIFIER = "local.monoround.compact.light.v3"
LIGHT_AUTHOR = (
    "Custom flat treatment based on supplied and vector references "
    "— Light variant"
)

# Display order matches docs/CURSORS.md and the dark grid preview.
CURSOR_ORDER = [
    "arrow",
    "ibeam",
    "wait",
    "poof",
    "busybutclickable",
    "notallowed",
    "move",
    "copy",
    "makealias",
    "contextualmenu",
    "cross",
    "screenshotselection",
    "screenshotwindow",
    "closedhand",
    "openhand",
    "pointinghand",
    "countinguphand",
    "countingdownhand",
    "countingupandownhand",
    "resizeleft",
    "resizeright",
    "resizeleftright",
    "cell",
    "resizeup",
    "resizedown",
    "resizeupdown",
    "ibeamvertical",
    "resizeeast",
    "resizeeastwest",
    "resizenortheast",
    "resizenortheastsouthwest",
    "resizenorth",
    "resizenorthsouth",
    "resizenorthwest",
    "resizenorthwestsoutheast",
    "resizesoutheast",
    "resizesouth",
    "resizesouthwest",
    "resizewest",
    "help",
    "zoomin",
    "zoomout",
]

# Cursor name -> Mousecape identifier (first one is used for previews).
NAME_TO_ID = {
    "arrow": "com.apple.coregraphics.Arrow",
    "ibeam": "com.apple.coregraphics.IBeam",
    "wait": "com.apple.coregraphics.Wait",
    "move": "com.apple.coregraphics.Move",
    "copy": "com.apple.coregraphics.Copy",
    "makealias": "com.apple.coregraphics.Alias",
    "contextualmenu": "com.apple.coregraphics.ArrowCtx",
    "notallowed": "com.apple.cursor.3",
    "busybutclickable": "com.apple.cursor.4",
    "cross": "com.apple.cursor.7",
    "screenshotselection": "com.apple.cursor.9",
    "screenshotwindow": "com.apple.cursor.10",
    "closedhand": "com.apple.cursor.11",
    "openhand": "com.apple.cursor.12",
    "pointinghand": "com.apple.cursor.13",
    "countinguphand": "com.apple.cursor.14",
    "countingdownhand": "com.apple.cursor.15",
    "countingupandownhand": "com.apple.cursor.16",
    "resizeleft": "com.apple.cursor.17",
    "resizeright": "com.apple.cursor.18",
    "resizeleftright": "com.apple.cursor.19",
    "cell": "com.apple.cursor.20",
    "resizeup": "com.apple.cursor.21",
    "resizedown": "com.apple.cursor.22",
    "resizeupdown": "com.apple.cursor.23",
    "poof": "com.apple.cursor.25",
    "ibeamvertical": "com.apple.cursor.26",
    "resizeeast": "com.apple.cursor.27",
    "resizeeastwest": "com.apple.cursor.28",
    "resizenortheast": "com.apple.cursor.29",
    "resizenortheastsouthwest": "com.apple.cursor.30",
    "resizenorth": "com.apple.cursor.31",
    "resizenorthsouth": "com.apple.cursor.32",
    "resizenorthwest": "com.apple.cursor.33",
    "resizenorthwestsoutheast": "com.apple.cursor.34",
    "resizesoutheast": "com.apple.cursor.35",
    "resizesouth": "com.apple.cursor.36",
    "resizesouthwest": "com.apple.cursor.37",
    "resizewest": "com.apple.cursor.38",
    "help": "com.apple.cursor.40",
    "zoomin": "com.apple.cursor.42",
    "zoomout": "com.apple.cursor.43",
}

REPS = (1, 2, 5, 10)
PREVIEW_SCALE = 4

PAGE_BG = (247, 247, 245)
LIGHT_HALF = (240, 239, 236)
DARK_HALF = (36, 36, 36)
CARD_WHITE = (255, 255, 255)
CARD_BORDER = (227, 227, 223)
TITLE_COLOR = (17, 17, 17)
SUBTITLE_COLOR = (107, 107, 104)
LABEL_COLOR = (51, 51, 51)
LIGHT_TAG = (122, 122, 118)
DARK_TAG = (168, 168, 164)

FONT_REGULAR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    path = FONT_BOLD if bold else FONT_REGULAR
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def invert_png(png_bytes: bytes) -> bytes:
    """Invert RGB channels, keep alpha. Fully transparent -> (0,0,0,0)."""
    image = Image.open(io.BytesIO(png_bytes)).convert("RGBA")
    arr = np.asarray(image).copy()
    rgb = 255 - arr[:, :, :3]
    transparent = arr[:, :, 3] == 0
    rgb[transparent] = 0
    arr[:, :, :3] = rgb
    out = Image.fromarray(arr, "RGBA")
    buffer = io.BytesIO()
    out.save(buffer, "PNG", optimize=True)
    return buffer.getvalue()


def build_light_cape(dark: dict) -> dict:
    light_cursors = {}
    for identifier, entry in dark["Cursors"].items():
        light_cursors[identifier] = {
            "FrameCount": entry["FrameCount"],
            "FrameDuration": float(entry["FrameDuration"]),
            "HotSpotX": float(entry["HotSpotX"]),
            "HotSpotY": float(entry["HotSpotY"]),
            "PointsWide": float(entry["PointsWide"]),
            "PointsHigh": float(entry["PointsHigh"]),
            "Representations": [
                invert_png(data) for data in entry["Representations"]
            ],
        }
    return {
        "Author": LIGHT_AUTHOR,
        "CapeName": LIGHT_CAPE_NAME_STR,
        "CapeVersion": float(dark.get("CapeVersion", 3.0)),
        "Cloud": False,
        "Cursors": light_cursors,
        "HiDPI": True,
        "Identifier": LIGHT_IDENTIFIER,
        "MinimumVersion": float(dark.get("MinimumVersion", 2.0)),
        "Version": float(dark.get("Version", 2.0)),
    }


def validate_light_cape(dark: dict, light: dict) -> None:
    assert set(light["Cursors"]) == set(dark["Cursors"]), "identifier set differs"
    assert len(light["Cursors"]) == 47, "expected 47 identifiers"
    for identifier, dark_entry in dark["Cursors"].items():
        light_entry = light["Cursors"][identifier]
        for key in ("FrameCount", "FrameDuration", "HotSpotX", "HotSpotY",
                    "PointsWide", "PointsHigh"):
            assert light_entry[key] == dark_entry[key], (
                f"{identifier}: {key} changed"
            )
        assert len(light_entry["Representations"]) == len(
            dark_entry["Representations"]
        ), f"{identifier}: representation count changed"
        for rep, data in zip(REPS, light_entry["Representations"]):
            with Image.open(io.BytesIO(data)) as sheet:
                expected = (
                    int(light_entry["PointsWide"] * rep),
                    int(light_entry["PointsHigh"] * rep * light_entry["FrameCount"]),
                )
                assert sheet.mode == "RGBA" and sheet.size == expected, (
                    f"{identifier}@{rep}x: {sheet.mode} {sheet.size}, "
                    f"expected RGBA {expected}"
                )
                frame_h = int(light_entry["PointsHigh"] * rep)
                for index in range(light_entry["FrameCount"]):
                    frame = sheet.crop(
                        (0, index * frame_h, sheet.width, (index + 1) * frame_h)
                    )
                    alpha = frame.getchannel("A")
                    assert alpha.getbbox() is not None, (
                        f"{identifier}@{rep}x frame {index} is empty"
                    )
                    edge_max = max(
                        alpha.crop((0, 0, alpha.width, 1)).getextrema()[1],
                        alpha.crop(
                            (0, alpha.height - 1, alpha.width, alpha.height)
                        ).getextrema()[1],
                        alpha.crop((0, 0, 1, alpha.height)).getextrema()[1],
                        alpha.crop(
                            (alpha.width - 1, 0, alpha.width, alpha.height)
                        ).getextrema()[1],
                    )
                    assert edge_max < 16, (
                        f"{identifier}@{rep}x frame {index} touches edge"
                    )
    # Light theme must be white-filled: dominant opaque color of the arrow
    # is white (dark theme is black-filled).
    arrow = light["Cursors"]["com.apple.coregraphics.Arrow"]
    with Image.open(io.BytesIO(arrow["Representations"][3])) as sheet:
        arr = np.asarray(sheet.convert("RGBA"))
        opaque = arr[arr[:, :, 3] > 200]
        white = int(((opaque[:, 0] > 200)).sum())
        black = int(((opaque[:, 0] < 55)).sum())
        assert white > black, "light arrow is not white-filled"
    # Round-trip: inverting the light cape reproduces the dark cape pixels.
    for identifier in ("com.apple.coregraphics.Arrow",
                       "com.apple.coregraphics.Wait"):
        dark_png = dark["Cursors"][identifier]["Representations"][3]
        light_png = light["Cursors"][identifier]["Representations"][3]
        back = invert_png(light_png)
        a = np.asarray(Image.open(io.BytesIO(dark_png)).convert("RGBA"))
        b = np.asarray(Image.open(io.BytesIO(back)).convert("RGBA"))
        assert np.array_equal(a, b), f"{identifier}: round-trip mismatch"


def cursor_frame(cape: dict, name: str, frame: int = 0,
                 scale: int = PREVIEW_SCALE) -> Image.Image:
    """Return one cursor frame at preview scale (from the 10x rep)."""
    entry = cape["Cursors"][NAME_TO_ID[name]]
    rep_index = REPS.index(10)
    sheet = Image.open(io.BytesIO(entry["Representations"][rep_index]))
    sheet = sheet.convert("RGBA")
    frame_h = int(entry["PointsHigh"] * 10)
    cropped = sheet.crop((0, frame * frame_h, sheet.width, (frame + 1) * frame_h))
    target = (int(entry["PointsWide"] * scale), int(entry["PointsHigh"] * scale))
    return cropped.resize(target, Image.Resampling.LANCZOS)


def visible_size(cape: dict, name: str) -> tuple[float, float]:
    entry = cape["Cursors"][NAME_TO_ID[name]]
    sheet = Image.open(io.BytesIO(entry["Representations"][REPS.index(10)]))
    frame_h = int(entry["PointsHigh"] * 10)
    first = sheet.crop((0, 0, sheet.width, frame_h)).convert("RGBA")
    alpha = first.getchannel("A").point(lambda v: 255 if v >= 16 else 0)
    bounds = alpha.getbbox()
    if not bounds:
        return (0.0, 0.0)
    return (
        round((bounds[2] - bounds[0]) / 10, 1),
        round((bounds[3] - bounds[1]) / 10, 1),
    )


def split_background(width: int, height: int, radius: int) -> Image.Image:
    """Rounded split light/dark background as RGBA image."""
    base = Image.new("RGBA", (width, height), LIGHT_HALF + (255,))
    dark = Image.new("RGBA", (width // 2, height), DARK_HALF + (255,))
    base.paste(dark, (width - width // 2, 0))
    mask = Image.new("L", (width, height), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, width - 1, height - 1), radius=radius, fill=255
    )
    base.putalpha(mask)
    return base


def paste_centered(base: Image.Image, cursor: Image.Image,
                   cx: int, cy: int) -> None:
    base.alpha_composite(cursor, (cx - cursor.width // 2, cy - cursor.height // 2))


def build_grid_preview(cape: dict) -> Image.Image:
    columns, rows = 6, 7
    margin, gap = 24, 12
    card_w, card_h = 201, 168
    header_h = 100
    width = margin * 2 + columns * card_w + (columns - 1) * gap
    height = header_h + rows * card_h + (rows - 1) * gap + margin
    preview = Image.new("RGB", (width, height), PAGE_BG)
    draw = ImageDraw.Draw(preview)
    draw.text((margin, 26), "Complete cursor set · Light theme",
              fill=TITLE_COLOR, font=font(30, True))
    draw.text((margin, 66), "Every cursor uses the same fixed 4× preview scale.",
              fill=SUBTITLE_COLOR, font=font(16))
    for index, name in enumerate(CURSOR_ORDER):
        col, row = index % columns, index // columns
        x = margin + col * (card_w + gap)
        y = header_h + row * (card_h + gap)
        draw.rounded_rectangle(
            (x, y, x + card_w - 1, y + card_h - 1), radius=16,
            fill=CARD_WHITE, outline=CARD_BORDER, width=1,
        )
        inner_w, inner_h = card_w - 16, 124
        inner = split_background(inner_w, inner_h, radius=10)
        preview.paste(inner, (x + 8, y + 8), inner)
        cursor = cursor_frame(cape, name)
        rgba = preview.convert("RGBA")
        paste_centered(rgba, cursor, x + card_w // 2, y + 8 + inner_h // 2)
        preview = rgba.convert("RGB")
        draw = ImageDraw.Draw(preview)
        bounds = draw.textbbox((0, 0), name, font=font(13))
        draw.text(
            (x + card_w // 2 - (bounds[2] - bounds[0]) / 2, y + 140),
            name, fill=LABEL_COLOR, font=font(13),
        )
    return preview


def build_individual_preview(cape: dict, name: str) -> Image.Image:
    width, height = 900, 470
    preview = Image.new("RGB", (width, height), PAGE_BG)
    draw = ImageDraw.Draw(preview)
    draw.text((30, 26), name, fill=TITLE_COLOR, font=font(30, True))
    w_pt, h_pt = visible_size(cape, name)
    frames = cape["Cursors"][NAME_TO_ID[name]]["FrameCount"]
    draw.text(
        (30, 66),
        f"{w_pt} × {h_pt} visible pt · {frames} frame"
        + ("s" if frames != 1 else ""),
        fill=SUBTITLE_COLOR, font=font(16),
    )
    card = (30, 110, 870, 440)
    card_w, card_h = card[2] - card[0], card[3] - card[1]
    bg = split_background(card_w, card_h, radius=24)
    preview.paste(bg, (card[0], card[1]), bg)
    rgba = preview.convert("RGBA")
    cursor = cursor_frame(cape, name)
    cy = (card[1] + card[3]) // 2
    paste_centered(rgba, cursor, card[0] + card_w // 4, cy)
    paste_centered(rgba, cursor, card[0] + 3 * card_w // 4, cy)
    preview = rgba.convert("RGB")
    draw = ImageDraw.Draw(preview)
    draw.text((card[0] + 22, card[1] + 18), "LIGHT",
              fill=LIGHT_TAG, font=font(13, True))
    tag = "DARK"
    bounds = draw.textbbox((0, 0), tag, font=font(13, True))
    draw.text((card[2] - 22 - (bounds[2] - bounds[0]), card[1] + 18), tag,
              fill=DARK_TAG, font=font(13, True))
    return preview


def build_single_gif(cape: dict, name: str) -> Image.Image:
    entry = cape["Cursors"][NAME_TO_ID[name]]
    frames = entry["FrameCount"]
    duration_ms = max(1, round(float(entry["FrameDuration"]) * 1000))
    width, height = 420, 230
    card = (10, 40, 410, 220)
    card_w, card_h = card[2] - card[0], card[3] - card[1]
    images = []
    for index in range(frames):
        frame = Image.new("RGB", (width, height), PAGE_BG)
        draw = ImageDraw.Draw(frame)
        draw.text((10, 8), name, fill=TITLE_COLOR, font=font(20, True))
        bg = split_background(card_w, card_h, radius=16)
        frame.paste(bg, (card[0], card[1]), bg)
        rgba = frame.convert("RGBA")
        cursor = cursor_frame(cape, name, frame=index)
        cy = (card[1] + card[3]) // 2
        paste_centered(rgba, cursor, card[0] + card_w // 4, cy)
        paste_centered(rgba, cursor, card[0] + 3 * card_w // 4, cy)
        images.append(rgba.convert("RGB"))
    return images[0], images, duration_ms


def build_status_gif(cape: dict) -> tuple[Image.Image, list, int]:
    names = ["wait", "busybutclickable", "notallowed"]
    entry = cape["Cursors"][NAME_TO_ID["wait"]]
    frames = entry["FrameCount"]
    duration_ms = max(1, round(float(entry["FrameDuration"]) * 1000))
    width, height = 900, 300
    panels = [(10, 50, 290, 290), (305, 50, 585, 290), (600, 50, 880, 290)]
    images = []
    for index in range(frames):
        frame = Image.new("RGB", (width, height), PAGE_BG)
        draw = ImageDraw.Draw(frame)
        draw.text((10, 8), "Status cursors · shared visual language",
                  fill=TITLE_COLOR, font=font(20, True))
        rgba = frame.convert("RGBA")
        for name, (x0, y0, x1, y1) in zip(names, panels):
            pw, ph = x1 - x0, y1 - y0
            bg = split_background(pw, ph, radius=16)
            rgba.paste(bg, (x0, y0), bg)
            cursor = cursor_frame(cape, name, frame=index)
            cy = (y0 + y1) // 2
            paste_centered(rgba, cursor, x0 + pw // 4, cy)
            paste_centered(rgba, cursor, x0 + 3 * pw // 4, cy)
        frame = rgba.convert("RGB")
        draw = ImageDraw.Draw(frame)
        for name, (x0, y0, x1, y1) in zip(names, panels):
            draw.text((x0 + 14, y0 + 12), name,
                      fill=LIGHT_TAG, font=font(13, True))
        images.append(frame)
    return images[0], images, duration_ms


def build_comparison(dark: dict, light: dict) -> Image.Image:
    """Side-by-side dark vs light arrow on split backgrounds."""
    width, height = 900, 360
    preview = Image.new("RGB", (width, height), PAGE_BG)
    draw = ImageDraw.Draw(preview)
    draw.text((30, 24), "Dark vs. Light",
              fill=TITLE_COLOR, font=font(30, True))
    draw.text((30, 64), "Same geometry — black fill with white outline vs. "
              "white fill with black outline.",
              fill=SUBTITLE_COLOR, font=font(16))
    panels = [(30, 110, 430, 330), (470, 110, 870, 330)]
    rgba = preview.convert("RGBA")
    for cape, (x0, y0, x1, y1), label in (
        (dark, panels[0], "DARK"),
        (light, panels[1], "LIGHT"),
    ):
        pw, ph = x1 - x0, y1 - y0
        bg = split_background(pw, ph, radius=24)
        rgba.paste(bg, (x0, y0), bg)
        cursor = cursor_frame(cape, "arrow")
        cy = (y0 + y1) // 2
        paste_centered(rgba, cursor, x0 + pw // 4, cy)
        paste_centered(rgba, cursor, x0 + 3 * pw // 4, cy)
    preview = rgba.convert("RGB")
    draw = ImageDraw.Draw(preview)
    for (x0, y0, x1, y1), label, color in (
        (panels[0], "DARK", LIGHT_TAG),
        (panels[1], "LIGHT", LIGHT_TAG),
    ):
        draw.text((x0 + 22, y0 + 18), label, fill=color, font=font(13, True))
    return preview


def save_gif(first: Image.Image, frames: list, duration_ms: int,
             path: Path) -> None:
    first.save(
        path, save_all=True, append_images=frames[1:],
        duration=duration_ms, loop=0, optimize=True,
    )


def write_previews(dark: dict, light: dict) -> None:
    grid = build_grid_preview(light)
    comparison = build_comparison(dark, light)
    for preview_root in PREVIEW_ROOTS:
        preview_root.mkdir(parents=True, exist_ok=True)
        grid.save(preview_root / "all-cursors-lightcape-split.png",
                  optimize=True)
        comparison.save(preview_root / "dark-vs-light.png", optimize=True)

        individual_dir = preview_root / "individual-light"
        individual_dir.mkdir(parents=True, exist_ok=True)
        for name in CURSOR_ORDER:
            build_individual_preview(light, name).save(
                individual_dir / f"{name}.png", optimize=True
            )

        anim_dir = preview_root / "animations"
        anim_dir.mkdir(parents=True, exist_ok=True)
        for name in ("wait", "busybutclickable", "countinguphand",
                     "countingdownhand", "countingupandownhand"):
            first, frames, duration_ms = build_single_gif(light, name)
            save_gif(first, frames, duration_ms, anim_dir / f"{name}-light.gif")
        first, frames, duration_ms = build_status_gif(light)
        save_gif(first, frames, duration_ms,
                 anim_dir / "status-cursors-light.gif")
    print(f"Wrote light previews to {len(PREVIEW_ROOTS)} preview roots.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cape-only", action="store_true")
    parser.add_argument("--previews-only", action="store_true")
    args = parser.parse_args()

    if not DARK_CAPE.exists():
        raise FileNotFoundError(f"Dark cape not found: {DARK_CAPE}")
    with DARK_CAPE.open("rb") as handle:
        dark = plistlib.load(handle)

    light = build_light_cape(dark)
    validate_light_cape(dark, light)

    if not args.previews_only:
        for path in LIGHT_CAPE_PATHS:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("wb") as handle:
                plistlib.dump(light, handle, fmt=plistlib.FMT_XML,
                              sort_keys=False)
            print(f"Wrote {path.relative_to(ROOT)}")

    if not args.cape_only:
        write_previews(dark, light)

    print("Light variant built and validated.")


if __name__ == "__main__":
    main()
