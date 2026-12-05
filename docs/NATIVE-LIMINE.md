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
PNG/JPEG bytes and uses stretched wallpaper. Some original artwork includes
text, panels, or GRUB wording baked into the pixels; those remain artwork,
not interactive controls. The native terminal adds a dark translucent surface
inside a 32-pixel margin for guaranteed text contrast. That shading is part of
the boot theme and does not depend on the website's light/dark mode.

Limine's custom font format is a raw **CP437 set of 256 glyph bitmaps**, 8 bits
per row; the default 8×16 format is 4096 bytes. PF2 and TTF files cannot be
passed to `term_font`. These packages use Limine's built-in font, so no custom
bitmap conversion or PF2 ancestry claim is needed. Each package includes the
upstream Limine license notice. The website's Space Grotesk is separate UI type,
with its OFL notice; the simulated terminal uses browser monospace as an
approximation of the native font.

## Differences from grub-themes

All 32 themes come from the owner's **local** grub-themes main at commit
`9bb2910ca41a8812a84431d5987e770c953b9ff1` (read-only during this work).
Backgrounds are unchanged. Colors are adapted to readable native palettes.
GRUB's arbitrary positioned widgets, nine-slice boxes, selected icons, custom
PF2 typography, horizontal compositions, and rEFInd companions are not ported.
All themes use Limine's centered vertical terminal menu and reverse-video
selection. Browser cards explicitly identify this layout.

The standard font is 8×16 plus one pixel horizontal spacing. Doubling the font
caused native help strings to overlap at 1024×768, so packages use 1×1 scale.
At 1080p text is compact and may be too small for distant/high-DPI use. Increase
font scale manually only after checking help and long names at your resolution.
The sample names fit both tested resolutions including prefix/padding. Real
systems with much longer names or deeply nested entries need their own checks.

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
