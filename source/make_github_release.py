#!/usr/bin/env python3
"""Create a polished, upload-ready GitHub repository for Mono Round Compact."""

from __future__ import annotations

import html
import shutil
import zipfile
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

import build_theme as theme


ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
GITHUB_PARENT = ROOT / "github"
REPO = GITHUB_PARENT / "MonoRound-Compact"
REPO_ZIP = ROOT / "dist" / "MonoRound-Compact-GitHub.zip"
HERO_BACKGROUND = ROOT / "assets" / "github-hero-background.png"
SPECS = theme.build_specs()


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


@lru_cache(maxsize=None)
def rendered_frames(name: str, scale: int) -> tuple[Image.Image, ...]:
    return tuple(theme.render_frames(SPECS[name], scale))


def crop_alpha(image: Image.Image, margin=0) -> Image.Image:
    bounds = image.getchannel("A").getbbox()
    if not bounds:
        return image
    x0, y0, x1, y1 = bounds
    return image.crop(
        (
            max(0, x0 - margin),
            max(0, y0 - margin),
            min(image.width, x1 + margin),
            min(image.height, y1 + margin),
        )
    )


def paste_center(base: Image.Image, cursor: Image.Image, center):
    x = round(center[0] - cursor.width / 2)
    y = round(center[1] - cursor.height / 2)
    base.paste(cursor, (x, y), cursor)


def cover(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    ratio = max(size[0] / image.width, size[1] / image.height)
    resized = image.resize(
        (round(image.width * ratio), round(image.height * ratio)),
        Image.Resampling.LANCZOS,
    )
    x = (resized.width - size[0]) // 2
    y = (resized.height - size[1]) // 2
    return resized.crop((x, y, x + size[0], y + size[1]))


def hero_base(size: tuple[int, int]) -> Image.Image:
    if HERO_BACKGROUND.exists():
        background = Image.open(HERO_BACKGROUND).convert("RGB")
        background = cover(background, size)
        background = ImageEnhance.Contrast(background).enhance(0.92)
        return background.filter(ImageFilter.GaussianBlur(0.7))
    image = Image.new("RGB", size, "#f3f0eb")
    draw = ImageDraw.Draw(image)
    for x in range(size[0]):
        value = x / max(1, size[0] - 1)
        shade = round(246 * (1 - value) + 28 * value)
        draw.line((x, 0, x, size[1]), fill=(shade, shade, shade))
    return image


def make_hero(path: Path, size=(1800, 600)):
    image = hero_base(size)
    overlay = Image.new("RGBA", size, (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)
    odraw.rounded_rectangle(
        (70, 60, 970, size[1] - 60),
        radius=42,
        fill=(255, 255, 255, 212),
        outline=(255, 255, 255, 230),
        width=2,
    )
    image = Image.alpha_composite(image.convert("RGBA"), overlay)
    draw = ImageDraw.Draw(image)
    draw.text((125, 125), "Mono Round", fill="#111111", font=font(78, True))
    draw.text((125, 215), "Compact", fill="#111111", font=font(78, True))
    draw.text(
        (130, 332),
        "A complete black-and-white Mousecape theme",
        fill="#333333",
        font=font(28),
    )
    draw.text(
        (130, 378),
        "42 smooth artworks · 47 macOS cursor roles · HiDPI",
        fill="#555555",
        font=font(22),
    )

    names = ["arrow", "pointinghand", "wait", "move", "zoomin"]
    centers = [(1110, 205), (1325, 185), (1520, 195), (1205, 420), (1460, 420)]
    for name, center in zip(names, centers):
        cursor = crop_alpha(rendered_frames(name, 9)[0], margin=8)
        paste_center(image, cursor, center)
    image.convert("RGB").save(path, "PNG", optimize=True)


def make_social_preview(path: Path):
    image = hero_base((1280, 640)).convert("RGBA")
    shade = Image.new("RGBA", image.size, (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shade)
    sdraw.rounded_rectangle(
        (55, 55, 760, 585), radius=44, fill=(255, 255, 255, 218)
    )
    image = Image.alpha_composite(image, shade)
    draw = ImageDraw.Draw(image)
    draw.text((105, 135), "Mono Round", fill="#111111", font=font(68, True))
    draw.text((105, 218), "Compact", fill="#111111", font=font(68, True))
    draw.text(
        (108, 330),
        "A compact Mousecape cursor theme",
        fill="#333333",
        font=font(27),
    )
    draw.text(
        (108, 380),
        "42 artworks  ·  47 roles  ·  HiDPI",
        fill="#555555",
        font=font(22),
    )
    for name, center in zip(
        ["arrow", "pointinghand", "wait", "move"],
        [(860, 185), (1060, 190), (860, 435), (1075, 430)],
    ):
        cursor = crop_alpha(rendered_frames(name, 9)[0], margin=8)
        paste_center(image, cursor, center)
    image.convert("RGB").save(path, "PNG", optimize=True)


def gallery_card(
    draw: ImageDraw.ImageDraw,
    bounds,
    mode: str,
):
    x0, y0, x1, y1 = bounds
    draw.rounded_rectangle(
        bounds, radius=16, fill="#ffffff", outline="#d9d9d6", width=1
    )
    inner = (x0 + 10, y0 + 10, x1 - 10, y1 - 40)
    ix0, iy0, ix1, iy1 = inner
    if mode == "light":
        draw.rounded_rectangle(inner, radius=10, fill="#f0efec")
    elif mode == "dark":
        draw.rounded_rectangle(inner, radius=10, fill="#242424")
    else:
        midpoint = round((ix0 + ix1) / 2)
        draw.rounded_rectangle(inner, radius=10, fill="#f0efec")
        draw.rounded_rectangle(
            (midpoint, iy0, ix1, iy1), radius=10, fill="#242424"
        )
        draw.rectangle((midpoint, iy0, ix1 - 10, iy1), fill="#242424")
    return inner


def make_gallery(path: Path, mode: str):
    columns = 6
    card_w, card_h = 210, 178
    margin, header = 28, 100
    rows = (len(SPECS) + columns - 1) // columns
    image = Image.new(
        "RGB",
        (margin * 2 + columns * card_w, header + margin + rows * card_h),
        "#f7f7f5",
    )
    draw = ImageDraw.Draw(image)
    title = {
        "light": "Complete cursor set · Light",
        "dark": "Complete cursor set · Dark",
        "split": "Complete cursor set · Light / Dark",
    }[mode]
    draw.text((margin, 22), title, fill="#111111", font=font(30, True))
    draw.text(
        (margin, 64),
        "Every cursor uses the same fixed 4× preview scale.",
        fill="#666666",
        font=font(15),
    )

    for index, (name, spec) in enumerate(SPECS.items()):
        column, row = index % columns, index // columns
        x = margin + column * card_w
        y = header + row * card_h
        card = (x + 5, y + 5, x + card_w - 5, y + card_h - 8)
        inner = gallery_card(draw, card, mode)
        cursor = crop_alpha(rendered_frames(name, 4)[0], margin=3)
        paste_center(
            image,
            cursor,
            ((inner[0] + inner[2]) / 2, (inner[1] + inner[3]) / 2),
        )
        text_bounds = draw.textbbox((0, 0), name, font=font(12))
        draw.text(
            (
                x + card_w / 2 - (text_bounds[2] - text_bounds[0]) / 2,
                y + card_h - 34,
            ),
            name,
            fill="#222222",
            font=font(12),
        )
    image.save(path, "PNG", optimize=True)


def make_individual_preview(path: Path, name: str):
    spec = SPECS[name]
    image = Image.new("RGB", (900, 470), "#f7f7f5")
    draw = ImageDraw.Draw(image)
    draw.text((40, 28), name, fill="#111111", font=font(30, True))
    visible = theme.visible_bounds_points(spec)
    draw.text(
        (40, 72),
        f"{visible[0]} × {visible[1]} visible pt  ·  "
        f"{spec.frames} frame{'s' if spec.frames != 1 else ''}",
        fill="#666666",
        font=font(15),
    )
    area = (35, 115, 865, 430)
    midpoint = (area[0] + area[2]) // 2
    draw.rounded_rectangle(area, radius=22, fill="#f0efec")
    draw.rounded_rectangle(
        (midpoint, area[1], area[2], area[3]),
        radius=22,
        fill="#242424",
    )
    draw.rectangle(
        (midpoint, area[1], area[2] - 22, area[3]), fill="#242424"
    )
    draw.text((55, 135), "LIGHT", fill="#70706c", font=font(12, True))
    draw.text((midpoint + 20, 135), "DARK", fill="#bdbdb8", font=font(12, True))
    cursor = crop_alpha(rendered_frames(name, 8)[0], margin=6)
    paste_center(image, cursor, ((area[0] + midpoint) / 2, 285))
    paste_center(image, cursor, ((midpoint + area[2]) / 2, 285))
    image.save(path, "PNG", optimize=True)


def animation_frame(name: str, frame_index: int, scale=8) -> Image.Image:
    spec = SPECS[name]
    frames = rendered_frames(name, scale)
    cursor = crop_alpha(frames[frame_index % len(frames)], margin=5)
    image = Image.new("RGB", (720, 330), "#f7f7f5")
    draw = ImageDraw.Draw(image)
    draw.text((28, 20), name, fill="#111111", font=font(25, True))
    area = (25, 65, 695, 305)
    midpoint = (area[0] + area[2]) // 2
    draw.rounded_rectangle(area, radius=20, fill="#f0efec")
    draw.rounded_rectangle(
        (midpoint, area[1], area[2], area[3]),
        radius=20,
        fill="#242424",
    )
    draw.rectangle(
        (midpoint, area[1], area[2] - 20, area[3]), fill="#242424"
    )
    paste_center(image, cursor, ((area[0] + midpoint) / 2, 190))
    paste_center(image, cursor, ((midpoint + area[2]) / 2, 190))
    return image


def make_animation(path: Path, name: str):
    spec = SPECS[name]
    frames = [animation_frame(name, index) for index in range(spec.frames)]
    duration = max(55, round(spec.duration * 1000))
    frames[0].save(
        path,
        "GIF",
        save_all=True,
        append_images=frames[1:],
        duration=duration,
        loop=0,
        optimize=True,
    )


def make_status_animation(path: Path):
    names = ["wait", "busybutclickable", "notallowed"]
    cards = [(25, 75, 355, 345), (385, 75, 715, 345), (745, 75, 1075, 345)]
    output_frames = []
    total_frames = SPECS["wait"].frames
    for index in range(total_frames):
        image = Image.new("RGB", (1100, 375), "#f7f7f5")
        draw = ImageDraw.Draw(image)
        draw.text(
            (25, 20),
            "Status cursors · shared visual language",
            fill="#111111",
            font=font(26, True),
        )
        for name, area in zip(names, cards):
            x0, y0, x1, y1 = area
            midpoint = (x0 + x1) // 2
            draw.rounded_rectangle(area, radius=18, fill="#f0efec")
            draw.rounded_rectangle(
                (midpoint, y0, x1, y1), radius=18, fill="#242424"
            )
            draw.rectangle((midpoint, y0, x1 - 18, y1), fill="#242424")
            draw.text((x0 + 15, y0 + 14), name, fill="#777777", font=font(12, True))
            spec = SPECS[name]
            frames = rendered_frames(name, 7)
            cursor = crop_alpha(frames[index % spec.frames], margin=4)
            paste_center(image, cursor, ((x0 + midpoint) / 2, 220))
            paste_center(image, cursor, ((midpoint + x1) / 2, 220))
        output_frames.append(image)
    output_frames[0].save(
        path,
        "GIF",
        save_all=True,
        append_images=output_frames[1:],
        duration=65,
        loop=0,
        optimize=True,
    )


def make_size_comparison(path: Path):
    names = ["arrow", "pointinghand", "openhand", "closedhand", "wait"]
    image = Image.new("RGB", (1250, 420), "#f7f7f5")
    draw = ImageDraw.Draw(image)
    draw.text(
        (35, 25),
        "Optical size comparison · fixed 9× scale",
        fill="#111111",
        font=font(28, True),
    )
    area = (30, 85, 1220, 385)
    midpoint = (area[0] + area[2]) // 2
    draw.rounded_rectangle(area, radius=24, fill="#f0efec")
    draw.rounded_rectangle(
        (midpoint, area[1], area[2], area[3]),
        radius=24,
        fill="#242424",
    )
    draw.rectangle(
        (midpoint, area[1], area[2] - 24, area[3]), fill="#242424"
    )
    centers = [130, 365, 600, 835, 1070]
    for name, center_x in zip(names, centers):
        cursor = crop_alpha(rendered_frames(name, 9)[0], margin=5)
        paste_center(image, cursor, (center_x, 225))
        bounds = draw.textbbox((0, 0), name, font=font(13, True))
        color = "#555555" if center_x < midpoint else "#d0d0cc"
        draw.text(
            (center_x - (bounds[2] - bounds[0]) / 2, 345),
            name,
            fill=color,
            font=font(13, True),
        )
    image.save(path, "PNG", optimize=True)


def markdown_gallery() -> str:
    rows = []
    for name, spec in SPECS.items():
        visible = theme.visible_bounds_points(spec)
        frame_text = str(spec.frames)
        ids = "<br>".join(f"`{html.escape(value)}`" for value in theme.CAPE_IDS[name])
        rows.append(
            f"## `{name}`\n\n"
            f"<p align=\"center\"><img src=\"../assets/previews/individual/{name}.png\" "
            f"width=\"720\" alt=\"{name} cursor preview\"></p>\n\n"
            f"| Visible size | Frames | Mousecape identifier(s) |\n"
            f"|---:|---:|---|\n"
            f"| {visible[0]} × {visible[1]} pt | {frame_text} | {ids} |\n"
        )
    return (
        "# Complete cursor gallery\n\n"
        "Every image below shows the real rendered cursor at one fixed scale "
        "on both light and dark backgrounds. No cursor is individually enlarged.\n\n"
        + "\n".join(rows)
    )


def readme_text() -> str:
    return """<p align="center">
  <img src="assets/previews/hero.png" alt="Mono Round Compact" width="100%">
</p>

<h1 align="center">Mono Round Compact</h1>

<p align="center">
  A compact black-and-white Mousecape cursor theme for macOS.<br>
  42 smooth cursor artworks, 47 system roles, synchronized animations and HiDPI assets.
</p>

<p align="center">
  <a href="theme/MonoRound-Compact.cape"><strong>Download the cape</strong></a>
  ·
  <a href="dist/MonoRound-Compact-Mousecape.zip"><strong>Download the complete package</strong></a>
  ·
  <a href="README.de.md">Deutsch</a>
</p>

## Preview

<p align="center">
  <img src="assets/previews/all-cursors-split.png" alt="All cursors on light and dark backgrounds" width="100%">
</p>

All cursors above use the same fixed 4× preview scale, so their relative sizes are honest.

| Light | Dark |
|---|---|
| [![Light preview](assets/previews/all-cursors-light.png)](assets/previews/all-cursors-light.png) | [![Dark preview](assets/previews/all-cursors-dark.png)](assets/previews/all-cursors-dark.png) |

## Status cursors

<p align="center">
  <img src="assets/previews/animations/status-cursors.gif" alt="Animated wait, busy and not-allowed cursors" width="900">
</p>

`wait` and `busybutclickable` use the same open-ring animation. The busy and
not-allowed symbols sit beside an undistorted pointer, with clear spacing.

| Wait | Busy but clickable |
|---|---|
| ![Wait animation](assets/previews/animations/wait.gif) | ![Busy animation](assets/previews/animations/busybutclickable.gif) |

## Size and shape

<p align="center">
  <img src="assets/previews/size-comparison.png" alt="Optical cursor size comparison" width="100%">
</p>

- Compact scale close to the classic 17×23 pt macOS pointer
- Hand silhouettes normalized to the pointer's optical size
- Circular outline expansion for genuinely smooth corners
- One-point white outline with no shadows or gradients
- Transparent representations at 1×, 2×, 5× and 10×

## Complete gallery

The [complete cursor gallery](docs/CURSORS.md) contains an individual light/dark
preview, visible dimensions, frame count and Mousecape identifiers for every role.

Animated hand sequences:

| Counting up | Counting down | Counting up and down |
|---|---|---|
| ![Counting up](assets/previews/animations/countinguphand.gif) | ![Counting down](assets/previews/animations/countingdownhand.gif) | ![Counting up and down](assets/previews/animations/countingupandownhand.gif) |

## Installation

1. Install [Mousecape](https://github.com/alexzielenski/Mousecape).
2. Download and open [`MonoRound-Compact.cape`](theme/MonoRound-Compact.cape).
3. Select **Mono Round Compact** in Mousecape.
4. Press <kbd>⌘</kbd> + <kbd>Return</kbd> or choose **Apply**.

To restore the default cursor, choose **Capes → Reset Cursors** in Mousecape.
More details are available in [docs/INSTALL.md](docs/INSTALL.md).

## Included

- 42 distinct cursor artworks mapped to 47 Mousecape identifiers
- Arrow, I-beam, hands, move, resize, copy, alias, contextual menu, screenshots,
  zoom, help, cell, poof and status cursors
- Animated wait, busy and counting-hand cursors
- Source builder and vector inputs
- Ready-to-import `.cape` and release ZIP

## Build from source

```bash
cd source
python3 -m pip install -r requirements.txt
python3 build_theme.py
```

Generated files are written to `source/dist/`.

To regenerate the complete GitHub presentation after building:

```bash
python3 make_github_release.py
```

## Credits and legal

The custom arrow is based on the supplied reference artwork. Several cursor
geometries are flattened and restyled from vector resources in the macOS cursor
reference project. Apple artwork is not covered by the MIT license. This project
is not affiliated with or endorsed by Apple. See [LEGAL.md](LEGAL.md).

The builder code is available under the [MIT License](LICENSE).
"""


def german_readme_text() -> str:
    return """<p align="center">
  <img src="assets/previews/hero.png" alt="Mono Round Compact" width="100%">
</p>

# Mono Round Compact

Ein kompaktes Schwarz-Weiß-Cursor-Theme für Mousecape mit 42 Grafiken,
47 macOS-Rollen, synchronisierten Animationen und HiDPI-Darstellungen.

**[Cape herunterladen](theme/MonoRound-Compact.cape)** ·
**[Komplettpaket herunterladen](dist/MonoRound-Compact-Mousecape.zip)** ·
**[English README](README.md)**

## Vorschau

![Alle Cursor auf hellem und dunklem Hintergrund](assets/previews/all-cursors-split.png)

Alle Cursor werden im exakt gleichen 4×-Maßstab gezeigt. Dadurch bleiben ihre
relativen Größen ehrlich vergleichbar.

## Statuscursor

![Animierte Statuscursor](assets/previews/animations/status-cursors.gif)

`wait` und `busybutclickable` verwenden denselben offenen Ladering.
Bei „Beschäftigt“ und „Nicht verfügbar“ steht das Symbol mit sichtbarem Abstand
neben dem unverzerrten Pfeil.

## Installation

1. [Mousecape](https://github.com/alexzielenski/Mousecape) installieren.
2. [`MonoRound-Compact.cape`](theme/MonoRound-Compact.cape) öffnen.
3. **Mono Round Compact** auswählen.
4. Mit <kbd>⌘</kbd> + <kbd>Return</kbd> beziehungsweise **Apply** aktivieren.

Über **Capes → Reset Cursors** lässt sich der macOS-Standard wiederherstellen.

## Mehr

- [Vollständige Einzelgalerie](docs/CURSORS.md)
- [Ausführliche Installation](docs/INSTALL.md)
- [Änderungsverlauf](CHANGELOG.md)
- [Rechtliche Hinweise](LEGAL.md)

Die Builder-Skripte stehen unter der MIT-Lizenz. Apple-Artwork ist davon
ausgenommen; das Projekt ist weder mit Apple verbunden noch von Apple unterstützt.
"""


def install_text() -> str:
    return """# Installation

## Mousecape

1. Download and install [Mousecape](https://github.com/alexzielenski/Mousecape).
2. Download `theme/MonoRound-Compact.cape`.
3. Double-click the file or import it with **File → Import Cape…**.
4. Select **Mono Round Compact** and press **⌘↩**.
5. Optionally install Mousecape's helper so the theme is reapplied after login.

To undo the theme, use **Capes → Reset Cursors**.

## Deutsch

1. [Mousecape](https://github.com/alexzielenski/Mousecape) installieren.
2. `theme/MonoRound-Compact.cape` herunterladen.
3. Die Datei öffnen oder über **File → Import Cape…** importieren.
4. **Mono Round Compact** auswählen und **⌘↩** drücken.

Zum Zurücksetzen **Capes → Reset Cursors** wählen.
"""


def legal_text() -> str:
    return """# Legal notice

The builder scripts and original project documentation are released under the
MIT License in this repository.

The supplied reference pointer and cursor artwork derived from macOS vector
resources are not covered by that license. Apple retains all rights to its
artwork and trademarks. This repository is an independent customization project
and is not affiliated with, sponsored by or endorsed by Apple Inc.

Before redistributing the theme, review the laws and platform terms applicable
to your location and use case.
"""


def license_text() -> str:
    return """MIT License

Copyright (c) 2026 Mono Round Compact contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""


def write_text_files():
    (REPO / "README.md").write_text(readme_text(), encoding="utf-8")
    (REPO / "README.de.md").write_text(german_readme_text(), encoding="utf-8")
    (REPO / "docs" / "CURSORS.md").write_text(
        markdown_gallery(), encoding="utf-8"
    )
    (REPO / "docs" / "INSTALL.md").write_text(
        install_text(), encoding="utf-8"
    )
    (REPO / "LEGAL.md").write_text(legal_text(), encoding="utf-8")
    (REPO / "LICENSE").write_text(license_text(), encoding="utf-8")
    (REPO / "CHANGELOG.md").write_text(
        """# Changelog

## 1.0.0

- Initial public release
- 42 cursor artworks mapped to 47 Mousecape identifiers
- Compact sizing and normalized hand silhouettes
- Matching open-ring wait and busy animations
- Separated busy and not-allowed status symbols
- Light, dark, individual and animated preview assets
""",
        encoding="utf-8",
    )
    (REPO / "REPOSITORY_METADATA.md").write_text(
        """# Suggested GitHub metadata

**Description**

> A compact black-and-white Mousecape cursor theme for macOS with 42 smooth artworks, 47 system roles, HiDPI assets and synchronized animations.

**Topics**

`macos` `mousecape` `cursor-theme` `cursors` `black-and-white` `hidpi` `macos-customization`

**First release title**

`Mono Round Compact v1.0.0`

**Release files**

- `MonoRound-Compact.cape`
- `MonoRound-Compact-Mousecape.zip`

For the GitHub social preview, upload `assets/social-preview.png` in the
repository settings.
""",
        encoding="utf-8",
    )
    (REPO / ".gitignore").write_text(
        ".DS_Store\n.venv/\n__pycache__/\n*.pyc\n", encoding="utf-8"
    )
    (REPO / ".gitattributes").write_text(
        "*.cape binary\n*.pdf binary\n*.png binary\n*.gif binary\n",
        encoding="utf-8",
    )


def copy_release_files():
    shutil.copy2(DIST / theme.THEME_FILE, REPO / "theme" / theme.THEME_FILE)
    shutil.copy2(
        DIST / "MonoRound-Compact-Mousecape.zip",
        REPO / "dist" / "MonoRound-Compact-Mousecape.zip",
    )
    shutil.copy2(ROOT / "build_theme.py", REPO / "source" / "build_theme.py")
    shutil.copy2(
        ROOT / "make_github_release.py",
        REPO / "source" / "make_github_release.py",
    )
    shutil.copy2(ROOT / "requirements.txt", REPO / "source" / "requirements.txt")
    shutil.copy2(
        theme.REFERENCE,
        REPO / "source" / "assets" / "reference-pointer.png",
    )
    shutil.copy2(
        HERO_BACKGROUND,
        REPO / "source" / "assets" / "github-hero-background.png",
    )
    for path in theme.source_files(SPECS):
        destination = REPO / "source" / "vector-sources" / path.relative_to(
            theme.VECTOR_ROOT
        )
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, destination)


def create_repo():
    shutil.rmtree(REPO, ignore_errors=True)
    for path in (
        REPO / "assets" / "previews" / "individual",
        REPO / "assets" / "previews" / "animations",
        REPO / "docs",
        REPO / "theme",
        REPO / "dist",
        REPO / "source" / "assets",
    ):
        path.mkdir(parents=True, exist_ok=True)

    previews = REPO / "assets" / "previews"
    make_hero(previews / "hero.png")
    make_social_preview(REPO / "assets" / "social-preview.png")
    make_gallery(previews / "all-cursors-light.png", "light")
    make_gallery(previews / "all-cursors-dark.png", "dark")
    make_gallery(previews / "all-cursors-split.png", "split")
    make_size_comparison(previews / "size-comparison.png")

    for name in SPECS:
        make_individual_preview(
            previews / "individual" / f"{name}.png", name
        )
    for name, spec in SPECS.items():
        if spec.frames > 1:
            make_animation(
                previews / "animations" / f"{name}.gif", name
            )
    make_status_animation(previews / "animations" / "status-cursors.gif")

    write_text_files()
    copy_release_files()

    if REPO_ZIP.exists():
        REPO_ZIP.unlink()
    with zipfile.ZipFile(
        REPO_ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=9
    ) as archive:
        for path in sorted(REPO.rglob("*")):
            if path.is_file():
                archive.write(
                    path,
                    Path(REPO.name) / path.relative_to(REPO),
                )

    print(REPO)
    print(REPO_ZIP)


if __name__ == "__main__":
    create_repo()
