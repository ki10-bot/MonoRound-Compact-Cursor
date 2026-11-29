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

Previews are rendered by build_previews.py (run automatically unless
--cape-only is given).

Usage:
  python3 source/build_size_variants.py [--cape-only] [--previews-only]
"""

from __future__ import annotations

import argparse
import io
import plistlib
from pathlib import Path

import numpy as np
from PIL import Image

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
        import build_previews
        build_previews.main()

    print("Size variants built and validated.")


if __name__ == "__main__":
    main()
