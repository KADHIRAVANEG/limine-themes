# Native Limine support

Target: **Limine 10.8.5**, source tag `v10.8.5`, source commit
`5a51c7bdb0b8711be9b2ea39f5180375c15157b2`, official binary tag
`v10.8.5-binary`, binary commit `7a9013f305de0bea1f6310e76e7baba30499fef0`.
This is a pinned support target, not a claim to support every later version.

Read the [official configuration](https://github.com/Limine-Bootloader/Limine/blob/v10.8.5/CONFIG.md)
and [usage documentation](https://github.com/Limine-Bootloader/Limine/blob/v10.8.5/USAGE.md).
Copies are retained as LIMINE-CONFIG.md and LIMINE-USAGE.md under the upstream
[license](LIMINE-LICENSE). The menu geometry/navigation was also checked against
[common/menu.c](https://github.com/Limine-Bootloader/Limine/blob/v10.8.5/common/menu.c).

Each package is a fragment of **global appearance options**, not a full machine
configuration. `wallpaper`, `wallpaper_style`, terminal palette/background/text,
branding, help color, font scale/spacing, margin and gradient are native options.
The installer rewrites the wallpaper URI to the staged generation relative to
the filesystem containing the selected config (`boot():/…`). It retains entry
protocols, kernels, command lines, timeout, default entry, editor settings,
firmware files, and every other unrelated setting.

Limine accepts PNG, JPEG and BMP wallpapers. This collection retains original
PNG/JPEG bytes and uses stretched wallpaper. Gas Station, Street and Omnitrix use clean original artwork rather than the
GRUB-specific `background_ui.png` variants. The previous UI variants remain
unchanged in those packages for provenance. Blueprint has a separate centered
native adaptation with no GRUB labels or off-center fake menu; its original
background.png remains unchanged alongside native-wallpaper.png.

Five original-art themes use `term_background: d9000000` (approximately 15%
black opacity). All others retain `ff` transparency. Wallpaper files themselves
remain unchanged. The browser parses the same native option.
Website light/dark mode never changes the wallpaper or terminal colors.

With fully transparent unselected text, contrast depends on the artwork beneath
each glyph. `tools/contrast-report.py` measures conservative sample menu/help
regions at both resolutions and records low-contrast regions separately in
contrast-results.json. It does not claim all raw artwork meets 4.5:1 or restore a
wash automatically. Selection's configured color contrast is checked separately.
Bright or detailed images need visual review with the actual machine's entry
names; subtle tint on the five restored originals is an owner-selected compromise,
not a global contrast guarantee. Blueprint deliberately reserves a clear CPU socket
for five sample entries; longer lists can cross the board illustration.

Limine's custom font format is a raw **CP437 set of 256 glyph bitmaps**, 8 bits
per row; the default 8×16 format is 4096 bytes. PF2 and TTF files cannot be
passed to `term_font`. These packages use Limine's built-in font, so no custom
bitmap conversion or PF2 ancestry claim is needed. Each package includes the
upstream Limine license notice. The website's Space Grotesk is separate UI type,
with its OFL notice; the simulated terminal uses browser monospace as an
approximation of the native font.

## Differences from grub-themes

All 21 themes come from the owner's **local** grub-themes main at commit
`9bb2910ca41a8812a84431d5987e770c953b9ff1` (read-only during this work).
Originals remain unchanged; Blueprint also bundles a distinct centered native wallpaper. Colors are adapted to readable native palettes.
GRUB's arbitrary positioned widgets, nine-slice boxes, selected icons, custom
PF2 typography, horizontal compositions, and rEFInd companions are not ported.
All themes use Limine's centered vertical terminal menu and reverse-video
selection. Browser cards explicitly identify this layout.

The standard font is 8×16 plus one pixel horizontal spacing. The default
`theme.conf` uses `interface_resolution: 1920x1080` and `term_font_scale: 2x2`,
producing 32-pixel native text. The generated `compact.conf` requests 1024×768
and uses 1×1 scale (16 pixels); doubled text would overlap the native help at
that resolution. The installer selects the preset with `--resolution`; it manages
and restores that global resolution option as an appearance setting. Firmware
fallback does not automatically change font scale: select the compact preset
when 1080p is unavailable. Both presets are exercised in native QEMU.

Street and Nimbus retain connected full-screen environments with a central
window reserved for the menu. At the owner's request, Gas Station, BMW,
Road King, BMW GTR and YoRHa instead use their unchanged original backgrounds.
Those five use `term_background: d9000000`: approximately 15% black opacity,
with white menu text. This is a native terminal setting, not a modified image.
It covers the terminal interior; the 32px margin remains outside it. A subtle
tint cannot guarantee contrast over every detail in these original artworks.
Their contrast warnings are recorded rather than hidden or treated as passes.
Omnitrix, Celebrate and Blueprint remain unchanged. Other native subject-placement
variants retain their existing compositions. The three original Spider-Man /
Batman artworks also remain unchanged by the owner's earlier request.
Long lists and extra-long labels require separate composition review.

Up/Down wrap, Home/End select the first/last entry; Enter, Space or Right activate
an entry; number keys 1–9 select and activate directly. Native directories expand
or collapse, and editor/firmware actions remain available in Limine. The browser
simulator covers flat representative entries, selection, scrolling and a clearly
simulated boot; it does not emulate the config editor, submenu tree, firmware
setup, boot protocols or an operating system. No simulated countdown is shown:
theme installation preserves the machine's existing timeout.

Browser output is **not pixel-identical**: bitmap glyphs, cell rounding, firmware
help text (UEFI adds S Firmware Setup), and framebuffer blending can differ.
Native QEMU screenshots are the rendering evidence. Firmware can fall back to
another mode on real hardware; QEMU checks exact captured dimensions.
