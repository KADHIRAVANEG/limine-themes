# Local verification — 2026-12-05

VERDICT: PASS — functional checks, with the three deferred artwork issues below.

- `npm test`: 21 packages and both native presets validated; compact preset and
  catalog freshness checked; two manifest tests (11 rejected mutations) and
  23 isolated installer tests passed. Preset switching/restoration is covered.
- Browser: 113 assertions passed using Playwright 1.58.2 with installed Brave,
  against file:// and the staged site over HTTP. Native 32px/16px source presets,
  matching install commands, no tint, navigation, fullscreen, slideshow, mode
  persistence, unchanged artwork pixels and responsive layouts are checked.
- QEMU: 88 framebuffer/changed-selection pairs passed with exact dimensions:
  84 collection pairs plus four 70-entry scrolling pairs. Limine 10.8.5,
  QEMU 11.1.4, BIOS/UEFI, TCG/std VGA, no host disks or networking.
- `theme.conf` requests 1920×1080 with 2×2 scaling (32px); generated compact.conf
  requests 1024×768 with 1×1 (16px). Each native capture records its preset path
  and config hash; the large preset is not silently claimed to fit 1024×768.
- All four contact sheets reviewed as overviews. Full-size Celebrate and Miku
  BIOS 1920×1080 captures inspected: larger menus, clear center and header,
  Celebrate bottles/caption below the menu, Miku silhouette on the left.
  Captured evidence and visual findings are separated in qemu-results.json and
  visual-review.json. Interactive Celebrate QEMU uses GTK zoom-to-fit to keep
  window chrome from clipping the guest image.
- 42 complete browser menu PNGs exported at the exact two native dimensions,
  including text, selection, artwork and help. Local artifacts/snapshots contains
  the files; they are not labeled pixel-identical QEMU output.
- Contrast: all menu/help/branding sample regions pass 4.5:1 on 18 themes at both
  resolutions. Six combinations on three owner-deferred original artworks remain
  flagged. Unexpected regressions outside those three fail the report check.
  This conservative rectangle sampling is not glyph-level OS-boot certification.
- All retained original background bitmaps compared byte-for-byte with the local
  read-only grub-themes reference. The Spider-Man and two Batman originals also
  match their prior Git versions. Sixteen new subject-placement adaptations are
  separate native-wallpaper.png files; Blueprint's prior adaptation remains.
- Static site build passed. ShellCheck, Bash/Node syntax, Python compilation and
  git diff whitespace checks passed. VM media, caches and test artifacts stay
  ignored. No real installer operation, host bootloader write, push or publication.

Known limits: Spider-Man (spider), Gotham Signal (batman_signal), and Dark City
(batman_city) were kept unchanged by the owner's explicit choice after the image
tool rejected their repositioning edits. Their overlap/contrast warnings remain.
Long or nested real entry lists need composition review; Celebrate's bottom
artwork is arranged for the five sample entries. If firmware falls back below
1080p, font scale will not adapt automatically: install the compact preset.
Real installed OS boot, physical hardware display and hosted CI are untested.

Website: http://127.0.0.1:8000/ (local only). Full prompt records for the built-in
imagegen adaptations are in native-artwork-prompts.json; originals remain intact.
