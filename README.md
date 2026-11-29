<p align="center">
  <img src="assets/previews/hero.png" alt="Mono Round Compact" width="100%">
</p>

<h1 align="center">Mono Round Compact</h1>

<p align="center">
  A compact black-and-white cursor theme for <strong>macOS</strong> and <strong>Windows</strong>.<br>
  42 smooth cursor artworks, 47 macOS roles, all 17 Windows roles, synchronized animations and HiDPI assets.<br>
  Dark and light, each in Small, Medium and Large.
</p>

<p align="center">
  <a href="#macos--mousecape"><strong>Install on macOS</strong></a>
  ·
  <a href="#windows"><strong>Install on Windows</strong></a>
  ·
  <a href="#downloads">All downloads</a>
  ·
  <a href="docs/CURSORS.md">Cursor gallery</a>
</p>

## Preview

<p align="center">
  <img src="assets/previews/all-cursors-split.png" alt="All cursors on light and dark backgrounds" width="100%">
</p>

All cursors above use the same fixed 4× preview scale, so their relative sizes are honest.
Every preview has a transparent background, so it blends into GitHub's light and dark themes.

| Light background | Dark background |
|---|---|
| [![Light preview](assets/previews/all-cursors-light.png)](assets/previews/all-cursors-light.png) | [![Dark preview](assets/previews/all-cursors-dark.png)](assets/previews/all-cursors-dark.png) |

## Dark and light

The standard theme uses a black fill with a white outline. The light variant
inverts the colors (white fill, black outline) for light desktops and light
app windows. Geometry, hotspots, animations and HiDPI representations are
identical; only the fill and outline colors are swapped.

<p align="center">
  <img src="assets/previews/readme/dark-vs-light.png" alt="Dark and light variants compared" width="100%">
</p>

<p align="center">
  <img src="assets/previews/all-cursors-lightcape-split.png" alt="All light-variant cursors on light and dark backgrounds" width="100%">
</p>

## Sizes

Every color comes in three sizes: **Small** (0.75×), **Medium** (1×, the
original compact scale) and **Large** (1.5×). Artwork, hotspots and
animations are scaled proportionally; nothing else changes.

<p align="center">
  <img src="assets/previews/readme/size-variants.png" alt="Small, medium and large in dark and light" width="100%">
</p>

Full grids: [dark small](assets/previews/all-cursors-dark-small-split.png) ·
[dark large](assets/previews/all-cursors-dark-large-split.png) ·
[light small](assets/previews/all-cursors-light-small-split.png) ·
[light large](assets/previews/all-cursors-light-large-split.png)

## Status cursors

<p align="center">
  <img src="assets/previews/readme/status-cursors.png" alt="Animated wait, busy and not-allowed cursors" width="100%">
</p>

`wait` and `busybutclickable` share the same open-ring animation. The busy and
not-allowed symbols sit beside an undistorted pointer, with clear spacing.

## Size and shape

<p align="center">
  <img src="assets/previews/size-comparison.png" alt="Optical cursor size comparison" width="100%">
</p>

- Compact scale close to the classic 17×23 pt macOS pointer
- Hand silhouettes normalized to the pointer's optical size
- Circular outline expansion for genuinely smooth corners
- One-point outline with no shadows or gradients (white on the dark theme,
  black on the light variant)
- Transparent representations at 1×, 2×, 5× and 10× on macOS; 32, 48, 64, 96
  and 128 px images in every Windows cursor

## Animated hands

<p align="center">
  <img src="assets/previews/readme/counting-hands.png" alt="Counting up, counting down and counting up and down animations" width="100%">
</p>

The [complete cursor gallery](docs/CURSORS.md) has an individual light/dark
preview, the visible dimensions, frame count and Mousecape identifiers for
every role.

## Downloads

| Color | Size | macOS (Mousecape) | Windows scheme |
|---|---|---|---|
| Dark | Small · 0.75× | [`MonoRound-Compact-Small.cape`](theme/MonoRound-Compact-Small.cape) | [`MonoRound-Compact-Small/`](windows/MonoRound-Compact-Small/) |
| Dark | Medium · 1× | [`MonoRound-Compact.cape`](theme/MonoRound-Compact.cape) | [`MonoRound-Compact/`](windows/MonoRound-Compact/) |
| Dark | Large · 1.5× | [`MonoRound-Compact-Large.cape`](theme/MonoRound-Compact-Large.cape) | [`MonoRound-Compact-Large/`](windows/MonoRound-Compact-Large/) |
| Light | Small · 0.75× | [`MonoRound-Compact-Light-Small.cape`](theme/MonoRound-Compact-Light-Small.cape) | [`MonoRound-Compact-Light-Small/`](windows/MonoRound-Compact-Light-Small/) |
| Light | Medium · 1× | [`MonoRound-Compact-Light.cape`](theme/MonoRound-Compact-Light.cape) | [`MonoRound-Compact-Light/`](windows/MonoRound-Compact-Light/) |
| Light | Large · 1.5× | [`MonoRound-Compact-Light-Large.cape`](theme/MonoRound-Compact-Light-Large.cape) | [`MonoRound-Compact-Light-Large/`](windows/MonoRound-Compact-Light-Large/) |

**Bundles:** [`MonoRound-Compact-Mousecape.zip`](dist/MonoRound-Compact-Mousecape.zip)
(all six capes + sources) ·
[`MonoRound-Compact-Windows.zip`](dist/MonoRound-Compact-Windows.zip)
(all six Windows schemes, 2.4 MB)

## Installation

### macOS · Mousecape

1. Install [Mousecape](https://github.com/alexzielenski/Mousecape).
2. Download one of the six `.cape` files from [Downloads](#downloads).
3. Double-click it, or use **File → Import Cape…** in Mousecape.
4. Select the matching name, e.g. **Mono Round Compact** or
   **Mono Round Compact Light Large**.
5. Press <kbd>⌘</kbd> + <kbd>Return</kbd> or choose **Apply**.
6. Optional: install Mousecape's helper so the theme is reapplied after login.

To restore the default cursor, choose **Capes → Reset Cursors** in Mousecape.

### Windows

Each Windows scheme contains 12 `.cur` files, 2 animated `.ani` files (Busy
and Working in Background) and an `install.inf`. Every cursor stores 32, 48,
64, 96 and 128 px images, so it stays sharp at every display scale and
pointer-size setting.

<p align="center">
  <img src="assets/previews/readme/windows-roles.png" alt="Windows pointer roles in dark and light" width="100%">
</p>

#### Option A · Built-in Windows settings (recommended)

1. Download [`MonoRound-Compact-Windows.zip`](dist/MonoRound-Compact-Windows.zip)
   and choose **Extract All**.
2. Open the folder of the variant you want, e.g. `MonoRound-Compact-Light`.
3. Right-click **`install.inf`** and choose **Install** (on Windows 11 it is
   under **Show more options**). Confirm the administrator prompt. This copies
   the cursors to `C:\Windows\Cursors\<scheme>` and registers the scheme.
   Nothing else is changed.
4. Open **Settings → Bluetooth & devices → Mouse → Additional mouse settings**
   (or press <kbd>Win</kbd> + <kbd>R</kbd> and run `main.cpl`).
5. On the **Pointers** tab, pick **Mono Round Compact …** in the **Scheme**
   list and click **Apply**.

**Without the installer:** move the extracted folder somewhere permanent
(Windows reads the files from there), then on the **Pointers** tab select
each role, click **Browse…** and pick the matching file from the table
below. Click **Save As…** to keep the set as a scheme, then **Apply**.

| Windows role | File | | Windows role | File |
|---|---|---|---|---|
| Normal Select | `pointer.cur` | | Vertical Resize | `vert.cur` |
| Help Select | `help.cur` | | Horizontal Resize | `horz.cur` |
| Working in Background | `working.ani` | | Diagonal Resize 1 | `dgn1.cur` |
| Busy | `busy.ani` | | Diagonal Resize 2 | `dgn2.cur` |
| Precision Select | `precision.cur` | | Move | `move.cur` |
| Text Select | `text.cur` | | Alternate Select | `alternate.cur` |
| Unavailable | `unavailable.cur` | | Link Select | `link.cur` |
| Handwriting | `pointer.cur` | | Location / Person Select | `pointer.cur` |

To go back, choose **Windows Default (system scheme)** on the **Pointers** tab
and click **Apply**. For a bigger cursor, use **Settings → Accessibility →
Mouse pointer and touch → Size**. Windows picks the closest stored image, so
the cursors stay crisp.

#### Option B · Custom Cursor World

[Custom Cursor World](https://custom-cursor.world/) provides free cursors for
Chrome, Edge and Windows. On Windows its packs use the **Custom Cursor for
Windows** app, which also accepts your own `.cur` files:

1. Install the Custom Cursor app for Windows (see the Windows installation
   guide on [custom-cursor.world](https://custom-cursor.world/)) and open it.
2. Click **Upload Cursors** in the top menu.
3. Enter a **Name**, e.g. `Mono Round Compact`.
4. Use the **+** buttons to add the cursor elements. Take `pointer.cur` for
   the arrow, `link.cur` for the pointing hand and the other files from the
   role table above, all from the extracted variant folder.
5. Click **Save**, go back to **Home**, open **My Custom Cursor**, select the
   pack and click **Apply**.

> Custom Cursor World's browser extension only changes the cursor inside web
> pages. For the whole system, use Option A or the Custom Cursor app.

#### Windows sizing note

Windows draws each cursor inside a square box (32 px at 100 % scaling).
Small and Medium match the macOS sizes exactly. Large is fitted to that box
at about 1.3× instead of 1.5×; use the Windows **Size** slider for anything
bigger. When the busy and not-allowed symbols don't fit beside the arrow,
they move to the bottom-right corner of the box, as in Windows' own
"Working in Background" cursor.

## What's included

| | macOS | Windows |
|---|---|---|
| Format | `.cape` for Mousecape | `.cur` + `.ani` + `install.inf` |
| Roles | 47 identifiers (42 artworks) | All 17 pointer roles |
| Animations | Wait, busy, three counting hands | Busy, Working in Background |
| Resolutions | 1×, 2×, 5×, 10× | 32, 48, 64, 96, 128 px |
| Variants | Dark / Light × Small / Medium / Large | Dark / Light × Small / Medium / Large |

The theme covers the arrow, I-beam, hands, move, resize, copy, alias,
contextual menu, screenshots, zoom, help, cell, poof and status cursors, plus
light, dark, individual, animated and size-variant preview images.

## Building from source

The repository ships the scripts that produce every file:

| Script | Output |
|---|---|
| `source/build_theme.py` (inside the Mousecape zip) | Dark medium cape from the vector sources |
| [`source/build_light_theme.py`](source/build_light_theme.py) | Light cape |
| [`source/build_size_variants.py`](source/build_size_variants.py) | Small and Large capes |
| [`source/build_windows_cursors.py`](source/build_windows_cursors.py) | Windows `.cur` / `.ani` schemes and `install.inf` |
| [`source/build_previews.py`](source/build_previews.py) | Every preview image (transparent PNG / APNG) |

```bash
python3 -m pip install pillow numpy
python3 source/build_light_theme.py --cape-only
python3 source/build_size_variants.py --cape-only
python3 source/build_windows_cursors.py
python3 source/build_previews.py
```

## Credits and legal

The custom arrow is based on the supplied reference artwork. Several cursor
geometries are flattened and restyled from vector resources in the macOS cursor
reference project. Apple artwork is not covered by the MIT license. This project
is not affiliated with or endorsed by Apple or Microsoft. See [LEGAL.md](LEGAL.md).

The original documentation and presentation files are available under the
[MIT License](LICENSE).
