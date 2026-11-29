#!/usr/bin/env python3
"""Build Small (0.75x) and Large (1.5x) size variants for both colors.

Medium (1x) is the current theme:
  - Mono Round Compact (dark: black fill, white outline)
  - Mono Round Compact Light (light: white fill, black outline)

This script scales each medium cape proportionally (canvas, hotspots and
all HiDPI representations) to produce:
  - Mono Round Compact Small / Large (dark)
  - Mono Round Compact Light Small / Large (light)

Scaling is done from the 10x representations with LANCZOS resampling.
Frame counts, durations and identifiers are unchanged.

Outputs (each cape in repo root, theme/ and MonoRound-Compact/theme/):
  MonoRound-Compact-Small.cape, MonoRound-Compact-Large.cape,
  MonoRound-Compact-Light-Small.cape, MonoRound-Compact-Light-Large.cape

Previews (assets/previews/ + MonoRound-Compact/assets/previews/):
  all-cursors-dark-small-split.png, all-cursors-dark-large-split.png,
  all-cursors-light-small-split.png, all-cursors-light-large-split.png,
  size-variants-dark.png, size-variants-light.png

Usage:
  python3 source/build_size_variants.py [--cape-only] [--previews-only]
"""

from __future__ import annotations

import argparse
import io
import plistlib
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import build_light_theme as light_build

ROOT = Path(__file__).resolve().parent.parent

SIZES = {
    "small": 0.75,
    "large": 1.5,
}

# (medium cape path, color key, cape name prefix, identifier prefix, file prefix)
VARIANTS = [
    (
        ROOT / "theme" / "MonoRound-Compact.cape",
        "dark",
        "Mono Round Compact",
        "local.monoround.compact",
        "MonoRound-Compact",
    ),
    (
        ROOT / "theme" / "MonoRound-Compact-Light.cape",
        "light",
        "Mono Round Compact Light",
        "local.monoround.compact.light",
        "MonoRound-Compact-Light",
    ),
]

REPS = light_build.REPS
CURSOR_ORDER = light_build.CURSOR_ORDER


def png_bytes(image: Image.Image) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, "PNG", optimize=True)
    return buffer.getvalue()


def scale_cape(medium: dict, factor: float, cape_name: str,
               identifier: str, author: str) -> dict:
    cursors = {}
    for ident, entry in medium["Cursors"].items():
        new_w = round(float(entry["PointsWide"]) * factor, 2)
        new_h = round(float(entry["PointsHigh"]) * factor, 2)
        frames = int(entry["FrameCount"])
        src_sheet = Image.open(
            io.BytesIO(entry["Representations"][REPS.index(10)])
        ).convert("RGBA")
        src_frame_h = src_sheet.height // frames
        reps = []
        for rep in REPS:
            target_w = max(1, round(new_w * rep))
            target_frame_h = max(1, round(new_h * rep))
            sheet = Image.new(
                "RGBA", (target_w, target_frame_h * frames), (0, 0, 0, 0)
            )
            for index in range(frames):
                src_frame = src_sheet.crop(
                    (0, index * src_frame_h, src_sheet.width,
                     (index + 1) * src_frame_h)
                )
                resized = src_frame.resize(
                    (target_w, target_frame_h), Image.Resampling.LANCZOS
                )
                sheet.paste(resized, (0, index * target_frame_h))
            reps.append(png_bytes(sheet))
        cursors[ident] = {
            "FrameCount": frames,
            "FrameDuration": float(entry["FrameDuration"]),
            "HotSpotX": float(entry["HotSpotX"]) * factor,
            "HotSpotY": float(entry["HotSpotY"]) * factor,
            "PointsWide": float(new_w),
            "PointsHigh": float(new_h),
            "Representations": reps,
        }
    return {
        "Author": author,
        "CapeName": cape_name,
        "CapeVersion": float(medium.get("CapeVersion", 3.0)),
        "Cloud": False,
        "Cursors": cursors,
        "HiDPI": True,
        "Identifier": identifier,
        "MinimumVersion": float(medium.get("MinimumVersion", 2.0)),
        "Version": float(medium.get("Version", 2.0)),
    }


def validate_scaled(medium: dict, scaled: dict, factor: float,
                    expect_white_fill: bool) -> None:
    assert set(scaled["Cursors"]) == set(medium["Cursors"])
    assert len(scaled["Cursors"]) == 47
    for ident, m_entry in medium["Cursors"].items():
        s_entry = scaled["Cursors"][ident]
        assert s_entry["FrameCount"] == m_entry["FrameCount"]
        assert s_entry["FrameDuration"] == m_entry["FrameDuration"]
        assert abs(s_entry["PointsWide"]
                   - float(m_entry["PointsWide"]) * factor) < 0.011, ident
        assert abs(s_entry["PointsHigh"]
                   - float(m_entry["PointsHigh"]) * factor) < 0.011, ident
        assert abs(s_entry["HotSpotX"]
                   - float(m_entry["HotSpotX"]) * factor) < 1e-9, ident
        assert abs(s_entry["HotSpotY"]
                   - float(m_entry["HotSpotY"]) * factor) < 1e-9, ident
        for rep, data in zip(REPS, s_entry["Representations"]):
            with Image.open(io.BytesIO(data)) as sheet:
                expected = (
                    max(1, round(s_entry["PointsWide"] * rep)),
                    max(1, round(s_entry["PointsHigh"] * rep))
                    * s_entry["FrameCount"],
                )
                assert sheet.mode == "RGBA" and sheet.size == expected, (
                    f"{ident}@{rep}x: {sheet.mode} {sheet.size}, "
                    f"expected RGBA {expected}"
                )
                frame_h = expected[1] // s_entry["FrameCount"]
                for index in range(s_entry["FrameCount"]):
                    frame = sheet.crop(
                        (0, index * frame_h, sheet.width, (index + 1) * frame_h)
                    )
                    alpha = frame.getchannel("A")
                    assert alpha.getbbox() is not None, (
                        f"{ident}@{rep}x frame {index} is empty"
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
                        f"{ident}@{rep}x frame {index} touches edge"
                    )
    arrow = scaled["Cursors"]["com.apple.coregraphics.Arrow"]
    with Image.open(io.BytesIO(arrow["Representations"][REPS.index(10)])) as sheet:
        arr = np.asarray(sheet.convert("RGBA"))
        opaque = arr[arr[:, :, 3] > 200]
        white = int((opaque[:, 0] > 200).sum())
        black = int((opaque[:, 0] < 55).sum())
        if expect_white_fill:
            assert white > black, "light arrow is not white-filled"
        else:
            assert black > white, "dark arrow is not black-filled"


def build_size_grid(cape: dict, title: str, subtitle: str,
                    preview_scale: float) -> Image.Image:
    columns, rows = 6, 7
    margin, gap = 24, 12
    card_w, card_h = 201, 168
    header_h = 100
    width = margin * 2 + columns * card_w + (columns - 1) * gap
    height = header_h + rows * card_h + (rows - 1) * gap + margin
    preview = Image.new("RGB", (width, height), light_build.PAGE_BG)
    draw = ImageDraw.Draw(preview)
    draw.text((margin, 26), title, fill=light_build.TITLE_COLOR,
              font=light_build.font(30, True))
    draw.text((margin, 66), subtitle, fill=light_build.SUBTITLE_COLOR,
              font=light_build.font(16))
    for index, name in enumerate(CURSOR_ORDER):
        col, row = index % columns, index // columns
        x = margin + col * (card_w + gap)
        y = header_h + row * (card_h + gap)
        draw.rounded_rectangle(
            (x, y, x + card_w - 1, y + card_h - 1), radius=16,
            fill=light_build.CARD_WHITE, outline=light_build.CARD_BORDER,
            width=1,
        )
        inner_w, inner_h = card_w - 16, 124
        inner = light_build.split_background(inner_w, inner_h, radius=10)
        preview.paste(inner, (x + 8, y + 8), inner)
        cursor = light_build.cursor_frame(cape, name, scale=preview_scale)
        rgba = preview.convert("RGBA")
        light_build.paste_centered(rgba, cursor, x + card_w // 2,
                                   y + 8 + inner_h // 2)
        preview = rgba.convert("RGB")
        draw = ImageDraw.Draw(preview)
        bounds = draw.textbbox((0, 0), name, font=light_build.font(13))
        draw.text(
            (x + card_w // 2 - (bounds[2] - bounds[0]) / 2, y + 140),
            name, fill=light_build.LABEL_COLOR, font=light_build.font(13),
        )
    return preview


def build_size_comparison(capes: dict[str, dict], color_label: str) -> Image.Image:
    """3 cursors x 3 sizes at one honest 3x preview scale."""
    names = ["arrow", "pointinghand", "wait"]
    size_labels = [("small", "Small · 0.75×"), ("medium", "Medium · 1×"),
                   ("large", "Large · 1.5×")]
    margin, gap = 30, 16
    cell_w, cell_h = 280, 170
    header_h = 110
    width = margin * 2 + 3 * cell_w + 2 * gap
    height = header_h + 3 * cell_h + 2 * gap + margin
    preview = Image.new("RGB", (width, height), light_build.PAGE_BG)
    draw = ImageDraw.Draw(preview)
    draw.text((margin, 24), f"Size variants · {color_label}",
              fill=light_build.TITLE_COLOR, font=light_build.font(30, True))
    draw.text((margin, 64),
              "Small, medium (current) and large at the same 3× preview scale.",
              fill=light_build.SUBTITLE_COLOR, font=light_build.font(16))
    for row, name in enumerate(names):
        for col, (size_key, size_label) in enumerate(size_labels):
            x = margin + col * (cell_w + gap)
            y = header_h + row * (cell_h + gap)
            draw.rounded_rectangle(
                (x, y, x + cell_w - 1, y + cell_h - 1), radius=16,
                fill=light_build.CARD_WHITE, outline=light_build.CARD_BORDER,
                width=1,
            )
            inner = light_build.split_background(cell_w - 16, cell_h - 44,
                                                 radius=10)
            preview.paste(inner, (x + 8, y + 8), inner)
            cursor = light_build.cursor_frame(capes[size_key], name, scale=3)
            rgba = preview.convert("RGBA")
            light_build.paste_centered(
                rgba, cursor, x + cell_w // 2, y + 8 + (cell_h - 44) // 2
            )
            preview = rgba.convert("RGB")
            draw = ImageDraw.Draw(preview)
            label = f"{name} · {size_label}"
            bounds = draw.textbbox((0, 0), label, font=light_build.font(13))
            draw.text(
                (x + cell_w // 2 - (bounds[2] - bounds[0]) / 2, y + cell_h - 30),
                label, fill=light_build.LABEL_COLOR, font=light_build.font(13),
            )
    return preview


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cape-only", action="store_true")
    parser.add_argument("--previews-only", action="store_true")
    args = parser.parse_args()

    built: dict[tuple[str, str], dict] = {}
    mediums: dict[str, dict] = {}
    for medium_path, color, name_prefix, id_prefix, file_prefix in VARIANTS:
        if not medium_path.exists():
            raise FileNotFoundError(f"Medium cape not found: {medium_path}")
        with medium_path.open("rb") as handle:
            medium = plistlib.load(handle)
        mediums[color] = medium
        for size_key, factor in SIZES.items():
            cape_name = f"{name_prefix} {size_key.capitalize()}"
            identifier = f"{id_prefix}.{size_key}.v3"
            author = (
                f"{medium.get('Author', '')} — {size_key.capitalize()} "
                f"variant ({factor}×)"
            )
            scaled = scale_cape(medium, factor, cape_name, identifier, author)
            validate_scaled(medium, scaled, factor,
                            expect_white_fill=(color == "light"))
            built[(color, size_key)] = scaled
            if not args.previews_only:
                file_name = f"{file_prefix}-{size_key.capitalize()}.cape"
                for path in (
                    ROOT / file_name,
                    ROOT / "theme" / file_name,
                    ROOT / "MonoRound-Compact" / "theme" / file_name,
                ):
                    path.parent.mkdir(parents=True, exist_ok=True)
                    with path.open("wb") as handle:
                        plistlib.dump(scaled, handle, fmt=plistlib.FMT_XML,
                                      sort_keys=False)
                    print(f"Wrote {path.relative_to(ROOT)}")

    if not args.cape_only:
        grid_specs = {
            "small": ("Small", "Every cursor uses the same fixed 4× preview scale.", 4),
            "large": ("Large", "Every cursor uses the same fixed 2.5× preview scale.", 2.5),
        }
        grids = {}
        for color, color_label in (("dark", "Dark"), ("light", "Light")):
            for size_key, (size_label, subtitle, scale) in grid_specs.items():
                grids[(color, size_key)] = build_size_grid(
                    built[(color, size_key)],
                    f"Complete cursor set · {color_label} · {size_label}",
                    subtitle,
                    scale,
                )
        comparisons = {
            color: build_size_comparison(
                {"small": built[(color, "small")],
                 "medium": mediums[color],
                 "large": built[(color, "large")]},
                color_label,
            )
            for color, color_label in (("dark", "Dark"), ("light", "Light"))
        }
        for preview_root in light_build.PREVIEW_ROOTS:
            preview_root.mkdir(parents=True, exist_ok=True)
            for (color, size_key), image in grids.items():
                image.save(
                    preview_root / f"all-cursors-{color}-{size_key}-split.png",
                    optimize=True,
                )
            for color, image in comparisons.items():
                image.save(preview_root / f"size-variants-{color}.png",
                           optimize=True)
        print(f"Wrote size-variant previews to "
              f"{len(light_build.PREVIEW_ROOTS)} preview roots.")

    print("Size variants built and validated.")


if __name__ == "__main__":
    main()
