#!/usr/bin/env python3
"""Build Windows cursor schemes (.cur / .ani + install.inf) from the capes.

For each of the six Mousecape variants (dark / light x small / medium /
large) this script writes a ready-to-install Windows scheme to
``windows/<Variant>/``:

  pointer.cur      Normal Select          (arrow)
  help.cur         Help Select            (help)
  working.ani      Working in Background  (busybutclickable, 12 frames)
  busy.ani         Busy                   (wait, 12 frames)
  precision.cur    Precision Select       (cross)
  text.cur         Text Select            (ibeam)
  unavailable.cur  Unavailable            (notallowed)
  vert.cur         Vertical Resize        (resizenorthsouth)
  horz.cur         Horizontal Resize      (resizeeastwest)
  dgn1.cur         Diagonal Resize 1      (resizenorthwestsoutheast)
  dgn2.cur         Diagonal Resize 2      (resizenortheastsouthwest)
  move.cur         Move                   (move)
  alternate.cur    Alternate Select       (resizeup)
  link.cur         Link Select            (pointinghand)
  install.inf      right-click -> Install registers the scheme

Handwriting, Location Select and Person Select reuse ``pointer.cur``.

Windows geometry
----------------
Windows draws every cursor inside a square box whose base size is 32 px at
100 % display scaling (larger with the pointer-size slider or higher DPI)
and picks the closest image stored in the file. Each cursor therefore
stores five images: 32, 48, 64, 96 and 128 px (32-bit BGRA with alpha).

One Mousecape point maps to one Windows base pixel, so Small and Medium are
pixel-identical in size to macOS. Large is uniformly fitted so the biggest
regular cursor (the hand) still fits the 32 px box (about 1.34x). The
status cursors (Working in Background / Unavailable) keep the arrow exactly
where Normal Select draws it; when the side-by-side symbol does not fit, it
moves to the bottom-right corner of the box (the classic Windows layout).

Usage:
  python3 source/build_windows_cursors.py
"""

from __future__ import annotations

import io
import math
import plistlib
import struct
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
WINDOWS_ROOT = ROOT / "windows"

BOX = 32                       # Windows base cursor box (units = base px)
MARGIN = 1.0                   # transparent margin inside the box (units)
MASTER = 10                    # master resolution: px per unit
SIZES = (32, 48, 64, 96, 128)  # images stored in every .cur / .ani frame
REP_10X = 3                    # index of the 10x representation in capes

# (variant folder / cape stem, scheme name)
VARIANTS = [
    ("MonoRound-Compact-Small", "Mono Round Compact Small"),
    ("MonoRound-Compact", "Mono Round Compact"),
    ("MonoRound-Compact-Large", "Mono Round Compact Large"),
    ("MonoRound-Compact-Light-Small", "Mono Round Compact Light Small"),
    ("MonoRound-Compact-Light", "Mono Round Compact Light"),
    ("MonoRound-Compact-Light-Large", "Mono Round Compact Light Large"),
]

# Windows file -> (Mousecape identifier, kind)
ROLES = {
    "pointer": ("com.apple.coregraphics.Arrow", "regular"),
    "help": ("com.apple.cursor.40", "regular"),
    "working": ("com.apple.cursor.4", "status"),
    "busy": ("com.apple.coregraphics.Wait", "regular"),
    "precision": ("com.apple.cursor.7", "regular"),
    "text": ("com.apple.coregraphics.IBeam", "regular"),
    "unavailable": ("com.apple.cursor.3", "status"),
    "vert": ("com.apple.cursor.32", "regular"),
    "horz": ("com.apple.cursor.28", "regular"),
    "dgn1": ("com.apple.cursor.34", "regular"),
    "dgn2": ("com.apple.cursor.30", "regular"),
    "move": ("com.apple.coregraphics.Move", "regular"),
    "alternate": ("com.apple.cursor.21", "regular"),
    "link": ("com.apple.cursor.13", "regular"),
}

# The 17 Windows scheme slots in registry order -> file key.
SCHEME_ORDER = [
    ("Arrow", "Normal Select", "pointer"),
    ("Help", "Help Select", "help"),
    ("AppStarting", "Working in Background", "working"),
    ("Wait", "Busy", "busy"),
    ("Crosshair", "Precision Select", "precision"),
    ("IBeam", "Text Select", "text"),
    ("NWPen", "Handwriting", "pointer"),
    ("No", "Unavailable", "unavailable"),
    ("SizeNS", "Vertical Resize", "vert"),
    ("SizeWE", "Horizontal Resize", "horz"),
    ("SizeNWSE", "Diagonal Resize 1", "dgn1"),
    ("SizeNESW", "Diagonal Resize 2", "dgn2"),
    ("SizeAll", "Move", "move"),
    ("UpArrow", "Alternate Select", "alternate"),
    ("Hand", "Link Select", "link"),
    ("Pin", "Location Select", "pointer"),
    ("Person", "Person Select", "pointer"),
]


# --------------------------------------------------------------------------
# Cape helpers
# --------------------------------------------------------------------------

def load_cape(stem: str) -> dict:
    with (ROOT / "theme" / f"{stem}.cape").open("rb") as handle:
        return plistlib.load(handle)


def cape_frames(entry: dict) -> list[Image.Image]:
    """All frames of a cursor at 10 px per point."""
    sheet = Image.open(io.BytesIO(entry["Representations"][REP_10X]))
    sheet = sheet.convert("RGBA")
    count = int(entry["FrameCount"])
    frame_h = sheet.height // count
    return [sheet.crop((0, i * frame_h, sheet.width, (i + 1) * frame_h))
            for i in range(count)]


def alpha_bbox(images: list[Image.Image]) -> tuple[int, int, int, int]:
    box = None
    for image in images:
        b = image.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
        if b is None:
            continue
        box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]),
                                     max(box[2], b[2]), max(box[3], b[3]))
    assert box is not None, "empty cursor"
    return box


def composite(master: Image.Image, image: Image.Image, x: int, y: int) -> None:
    """alpha_composite that also accepts negative offsets."""
    left, top = max(0, -x), max(0, -y)
    if left or top:
        image = image.crop((left, top, image.width, image.height))
    master.alpha_composite(image, (x + left, y + top))


def scale_image(image: Image.Image, factor: float) -> Image.Image:
    if abs(factor - 1.0) < 1e-9:
        return image
    size = (max(1, round(image.width * factor)),
            max(1, round(image.height * factor)))
    return image.resize(size, Image.Resampling.LANCZOS)


# --------------------------------------------------------------------------
# Layout: every cursor becomes a list of master frames (320x320) + hotspot
# --------------------------------------------------------------------------

def variant_factor(cape: dict) -> float:
    """Uniform scale so every regular cursor fits the 32-unit box."""
    usable = BOX - 2 * MARGIN - 1  # 1 unit reserved for hotspot snapping
    largest = 0.0
    for ident, kind in ROLES.values():
        if kind != "regular":
            continue
        frames = cape_frames(cape["Cursors"][ident])
        x0, y0, x1, y1 = alpha_bbox(frames)
        largest = max(largest, (x1 - x0) / 10, (y1 - y0) / 10)
    # Status arrows share the arrow geometry, so they are covered as well.
    return min(1.0, usable / largest)


def place_regular(entry: dict, factor: float):
    frames = [scale_image(f, factor) for f in cape_frames(entry)]
    x0, y0, x1, y1 = alpha_bbox(frames)
    hx = float(entry["HotSpotX"]) * factor * 10
    hy = float(entry["HotSpotY"]) * factor * 10
    # Top-left align the content box at MARGIN, then shift right/down by
    # less than one unit so the hotspot lands on a whole base pixel.
    tx = MARGIN * MASTER - x0
    ty = MARGIN * MASTER - y0
    tx += math.ceil((hx + tx) / MASTER) * MASTER - (hx + tx)
    ty += math.ceil((hy + ty) / MASTER) * MASTER - (hy + ty)
    tx, ty = round(tx), round(ty)
    masters = []
    for frame in frames:
        master = Image.new("RGBA", (BOX * MASTER, BOX * MASTER), (0, 0, 0, 0))
        composite(master, frame, tx, ty)
        masters.append(master)
    hotspot = ((hx + tx) / MASTER, (hy + ty) / MASTER)
    return masters, hotspot, (tx, ty)


def split_status_frame(frame: Image.Image) -> tuple[int, int]:
    """Return the empty column gap between arrow and symbol (px)."""
    alpha = np.asarray(frame.getchannel("A"))
    cols = (alpha > 8).any(axis=0)
    runs, start = [], None
    for x, filled in enumerate(cols):
        if filled and start is None:
            start = x
        elif not filled and start is not None:
            runs.append((start, x))
            start = None
    if start is not None:
        runs.append((start, len(cols)))
    assert len(runs) >= 2, "status cursor without arrow/symbol gap"
    return runs[0][1], runs[1][0]


def place_status(entry: dict, arrow_entry: dict, factor: float):
    """Arrow at the Normal Select position + symbol (moved if needed)."""
    _, arrow_hotspot, (tx, ty) = place_regular(arrow_entry, factor)
    frames = [scale_image(f, factor) for f in cape_frames(entry)]
    gap_start, gap_end = split_status_frame(frames[0])
    split = (gap_start + gap_end) // 2
    arrows = [f.crop((0, 0, split, f.height)) for f in frames]
    symbols = [f.crop((split, 0, f.width, f.height)) for f in frames]
    sx0, sy0, sx1, sy1 = alpha_bbox(symbols)
    sym_w, sym_h = sx1 - sx0, sy1 - sy0
    # Original position of the symbol in master coordinates.
    ox, oy = split + sx0 + tx, sy0 + ty
    limit = (BOX - MARGIN) * MASTER
    if ox + sym_w > limit or oy + sym_h > limit:
        ox, oy = limit - sym_w, limit - sym_h  # bottom-right corner
    masters = []
    for arrow, symbol in zip(arrows, symbols):
        master = Image.new("RGBA", (BOX * MASTER, BOX * MASTER), (0, 0, 0, 0))
        composite(master, arrow, tx, ty)
        piece = symbol.crop((sx0, sy0, sx1, sy1))
        composite(master, piece, round(ox), round(oy))
        masters.append(master)
    return masters, arrow_hotspot


# --------------------------------------------------------------------------
# .cur / .ani writers
# --------------------------------------------------------------------------

def dib_entry(image: Image.Image) -> bytes:
    """32-bit BGRA DIB with AND mask, as stored inside .ico/.cur files."""
    width, height = image.size
    rgba = np.asarray(image.convert("RGBA"), dtype=np.uint8)
    bgra = rgba[:, :, [2, 1, 0, 3]][::-1]  # bottom-up rows
    header = struct.pack(
        "<IiiHHIIiiII", 40, width, height * 2, 1, 32, 0,
        width * height * 4, 0, 0, 0, 0,
    )
    transparent = (rgba[:, :, 3] == 0)[::-1]
    row_bytes = ((width + 31) // 32) * 4
    mask = bytearray()
    for row in transparent:
        bits = np.packbits(row.astype(np.uint8))
        mask += bits.tobytes() + b"\0" * (row_bytes - len(bits))
    return header + bgra.tobytes() + bytes(mask)


def cur_bytes(master: Image.Image, hotspot: tuple[float, float]) -> bytes:
    images = []
    for size in SIZES:
        scaled = master.resize((size, size), Image.Resampling.LANCZOS)
        hx = min(size - 1, max(0, round(hotspot[0] * size / BOX)))
        hy = min(size - 1, max(0, round(hotspot[1] * size / BOX)))
        images.append((size, hx, hy, dib_entry(scaled)))
    header = struct.pack("<HHH", 0, 2, len(images))
    offset = 6 + 16 * len(images)
    directory, payload = b"", b""
    for size, hx, hy, data in images:
        directory += struct.pack(
            "<BBBBHHII", size % 256, size % 256, 0, 0, hx, hy,
            len(data), offset + len(payload),
        )
        payload += data
    return header + directory + payload


def riff_chunk(tag: bytes, data: bytes) -> bytes:
    chunk = tag + struct.pack("<I", len(data)) + data
    return chunk + (b"\0" if len(data) % 2 else b"")


def ani_bytes(frames: list[bytes], jiffies: int, title: str,
              artist: str) -> bytes:
    anih = struct.pack("<9I", 36, len(frames), len(frames), 0, 0, 0, 0,
                       jiffies, 1)  # AF_ICON
    info = b"INFO" + riff_chunk(b"INAM", title.encode("ascii") + b"\0") + \
        riff_chunk(b"IART", artist.encode("ascii") + b"\0")
    fram = b"fram" + b"".join(riff_chunk(b"icon", f) for f in frames)
    body = b"ACON" + riff_chunk(b"LIST", info) + riff_chunk(b"anih", anih) + \
        riff_chunk(b"LIST", fram)
    return b"RIFF" + struct.pack("<I", len(body)) + body


# --------------------------------------------------------------------------
# Readers (validation)
# --------------------------------------------------------------------------

def parse_cur(data: bytes) -> list[dict]:
    reserved, kind, count = struct.unpack_from("<HHH", data, 0)
    assert reserved == 0 and kind == 2 and count == len(SIZES)
    entries = []
    for index in range(count):
        w, h, _, _, hx, hy, length, offset = struct.unpack_from(
            "<BBBBHHII", data, 6 + 16 * index)
        size = w or 256
        hdr = struct.unpack_from("<IiiHHI", data, offset)
        assert hdr[0] == 40 and hdr[1] == size and hdr[2] == 2 * size
        assert hdr[4] == 32 and offset + length <= len(data)
        pixels = np.frombuffer(data, np.uint8, size * size * 4, offset + 40)
        alpha = pixels.reshape(size, size, 4)[::-1, :, 3]
        entries.append({"size": size, "hotspot": (hx, hy), "alpha": alpha})
    return entries


def parse_ani(data: bytes) -> tuple[dict, list[bytes]]:
    assert data[:4] == b"RIFF" and data[8:12] == b"ACON"
    assert struct.unpack_from("<I", data, 4)[0] == len(data) - 8
    pos, anih, frames = 12, None, []
    while pos < len(data):
        tag = data[pos:pos + 4]
        size = struct.unpack_from("<I", data, pos + 4)[0]
        body = data[pos + 8:pos + 8 + size]
        if tag == b"anih":
            values = struct.unpack("<9I", body)
            anih = {"frames": values[1], "steps": values[2],
                    "rate": values[7], "flags": values[8]}
        elif tag == b"LIST" and body[:4] == b"fram":
            sub = 4
            while sub < len(body):
                stag = body[sub:sub + 4]
                ssize = struct.unpack_from("<I", body, sub + 4)[0]
                assert stag == b"icon"
                frames.append(body[sub + 8:sub + 8 + ssize])
                sub += 8 + ssize + (ssize % 2)
        pos += 8 + size + (size % 2)
    assert anih is not None
    return anih, frames


def validate_cur(data: bytes, label: str) -> None:
    entries = parse_cur(data)
    assert [e["size"] for e in entries] == list(SIZES), label
    base = entries[0]["hotspot"]
    for entry in entries:
        size, alpha = entry["size"], entry["alpha"]
        assert alpha.max() > 0, f"{label}@{size}: empty"
        edge = max(alpha[0].max(), alpha[-1].max(),
                   alpha[:, 0].max(), alpha[:, -1].max())
        assert edge < 24, f"{label}@{size}: touches box edge ({edge})"
        hx, hy = entry["hotspot"]
        assert abs(hx - base[0] * size / BOX) <= 1, f"{label}: hotspot drift"
        assert abs(hy - base[1] * size / BOX) <= 1, f"{label}: hotspot drift"
    # Independent decode with Pillow (largest image).
    with Image.open(io.BytesIO(data)) as img:
        assert img.format == "CUR" and img.size == (SIZES[-1], SIZES[-1]), label


# --------------------------------------------------------------------------
# install.inf
# --------------------------------------------------------------------------

def inf_text(scheme: str) -> str:
    files = sorted({key for _, _, key in SCHEME_ORDER})
    ext = {key: (".ani" if key in ("working", "busy") else ".cur")
           for key in files}
    paths = ",".join(f"%10%\\%CUR_DIR%\\%{key}%" for _, _, key in SCHEME_ORDER)
    lines = [
        f"; {scheme} - Windows cursor scheme",
        "; Right-click this file and choose Install (Windows 11: Show more",
        "; options > Install). Then open Mouse settings > Additional mouse",
        "; settings > Pointers, pick the scheme and click Apply.",
        ";",
        "; This installer only copies the cursor files to",
        "; C:\\Windows\\Cursors\\<scheme> and registers the scheme for the",
        "; current user. It changes nothing else.",
        "",
        "[Version]",
        'signature="$CHICAGO$"',
        "",
        "[DefaultInstall]",
        "CopyFiles = Scheme.Cur",
        "AddReg    = Scheme.Reg",
        "",
        "[DestinationDirs]",
        'Scheme.Cur = 10,"%CUR_DIR%"',
        "",
        "[Scheme.Reg]",
        f'HKCU,"Control Panel\\Cursors\\Schemes","%SCHEME_NAME%",,"{paths}"',
        "",
        "[Scheme.Cur]",
        *[f"{key}{ext[key]}" for key in files],
        "",
        "[Strings]",
        f'CUR_DIR     = "Cursors\\{scheme}"',
        f'SCHEME_NAME = "{scheme}"',
        *[f'{key:<11} = "{key}{ext[key]}"' for key in files],
        "",
    ]
    text = "\r\n".join(lines)
    text.encode("ascii")  # INF must stay plain ASCII
    return text


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------

def build_variant(stem: str, scheme: str) -> dict:
    cape = load_cape(stem)
    factor = variant_factor(cape)
    out_dir = WINDOWS_ROOT / stem
    out_dir.mkdir(parents=True, exist_ok=True)
    arrow_entry = cape["Cursors"]["com.apple.coregraphics.Arrow"]
    summary = {"factor": factor, "files": {}}
    for key, (ident, kind) in ROLES.items():
        entry = cape["Cursors"][ident]
        if kind == "status":
            masters, hotspot = place_status(entry, arrow_entry, factor)
        else:
            masters, hotspot, _ = place_regular(entry, factor)
        animated = int(entry["FrameCount"]) > 1
        if animated:
            frames = [cur_bytes(m, hotspot) for m in masters]
            for index, frame in enumerate(frames):
                validate_cur(frame, f"{stem}/{key}#{index}")
            jiffies = max(1, round(float(entry["FrameDuration"]) * 60))
            data = ani_bytes(frames, jiffies, scheme, "Mono Round Compact")
            anih, parsed = parse_ani(data)
            assert anih["frames"] == len(masters) == len(parsed)
            assert anih["flags"] == 1 and parsed == frames
            path = out_dir / f"{key}.ani"
        else:
            data = cur_bytes(masters[0], hotspot)
            validate_cur(data, f"{stem}/{key}")
            path = out_dir / f"{key}.cur"
        path.write_bytes(data)
        summary["files"][path.name] = (len(masters), hotspot)
    (out_dir / "install.inf").write_bytes(inf_text(scheme).encode("ascii"))
    # Every file referenced by the INF must exist.
    for _, _, key in SCHEME_ORDER:
        assert any((out_dir / f"{key}{e}").exists() for e in (".cur", ".ani"))
    return summary


def main() -> None:
    for stem, scheme in VARIANTS:
        summary = build_variant(stem, scheme)
        size = sum(p.stat().st_size for p in (WINDOWS_ROOT / stem).iterdir())
        print(f"{scheme:32} scale {summary['factor']:.3f}  "
              f"{len(summary['files'])} cursors  {size / 1e6:.1f} MB")
    print("Windows cursor schemes built and validated.")


if __name__ == "__main__":
    main()
