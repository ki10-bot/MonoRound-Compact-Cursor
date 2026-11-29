# Changelog

## Unreleased

- Added light variant `MonoRound-Compact-Light.cape` (white fill, black
  outline) with identical geometry, hotspots, animations and HiDPI
  representations as the dark theme
- Added light grid, individual and animated previews plus a dark-vs-light
  comparison image
- Added `source/build_light_theme.py` to rebuild the light variant
- Added Small (0.75×) and Large (1.5×) size variants for both colors
  (`MonoRound-Compact-Small/Large`, `MonoRound-Compact-Light-Small/Large`);
  Medium (1×) remains the original compact scale
- Added size-variant grid previews and size comparison images
- Added `source/build_size_variants.py` to rebuild the size variants
- Added Windows support: `.cur` / `.ani` schemes with `install.inf` for all
  six variants in `windows/` and `dist/MonoRound-Compact-Windows.zip`
  (all 17 pointer roles, 32–128 px images, animated Busy and Working in
  Background), built by `source/build_windows_cursors.py`
- Added macOS (Mousecape) and Windows (built-in settings, Custom Cursor
  World) installation instructions
- Reworked the README: full-width previews for light/dark, sizes, status
  cursors, animated hands and Windows roles; download table; build section
- Removed the German README (`README.de.md`)
- All preview images (hero, social preview, galleries, individual previews,
  comparisons, Windows roles) now have transparent backgrounds with neutral
  gray text that reads on light and dark themes; rendered by the new
  `source/build_previews.py`
- Animated previews are now transparent APNG (`.png`) instead of GIF (GIF
  only supports 1-bit transparency); old GIFs removed

## 1.0.0

- Initial public release
- 42 cursor artworks mapped to 47 Mousecape identifiers
- Compact sizing and normalized hand silhouettes
- Matching open-ring wait and busy animations
- Separated busy and not-allowed status symbols
- Light, dark, individual and animated preview assets
