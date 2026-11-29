# Installation

Mono Round Compact ships in six variants for macOS and Windows:

| Color | Size | macOS file | Mousecape name | Windows folder |
|---|---|---|---|---|
| Dark | Small · 0.75× | `theme/MonoRound-Compact-Small.cape` | Mono Round Compact Small | `windows/MonoRound-Compact-Small/` |
| Dark | Medium · 1× | `theme/MonoRound-Compact.cape` | Mono Round Compact | `windows/MonoRound-Compact/` |
| Dark | Large · 1.5× | `theme/MonoRound-Compact-Large.cape` | Mono Round Compact Large | `windows/MonoRound-Compact-Large/` |
| Light | Small · 0.75× | `theme/MonoRound-Compact-Light-Small.cape` | Mono Round Compact Light Small | `windows/MonoRound-Compact-Light-Small/` |
| Light | Medium · 1× | `theme/MonoRound-Compact-Light.cape` | Mono Round Compact Light | `windows/MonoRound-Compact-Light/` |
| Light | Large · 1.5× | `theme/MonoRound-Compact-Light-Large.cape` | Mono Round Compact Light Large | `windows/MonoRound-Compact-Light-Large/` |

Dark = black fill, white outline. Light = white fill, black outline.
All Windows schemes are also bundled in `dist/MonoRound-Compact-Windows.zip`.

## macOS

### Mousecape

1. Download and install [Mousecape](https://github.com/alexzielenski/Mousecape).
2. Download one of the six `.cape` files above.
3. Double-click the file or import it with **File → Import Cape…**.
4. Select the matching name (e.g. **Mono Round Compact Large**) and press
   **⌘↩**.
5. Optionally install Mousecape's helper so the theme is reapplied after login.

To undo the theme, use **Capes → Reset Cursors**.

## Windows

Each scheme folder contains 12 `.cur` files, 2 animated `.ani` files and an
`install.inf`. Every cursor stores 32, 48, 64, 96 and 128 px images.

### Option A: Built-in Windows settings

**With the installer (recommended)**

1. Extract `dist/MonoRound-Compact-Windows.zip` (**Extract All**).
2. Open the variant folder you want.
3. Right-click `install.inf` → **Install** (Windows 11: **Show more options**
   → **Install**) and confirm the administrator prompt. The files are copied
   to `C:\Windows\Cursors\<scheme>` and the scheme is registered for your
   account. Nothing else is changed.
4. Open **Settings → Bluetooth & devices → Mouse → Additional mouse settings**
   (or **Win + R** → `main.cpl`).
5. On the **Pointers** tab, choose the scheme in the **Scheme** list and click
   **Apply**.

**Manually**

1. Move the extracted variant folder to a permanent place (Windows reads the
   cursors from there, e.g. `C:\Windows\Cursors\Mono Round Compact`).
2. Open **Additional mouse settings → Pointers**.
3. Select each role, click **Browse…** and pick the matching file:

| Windows role | File |
|---|---|
| Normal Select | `pointer.cur` |
| Help Select | `help.cur` |
| Working in Background | `working.ani` |
| Busy | `busy.ani` |
| Precision Select | `precision.cur` |
| Text Select | `text.cur` |
| Handwriting | `pointer.cur` |
| Unavailable | `unavailable.cur` |
| Vertical Resize | `vert.cur` |
| Horizontal Resize | `horz.cur` |
| Diagonal Resize 1 | `dgn1.cur` |
| Diagonal Resize 2 | `dgn2.cur` |
| Move | `move.cur` |
| Alternate Select | `alternate.cur` |
| Link Select | `link.cur` |
| Location Select | `pointer.cur` |
| Person Select | `pointer.cur` |

4. Click **Save As…** to store the set as a scheme, then **Apply**.

To undo, choose **Windows Default (system scheme)** and click **Apply**.
Use **Settings → Accessibility → Mouse pointer and touch → Size** for a larger
pointer.

### Option B: Custom Cursor World

[Custom Cursor World](https://custom-cursor.world/) offers cursors for Chrome,
Edge and Windows. On Windows it uses the **Custom Cursor for Windows** app,
which can import your own `.cur` files:

1. Install and open the Custom Cursor app for Windows (see the Windows guide
   on [custom-cursor.world](https://custom-cursor.world/)).
2. Click **Upload Cursors** in the top menu.
3. Enter a **Name** (e.g. `Mono Round Compact`).
4. Add the cursor elements with the **+** buttons: `pointer.cur` for the
   arrow, `link.cur` for the hand and the other files from the table above.
5. Click **Save**, then go to **Home → My Custom Cursor**, select the pack and
   click **Apply**.

The Custom Cursor World browser extension only changes the cursor inside web
pages; use Option A or the Windows app for a system-wide cursor.

### Sizing on Windows

Windows draws cursors inside a square box (32 px at 100 % scaling). Small and
Medium match the macOS sizes; Large is fitted to the box at about 1.3×. When
the busy / not-allowed symbol doesn't fit beside the arrow, it moves to the
bottom-right corner of the box.
