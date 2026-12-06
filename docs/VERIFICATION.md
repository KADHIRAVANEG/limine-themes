# Local verification — 2026-12-05

VERDICT: PASS — functional checks; original-art readability limitations remain.

- `npm test`: 21 themes, both native presets, manifest mutation checks and 24
  isolated installer tests passed, including original-art tint installation,
  switching back to an untinted theme and exact restoration.
- Browser: 113 assertions passed against file://. Five native previews use the
  configured approximately 15% black tint; all others remain transparent.
- QEMU: 88 exact-resolution framebuffer/changed-selection pairs verified using
  Limine 10.8.5, BIOS/UEFI and both 1920×1080 / 1024×768 presets. The five restored
  original-art themes were recaptured after their last changes. Evidence now
  includes wallpaper hashes as well as configuration hashes.
- Full-size BIOS 1080p screenshots reviewed for all five restored originals and
  the retained Street/Nimbus scenes. Original scenes overlap some text; subtle
  tint does not guarantee readability. Native captures are not OS boot proof.
  Current contact sheets are retained but not marked as newly visually reviewed.
- Contrast sampling includes configured tint. Sixteen theme/resolution
  combinations remain below 4.5:1 in at least one sample rectangle: the five
  original-art themes and three previously owner-deferred superhero themes.
  These are recorded warnings, not readability passes. All other samples pass.
- Original artwork matches the read-only local grub-themes reference byte for
  byte. Gas Station, BMW, Road King, BMW GTR and YoRHa select original bitmaps;
  their generated replacements were removed. Street/Nimbus retain their full
  scenes. Omnitrix, Celebrate and Blueprint remain unchanged.
- Complete browser snapshots were refreshed at both exact resolutions for all
  affected themes. Browser rendering remains approximate.
- Static site build and Git whitespace checks passed. No host bootloader writes,
  real installation, push, merge or publication took place.

Website: http://127.0.0.1:8000/ (local only).
Native screenshots, logs and contact sheets remain in artifacts/qemu.
Built-in imagegen prompt records for retained adaptations are in
native-artwork-prompts.json; active five restored originals have no AI edits.

## Website redesign — 2026-12-06

A new Limine website shell replaces the inherited GRUB monitor layout: a large
masthead, wide preview with theme-information sidebar, and two-column library.
Blueprint is the initial featured theme; the 10-second full-collection loop
continues from there. Light mode uses a cool paper/cobalt palette; dark mode
retains neutral #242424, #2e2e2e and #383838 surfaces. Native artwork colors and
tint choices are unaffected.

114 browser assertions passed against file:// and the staged site over HTTP,
including the new sidebar preview button, existing simulator/keyboard controls,
full slideshow loop, theme-pixel equality between modes and no overflow at
1440, 768, 390 and 320 pixels. Static validation and site build passed.
Desktop and mobile screenshots in both modes, plus library and dialog views,
were inspected locally in artifacts/redesign-*.png. A 320px installation-column
overflow found during testing was corrected before the successful runs.
No native theme, installer or bootloader changes were made in this revision;
QEMU was not rerun for this website-only change. Hosted CI remains unverified
for this branch; the previously reported runner/Playwright mismatch is unchanged.

## Blueprint alignment — 2026-12-06

Blueprint's derived native-wallpaper.png was adjusted with built-in imagegen to
align its empty CPU socket around Limine's captured five-entry menu. Original
background.png and native menu positioning/configuration remain unchanged.
Full prompts are recorded in blueprint-image-prompt.txt. Image URLs now include
the manifest content hash to prevent stale browser artwork after updates.

All four Blueprint BIOS/UEFI and 1080p/1024×768 framebuffer/selection pairs were
recaptured. Full-size BIOS 1080p and UEFI compact screenshots were inspected:
text stays inside the socket; 1080p alignment is visually centered, while native
compact cell rounding leaves a small vertical offset. This layout is intended
for the five sample entries; longer lists can extend outside the socket.
Contrast checks remain clear for Blueprint. The full 88-pair evidence index,
complete browser snapshots at both sizes, and bundled compact evidence image
were refreshed. Static validation, 24 isolated installer tests and 114 browser
assertions passed; site build passed. No real bootloader installation or OS boot
was performed, and no changes were pushed, merged or published.

## Zoro addition — 2026-12-06

Added theme zoro on feat/zoro-theme using the supplied PNG byte-for-byte.
No generated artwork or tint. Black native text, 1080p32px and compact16px
presets. Four BIOS/UEFI resolution/selection captures completed; full-size BIOS
1080p and UEFI compact reviewed. Menu is visible, but the image's quote overlaps
native branding/help; original composition is preserved and the limitation is
recorded. Sample menu contrast passes; header/help minima remain flagged.
117 browser assertions passed for22themes; complete snapshots exported at both
resolutions. Source mark OROJACKSON.COM retained; creator/license unverified.

Zoro quote fix: native-wallpaper.png moves the quote below the menu, lower left,
using built-in imagegen. Original attachment remains byte-identical. All four
QEMU pairs recaptured; full-size BIOS1080p and UEFIcompact inspected, confirming
quote/header collision removed. Complete browser snapshots refreshed. Existing
sample contrast warnings remain; no full readability certification claimed.
