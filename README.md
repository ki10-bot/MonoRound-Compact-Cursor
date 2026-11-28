<p align="center">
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
