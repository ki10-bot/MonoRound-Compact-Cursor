#!/usr/bin/env python3
"""Build the compact, vector-based Mono Round Mousecape theme."""

from __future__ import annotations

import io
import json
import math
import plistlib
import shutil
import zipfile
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt, label


ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
ASSETS = ROOT / "assets"
REFERENCE = ASSETS / "reference-pointer.png"
BUNDLED_VECTOR_ROOT = ROOT / "vector-sources"
EXTERNAL_VECTOR_ROOT = ROOT.parent / "reference-macos27" / "source" / "hiservices"
VECTOR_ROOT = (
    BUNDLED_VECTOR_ROOT
    if BUNDLED_VECTOR_ROOT.exists()
    else EXTERNAL_VECTOR_ROOT
)

THEME_NAME = "Mono Round Compact"
THEME_FILE = "MonoRound-Compact.cape"
IDENTIFIER = "local.monoround.compact.v3"
REPS = (1, 2, 5, 10)
SUPERSAMPLE = 4
PADDING = 2
OUTLINE_POINTS = 1.0
VECTOR_SCALE = 0.68


CAPE_IDS = {
    "arrow": ["com.apple.coregraphics.Arrow"],
    "ibeam": ["com.apple.coregraphics.IBeam"],
    "wait": ["com.apple.coregraphics.Wait"],
    "move": ["com.apple.coregraphics.Move"],
    "copy": ["com.apple.coregraphics.Copy", "com.apple.cursor.5"],
    "makealias": ["com.apple.coregraphics.Alias", "com.apple.cursor.2"],
    "contextualmenu": ["com.apple.coregraphics.ArrowCtx", "com.apple.cursor.24"],
    "notallowed": ["com.apple.cursor.3"],
    "busybutclickable": ["com.apple.cursor.4"],
    "cross": ["com.apple.cursor.7", "com.apple.cursor.8"],
    "screenshotselection": ["com.apple.cursor.9"],
    "screenshotwindow": ["com.apple.cursor.10"],
    "closedhand": ["com.apple.cursor.11"],
    "openhand": ["com.apple.cursor.12"],
    "pointinghand": ["com.apple.cursor.13"],
    "countinguphand": ["com.apple.cursor.14"],
    "countingdownhand": ["com.apple.cursor.15"],
    "countingupandownhand": ["com.apple.cursor.16"],
    "resizeleft": ["com.apple.cursor.17"],
    "resizeright": ["com.apple.cursor.18"],
    "resizeleftright": ["com.apple.cursor.19"],
    "cell": ["com.apple.cursor.20", "com.apple.cursor.41"],
    "resizeup": ["com.apple.cursor.21"],
    "resizedown": ["com.apple.cursor.22"],
    "resizeupdown": ["com.apple.cursor.23"],
    "poof": ["com.apple.cursor.25"],
    "ibeamvertical": ["com.apple.cursor.26"],
    "resizeeast": ["com.apple.cursor.27"],
    "resizeeastwest": ["com.apple.cursor.28"],
    "resizenortheast": ["com.apple.cursor.29"],
    "resizenortheastsouthwest": ["com.apple.cursor.30"],
    "resizenorth": ["com.apple.cursor.31"],
    "resizenorthsouth": ["com.apple.cursor.32"],
    "resizenorthwest": ["com.apple.cursor.33"],
    "resizenorthwestsoutheast": ["com.apple.cursor.34"],
    "resizesoutheast": ["com.apple.cursor.35"],
    "resizesouth": ["com.apple.cursor.36"],
    "resizesouthwest": ["com.apple.cursor.37"],
    "resizewest": ["com.apple.cursor.38"],
    "help": ["com.apple.cursor.40"],
    "zoomin": ["com.apple.cursor.42"],
    "zoomout": ["com.apple.cursor.43"],
}

CUSTOM_ROLES = {
    "arrow",
    "ibeam",
    "wait",
    "poof",
    "busybutclickable",
    "notallowed",
}
HAND_ROLES = {"pointinghand", "openhand", "closedhand"}
ALL_HAND_ROLES = {name for name in CAPE_IDS if "hand" in name}
TARGET_HAND_HEIGHT = 20.0


@dataclass(frozen=True)
class CursorSpec:
    name: str
    width: int
    height: int
    hot_x: float
    hot_y: float
    frames: int = 1
    duration: float = 1.0
    source: Path | None = None


def source_folder(name: str) -> Path:
    if name in HAND_ROLES:
        return VECTOR_ROOT / "macos27" / name
    return VECTOR_ROOT / name


def output_size(spec: CursorSpec) -> tuple[int, int]:
    return spec.width + PADDING * 2, spec.height + PADDING * 2


def output_hotspot(spec: CursorSpec) -> tuple[float, float]:
    return spec.hot_x + PADDING, spec.hot_y + PADDING


def source_info(name: str) -> tuple[Path, dict, float, float]:
    folder = source_folder(name)
    pdf = folder / "cursor.pdf"
    plist = folder / "info.plist"
    if not pdf.exists() or not plist.exists():
        raise FileNotFoundError(f"Missing vector source for {name}: {folder}")
    with plist.open("rb") as handle:
        metadata = plistlib.load(handle)
    with pymupdf.open(pdf) as document:
        page = document[0]
        page_width = float(page.rect.width)
        page_height = float(page.rect.height)
    return pdf, metadata, page_width, page_height


@lru_cache(maxsize=16)
def visible_alpha_height(pdf: Path, frames: int) -> float:
    """Measure the tallest visible frame in source PDF points."""
    sample_scale = 4
    with pymupdf.open(pdf) as document:
        page = document[0]
        pixmap = page.get_pixmap(
            matrix=pymupdf.Matrix(sample_scale, sample_scale), alpha=True
        )
    rendered = Image.frombytes(
        "RGBA", (pixmap.width, pixmap.height), pixmap.samples
    )
    alpha = rendered.getchannel("A")
    frame_height = alpha.height / frames
    maximum = 1
    for index in range(frames):
        frame = alpha.crop(
            (
                0,
                round(index * frame_height),
                alpha.width,
                round((index + 1) * frame_height),
            )
        )
        bounds = frame.getbbox()
        if bounds:
            maximum = max(maximum, bounds[3] - bounds[1])
    return maximum / sample_scale


def build_specs() -> dict[str, CursorSpec]:
    # The custom pointer is intentionally close to the classic 17×23 pt
    # macOS cursor instead of the previous oversized 34×40 pt artwork.
    values = [
        CursorSpec("arrow", 21, 24, 2.0, 2.0),
        CursorSpec("ibeam", 11, 20, 5.5, 10.0),
        CursorSpec("wait", 20, 20, 10.0, 10.0, 12, 0.065),
        CursorSpec("poof", 20, 18, 10.0, 9.0),
        CursorSpec("busybutclickable", 34, 26, 2.0, 2.0, 12, 0.065),
        CursorSpec("notallowed", 34, 26, 2.0, 2.0),
    ]

    for name in CAPE_IDS:
        if name in CUSTOM_ROLES:
            continue
        pdf, metadata, page_width, page_height = source_info(name)
        frames = int(metadata.get("frames", 1) or 1)
        natural_height = page_height / frames
        scale = VECTOR_SCALE
        if name in ALL_HAND_ROLES:
            scale = min(
                1.4,
                max(0.65, TARGET_HAND_HEIGHT / visible_alpha_height(pdf, frames)),
            )
        width = max(1, round(page_width * scale))
        height = max(1, round(natural_height * scale))
        scale_x = width / page_width
        scale_y = height / natural_height
        duration = float(metadata.get("delay", 0) or 0)
        values.append(
            CursorSpec(
                name=name,
                width=width,
                height=height,
                hot_x=float(metadata.get("hotx", page_width / 2)) * scale_x,
                hot_y=float(metadata.get("hoty", natural_height / 2)) * scale_y,
                frames=frames,
                duration=duration if frames > 1 and duration > 0 else 1.0,
                source=pdf,
            )
        )

    result = {spec.name: spec for spec in values}
    if set(result) != set(CAPE_IDS):
        raise ValueError(
            f"Cursor role mismatch: missing={set(CAPE_IDS)-set(result)}, "
            f"extra={set(result)-set(CAPE_IDS)}"
        )
    return result


@lru_cache(maxsize=1)
def reference_arrow_mask() -> Image.Image:
    image = Image.open(REFERENCE).convert("L")
    mask = image.point(lambda value: 255 if value < 150 else 0, mode="L")
    bounds = mask.getbbox()
    if not bounds:
        raise ValueError(f"No dark pointer silhouette found in {REFERENCE}")
    return mask.crop(bounds)


def blank_mask(spec: CursorSpec, rep: int) -> Image.Image:
    width, height = output_size(spec)
    factor = rep * SUPERSAMPLE
    return Image.new("L", (width * factor, height * factor), 0)


def paste_reference_arrow(
    canvas: Image.Image,
    factor: int,
    x_points: float = PADDING + 1.5,
    y_points: float = PADDING + 1.5,
):
    """Place the unchanged 18×20 pt pointer body on any larger canvas."""
    source = reference_arrow_mask().resize(
        (round(18 * factor), round(20 * factor)),
        Image.Resampling.LANCZOS,
    )
    x = round(x_points * factor)
    y = round(y_points * factor)
    canvas.paste(source, (x, y))


def render_arrow_mask(spec: CursorSpec, rep: int) -> list[Image.Image]:
    factor = rep * SUPERSAMPLE
    canvas = blank_mask(spec, rep)
    paste_reference_arrow(canvas, factor)
    return [canvas]


def rounded_line(draw: ImageDraw.ImageDraw, points, width: int, fill=255):
    draw.line(points, fill=fill, width=width, joint="curve")
    radius = width / 2
    for x, y in (points[0], points[-1]):
        draw.ellipse(
            (
                round(x - radius),
                round(y - radius),
                round(x + radius),
                round(y + radius),
            ),
            fill=fill,
        )


def render_ibeam_mask(spec: CursorSpec, rep: int) -> list[Image.Image]:
    factor = rep * SUPERSAMPLE
    canvas = blank_mask(spec, rep)
    draw = ImageDraw.Draw(canvas)
    ox = oy = PADDING * factor
    width = max(1, round(1.7 * factor))

    def pt(x, y):
        return round(ox + x * factor), round(oy + y * factor)

    rounded_line(draw, [pt(5.5, 2.0), pt(5.5, 18.0)], width)
    rounded_line(draw, [pt(2.0, 2.0), pt(9.0, 2.0)], width)
    rounded_line(draw, [pt(2.0, 18.0), pt(9.0, 18.0)], width)
    return [canvas]


def draw_open_ring(
    draw: ImageDraw.ImageDraw,
    center: tuple[float, float],
    radius: float,
    stroke: float,
    angle: float,
    factor: int,
):
    """Draw the exact open-ring language shared by Wait and Busy."""
    cx, cy = center
    radius_px = radius * factor
    stroke_px = max(1, round(stroke * factor))
    gap = 76
    start = angle + gap / 2
    end = angle + 360 - gap / 2
    bounds = (
        round(cx - radius_px),
        round(cy - radius_px),
        round(cx + radius_px),
        round(cy + radius_px),
    )
    draw.arc(bounds, start=start, end=end, fill=255, width=stroke_px)

    # Place the round caps on the arc centerline so they remain connected.
    center_radius = radius_px - stroke_px / 2
    cap_radius = stroke_px / 2
    for degrees in (start, end):
        radians = math.radians(degrees)
        x = cx + math.cos(radians) * center_radius
        y = cy + math.sin(radians) * center_radius
        draw.ellipse(
            (
                round(x - cap_radius),
                round(y - cap_radius),
                round(x + cap_radius),
                round(y + cap_radius),
            ),
            fill=255,
        )


def render_wait_mask(spec: CursorSpec, rep: int) -> list[Image.Image]:
    factor = rep * SUPERSAMPLE
    result = []
    for frame in range(spec.frames):
        canvas = blank_mask(spec, rep)
        draw = ImageDraw.Draw(canvas)
        center = (
            (PADDING + spec.width / 2) * factor,
            (PADDING + spec.height / 2) * factor,
        )
        draw_open_ring(
            draw,
            center,
            radius=7.3,
            stroke=2.0,
            angle=-90 + frame * (360 / spec.frames),
            factor=factor,
        )
        result.append(canvas)
    return result


def render_busy_mask(spec: CursorSpec, rep: int) -> list[Image.Image]:
    factor = rep * SUPERSAMPLE
    result = []
    for frame in range(spec.frames):
        canvas = blank_mask(spec, rep)
        paste_reference_arrow(canvas, factor)
        draw_open_ring(
            ImageDraw.Draw(canvas),
            center=((PADDING + 28.5) * factor, (PADDING + 16) * factor),
            radius=5.0,
            stroke=1.5,
            angle=-90 + frame * (360 / spec.frames),
            factor=factor,
        )
        result.append(canvas)
    return result


def render_not_allowed_mask(spec: CursorSpec, rep: int) -> list[Image.Image]:
    factor = rep * SUPERSAMPLE
    canvas = blank_mask(spec, rep)
    paste_reference_arrow(canvas, factor)
    draw = ImageDraw.Draw(canvas)
    cx = (PADDING + 28.5) * factor
    cy = (PADDING + 16) * factor
    radius = 5.0 * factor
    stroke = max(1, round(1.5 * factor))
    draw.ellipse(
        (
            round(cx - radius),
            round(cy - radius),
            round(cx + radius),
            round(cy + radius),
        ),
        outline=255,
        width=stroke,
    )
    diagonal = 3.6 * factor
    rounded_line(
        draw,
        [
            (round(cx - diagonal), round(cy - diagonal)),
            (round(cx + diagonal), round(cy + diagonal)),
        ],
        stroke,
    )
    return [canvas]


def render_poof_mask(spec: CursorSpec, rep: int) -> list[Image.Image]:
    """A single calm cloud silhouette without an oversized pointer or debris."""
    factor = rep * SUPERSAMPLE
    canvas = blank_mask(spec, rep)
    draw = ImageDraw.Draw(canvas)
    ox = PADDING * factor
    oy = PADDING * factor

    def bounds(x0, y0, x1, y1):
        return (
            round(ox + x0 * factor),
            round(oy + y0 * factor),
            round(ox + x1 * factor),
            round(oy + y1 * factor),
        )

    draw.ellipse(bounds(3.5, 7.0, 11.5, 15.0), fill=255)
    draw.ellipse(bounds(6.0, 3.0, 15.5, 14.5), fill=255)
    draw.ellipse(bounds(11.0, 6.0, 17.5, 14.5), fill=255)
    draw.rounded_rectangle(
        bounds(5.0, 9.0, 16.0, 15.0),
        radius=round(3.0 * factor),
        fill=255,
    )
    return [canvas]


def render_pdf_masks(spec: CursorSpec, rep: int) -> list[Image.Image]:
    if spec.source is None:
        raise ValueError(f"No PDF source configured for {spec.name}")
    factor = rep * SUPERSAMPLE
    target_width = spec.width * factor
    target_frame_height = spec.height * factor
    target_height = target_frame_height * spec.frames

    with pymupdf.open(spec.source) as document:
        page = document[0]
        matrix = pymupdf.Matrix(
            target_width / page.rect.width,
            target_height / page.rect.height,
        )
        pixmap = page.get_pixmap(matrix=matrix, alpha=True)
    rendered = Image.frombytes(
        "RGBA", (pixmap.width, pixmap.height), pixmap.samples
    )
    if rendered.size != (target_width, target_height):
        rendered = rendered.resize(
            (target_width, target_height), Image.Resampling.LANCZOS
        )
    alpha = rendered.getchannel("A")
    if spec.name in ALL_HAND_ROLES:
        source_mask = alpha
    else:
        luminance = np.asarray(rendered.convert("L"), dtype=np.uint16)
        opacity = np.asarray(alpha, dtype=np.uint16)
        darkness = ((255 - luminance) * opacity // 255).astype(np.uint8)
        source_mask = Image.fromarray(darkness, "L")

    frames = []
    offset = PADDING * factor
    for index in range(spec.frames):
        artwork = source_mask.crop(
            (
                0,
                index * target_frame_height,
                target_width,
                (index + 1) * target_frame_height,
            )
        )
        canvas = blank_mask(spec, rep)
        canvas.paste(artwork, (offset, offset))
        frames.append(canvas)
    return frames


def raw_masks(spec: CursorSpec, rep: int) -> list[Image.Image]:
    if spec.name == "arrow":
        return render_arrow_mask(spec, rep)
    if spec.name == "ibeam":
        return render_ibeam_mask(spec, rep)
    if spec.name == "wait":
        return render_wait_mask(spec, rep)
    if spec.name == "poof":
        return render_poof_mask(spec, rep)
    if spec.name == "busybutclickable":
        return render_busy_mask(spec, rep)
    if spec.name == "notallowed":
        return render_not_allowed_mask(spec, rep)
    return render_pdf_masks(spec, rep)


def style_mask(mask: Image.Image, rep: int) -> Image.Image:
    factor = rep * SUPERSAMPLE
    raw = np.asarray(mask, dtype=np.uint8)
    solid = raw >= 16
    radius = max(1, round(OUTLINE_POINTS * factor))
    # Euclidean distance produces a genuinely circular outline around curves.
    # It is also linear in image size, unlike dilation with a large disk.
    outline = distance_transform_edt(~solid) <= radius

    white = Image.new("RGBA", mask.size, (255, 255, 255, 0))
    white.putalpha(Image.fromarray((outline * 255).astype(np.uint8), "L"))
    black = Image.new("RGBA", mask.size, (0, 0, 0, 0))
    black.putalpha(mask)
    white.alpha_composite(black)

    width, height = mask.width // SUPERSAMPLE, mask.height // SUPERSAMPLE
    return white.resize((width, height), Image.Resampling.LANCZOS)


def render_frames(spec: CursorSpec, rep: int) -> list[Image.Image]:
    return [style_mask(mask, rep) for mask in raw_masks(spec, rep)]


def render_sheet(spec: CursorSpec, rep: int) -> Image.Image:
    frames = render_frames(spec, rep)
    width, height = output_size(spec)
    sheet = Image.new(
        "RGBA", (width * rep, height * rep * spec.frames), (0, 0, 0, 0)
    )
    for index, frame in enumerate(frames):
        sheet.alpha_composite(frame, (0, index * height * rep))
    return sheet


def png_bytes(image: Image.Image) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, "PNG", optimize=True)
    return buffer.getvalue()


def build_cape(specs: dict[str, CursorSpec]) -> Path:
    entries = {}
    for name, identifiers in CAPE_IDS.items():
        spec = specs[name]
        width, height = output_size(spec)
        hot_x, hot_y = output_hotspot(spec)
        entry = {
            "FrameCount": spec.frames,
            "FrameDuration": float(spec.duration if spec.frames > 1 else 1.0),
            "HotSpotX": float(hot_x),
            "HotSpotY": float(hot_y),
            "PointsWide": float(width),
            "PointsHigh": float(height),
            "Representations": [
                png_bytes(render_sheet(spec, rep)) for rep in REPS
            ],
        }
        for identifier in identifiers:
            entries[identifier] = entry

    cape = {
        "Author": "Custom flat treatment based on supplied and vector references",
        "CapeName": THEME_NAME,
        "CapeVersion": 3.0,
        "Cloud": False,
        "Cursors": entries,
        "HiDPI": True,
        "Identifier": IDENTIFIER,
        "MinimumVersion": 2.0,
        "Version": 2.0,
    }
    output = DIST / THEME_FILE
    with output.open("wb") as handle:
        plistlib.dump(cape, handle, fmt=plistlib.FMT_XML, sort_keys=False)
    return output


def font(size: int, bold=False):
    path = (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    )
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def build_preview(specs: dict[str, CursorSpec]) -> Path:
    columns = 6
    card_w, card_h = 170, 142
    margin, header = 24, 116
    rows = math.ceil(len(specs) / columns)
    preview = Image.new(
        "RGB",
        (margin * 2 + columns * card_w, header + margin + rows * card_h),
        "#f6f6f4",
    )
    draw = ImageDraw.Draw(preview)
    draw.text((margin, 22), THEME_NAME, fill="#111111", font=font(31, True))
    draw.text(
        (margin, 63),
        "V3 · kompakte macOS-Größe · glatte Vektorkurven · alle bei exakt 3×",
        fill="#555555",
        font=font(15),
    )
    draw.text(
        (margin, 87),
        "Der feste 3×-Maßstab macht die relativen Größen direkt vergleichbar.",
        fill="#777777",
        font=font(13),
    )

    preview_scale = 3
    for index, (name, spec) in enumerate(specs.items()):
        column, row = index % columns, index // columns
        x = margin + column * card_w
        y = header + row * card_h
        card = (x + 5, y + 5, x + card_w - 5, y + card_h - 8)
        draw.rounded_rectangle(
            card, radius=14, fill="#ffffff", outline="#d8d8d4", width=1
        )
        area = (x + 15, y + 15, x + card_w - 15, y + 101)
        ax0, ay0, ax1, ay1 = area
        midpoint = round((ax0 + ax1) / 2)
        draw.rounded_rectangle(area, radius=9, fill="#e8e8e5")
        draw.rounded_rectangle(
            (midpoint, ay0, ax1, ay1), radius=9, fill="#252525"
        )
        draw.rectangle((midpoint, ay0, ax1 - 9, ay1), fill="#252525")

        cursor = render_frames(spec, preview_scale)[0]
        px = x + card_w // 2 - cursor.width // 2
        py = y + 58 - cursor.height // 2
        preview.paste(cursor, (px, py), cursor)

        bounds = draw.textbbox((0, 0), name, font=font(12))
        draw.text(
            (x + card_w // 2 - (bounds[2] - bounds[0]) / 2, y + 112),
            name,
            fill="#222222",
            font=font(12),
        )

    output = DIST / "preview-v3.png"
    preview.save(output, "PNG", optimize=True)
    return output


def visible_bounds_points(spec: CursorSpec) -> list[float]:
    image = render_frames(spec, 10)[0]
    alpha = image.getchannel("A")
    visible = alpha.point(lambda value: 255 if value >= 16 else 0)
    bounds = visible.getbbox()
    if not bounds:
        return [0, 0]
    return [
        round((bounds[2] - bounds[0]) / 10, 1),
        round((bounds[3] - bounds[1]) / 10, 1),
    ]


def write_manifest(specs: dict[str, CursorSpec]) -> Path:
    output = DIST / "manifest.json"
    payload = {
        "name": THEME_NAME,
        "identifier": IDENTIFIER,
        "artworks": len(specs),
        "mousecape_identifiers": sum(len(ids) for ids in CAPE_IDS.values()),
        "representations": list(REPS),
        "vector_scale": VECTOR_SCALE,
        "padding_points": PADDING,
        "outline_points": OUTLINE_POINTS,
        "cursors": [
            {
                "name": spec.name,
                "canvas_points": list(output_size(spec)),
                "visible_bounds_points": visible_bounds_points(spec),
                "hotspot": [round(value, 3) for value in output_hotspot(spec)],
                "frames": spec.frames,
                "frame_duration": spec.duration,
                "source": "custom" if spec.source is None else "vector reference",
                "identifiers": CAPE_IDS[spec.name],
            }
            for spec in specs.values()
        ],
    }
    output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return output


def source_files(specs: dict[str, CursorSpec]) -> list[Path]:
    files = set()
    for spec in specs.values():
        if spec.source is not None:
            files.add(spec.source)
            files.add(spec.source.with_name("info.plist"))
    return sorted(files)


def build_zip(files: list[Path], specs: dict[str, CursorSpec]) -> Path:
    output = DIST / "MonoRound-Compact-Mousecape.zip"
    readme = ROOT / "README.md"
    if not readme.exists():
        readme = ROOT.parent / "README.md"
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in files:
            archive.write(path, path.name)
        archive.write(readme, "README.md")
        archive.write(ROOT / "requirements.txt", "source/requirements.txt")
        archive.write(ROOT / "build_theme.py", "source/build_theme.py")
        archive.write(REFERENCE, "source/assets/reference-pointer.png")
        for path in source_files(specs):
            relative = path.relative_to(VECTOR_ROOT)
            archive.write(path, Path("source/vector-sources") / relative)
    return output


def validate(cape_path: Path, specs: dict[str, CursorSpec]):
    with cape_path.open("rb") as handle:
        cape = plistlib.load(handle)
    cursors = cape["Cursors"]
    expected_ids = {identifier for ids in CAPE_IDS.values() for identifier in ids}
    if set(cursors) != expected_ids:
        raise AssertionError("Mousecape identifier set is incomplete")

    for name, identifiers in CAPE_IDS.items():
        spec = specs[name]
        entry = cursors[identifiers[0]]
        width, height = output_size(spec)
        if entry["FrameCount"] != spec.frames:
            raise AssertionError(f"Wrong frame count for {name}")
        for rep, data in zip(REPS, entry["Representations"]):
            with Image.open(io.BytesIO(data)) as sheet:
                expected = (width * rep, height * rep * spec.frames)
                if sheet.mode != "RGBA" or sheet.size != expected:
                    raise AssertionError(
                        f"Invalid {name}@{rep}x: {sheet.mode} {sheet.size}, "
                        f"expected RGBA {expected}"
                    )
                frame_height = height * rep
                for index in range(spec.frames):
                    frame = sheet.crop(
                        (
                            0,
                            index * frame_height,
                            sheet.width,
                            (index + 1) * frame_height,
                        )
                    )
                    alpha = frame.getchannel("A")
                    if alpha.getbbox() is None:
                        raise AssertionError(f"Empty {name}@{rep}x frame {index}")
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
                    if edge_max >= 16:
                        raise AssertionError(
                            f"Visible edge clipping in {name}@{rep}x frame {index}"
                        )

    # The loading cursor must be one connected open ring. Detached cap dots
    # were the specific artifact reported in V2.
    wait = render_frames(specs["wait"], 5)[0]
    pixels = np.asarray(wait)
    black = (pixels[:, :, 0] < 64) & (pixels[:, :, 3] > 127)
    components, count = label(black)
    if count != 1:
        raise AssertionError(f"Wait cursor has {count} detached black components")


def main():
    if not REFERENCE.exists():
        raise FileNotFoundError(f"Missing supplied pointer reference: {REFERENCE}")
    if not VECTOR_ROOT.exists():
        raise FileNotFoundError(
            "Missing vector sources. Place the reference repository beside this "
            "folder or provide source/vector-sources in the package."
        )

    shutil.rmtree(DIST, ignore_errors=True)
    DIST.mkdir(parents=True, exist_ok=True)
    specs = build_specs()
    cape = build_cape(specs)
    preview = build_preview(specs)
    master = DIST / "base-cursor-v3.png"
    render_frames(specs["arrow"], 10)[0].save(master, "PNG", optimize=True)
    manifest = write_manifest(specs)
    validate(cape, specs)
    package = build_zip([cape, preview, master, manifest], specs)
    print(
        f"Built {len(specs)} compact vector artworks for "
        f"{sum(len(ids) for ids in CAPE_IDS.values())} Mousecape identifiers."
    )
    print(cape)
    print(preview)
    print(package)


if __name__ == "__main__":
    main()
