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
  <a href="theme/MonoRound-Compact-Light.cape"><strong>Download the light cape</strong></a>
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

## Light variant

The standard theme uses a black fill with a white outline. The light variant
inverts the colors — white fill with a black outline — for light desktops and
light app windows. Geometry, hotspots, animations and HiDPI representations
are identical; only the fill and outline colors are swapped.

<p align="center">
  <img src="assets/previews/dark-vs-light.png" alt="Dark and light arrow comparison" width="900">
</p>

<p align="center">
  <img src="assets/previews/all-cursors-lightcape-split.png" alt="All light-variant cursors on light and dark backgrounds" width="100%">
</p>

<p align="center">
  <a href="theme/MonoRound-Compact-Light.cape"><strong>Download MonoRound-Compact-Light.cape</strong></a>
  ·
  <a href="assets/previews/individual-light/arrow.png">Individual light previews</a>
</p>

## Status cursors

<p align="center">
  <img src="assets/previews/animations/status-cursors-v2.gif" alt="Animated wait, busy and not-allowed cursors" width="900">
</p>

`wait` and `busybutclickable` use the same open-ring animation. The busy and
not-allowed symbols sit beside an undistorted pointer, with clear spacing.

| Wait | Busy but clickable |
|---|---|
| <img src="assets/previews/animations/wait-v2.gif" width="420" alt="Wait animation"> | <img src="assets/previews/animations/busybutclickable-v2.gif" width="420" alt="Busy animation"> |

## Size and shape

<p align="center">
  <img src="assets/previews/size-comparison.png" alt="Optical cursor size comparison" width="100%">
</p>

- Compact scale close to the classic 17×23 pt macOS pointer
- Hand silhouettes normalized to the pointer's optical size
- Circular outline expansion for genuinely smooth corners
- One-point outline with no shadows or gradients (white on the dark theme,
  black on the light variant)
- Transparent representations at 1×, 2×, 5× and 10×

## Complete gallery

The [complete cursor gallery](docs/CURSORS.md) contains an individual light/dark
preview, visible dimensions, frame count and Mousecape identifiers for every role.

Animated hand sequences are displayed at their native GitHub size to avoid
browser resampling:

<p align="center">
  <strong>Counting up</strong><br>
  <img src="assets/previews/animations/countinguphand-v2.gif" width="420" alt="Counting up animation">
</p>
<p align="center">
  <strong>Counting down</strong><br>
  <img src="assets/previews/animations/countingdownhand-v2.gif" width="420" alt="Counting down animation">
</p>
<p align="center">
  <strong>Counting up and down</strong><br>
  <img src="assets/previews/animations/countingupandownhand-v2.gif" width="420" alt="Counting up and down animation">
</p>

## Installation

1. Install [Mousecape](https://github.com/alexzielenski/Mousecape).
2. Download and open [`MonoRound-Compact.cape`](theme/MonoRound-Compact.cape)
   (dark theme) or [`MonoRound-Compact-Light.cape`](theme/MonoRound-Compact-Light.cape)
   (light variant).
3. Select **Mono Round Compact** or **Mono Round Compact Light** in Mousecape.
4. Press <kbd>⌘</kbd> + <kbd>Return</kbd> or choose **Apply**.

To restore the default cursor, choose **Capes → Reset Cursors** in Mousecape.
More details are available in [docs/INSTALL.md](docs/INSTALL.md).

## Included

- 42 distinct cursor artworks mapped to 47 Mousecape identifiers
- Arrow, I-beam, hands, move, resize, copy, alias, contextual menu, screenshots,
  zoom, help, cell, poof and status cursors
- Animated wait, busy and counting-hand cursors
- Ready-to-import `.cape` files: dark theme and light variant
- Light, dark, individual and animated preview assets for both variants

## Credits and legal

The custom arrow is based on the supplied reference artwork. Several cursor
geometries are flattened and restyled from vector resources in the macOS cursor
reference project. Apple artwork is not covered by the MIT license. This project
is not affiliated with or endorsed by Apple. See [LEGAL.md](LEGAL.md).

The original documentation and presentation files are available under the
[MIT License](LICENSE).
