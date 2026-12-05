# Local verification — 2026-12-05

VERDICT: PASS

- `npm test`: 21 native packages validated; current catalog; two manifest tests
  including 11 rejected mutations; 22 isolated installer tests passed.
- `npm run test:browser`: 109 assertions passed using installed Brave/Chromium via
  Playwright 1.58.2. Default file:// and staged-site HTTP runs both passed.
- `python3 tools/verify-qemu.py`: 88 native framebuffer/changed-selection pairs
  passed at exact requested dimensions (84 collection, four 70-entry scrolling).
  Limine 10.8.5; QEMU 11.1.4; BIOS/UEFI; 1920×1080 and 1024×768.
- All four contact sheets inspected; hash-bound full-size reviews recorded.
  Capture is separate from review. Full evidence index: `qemu-results.json`.
- 42 complete browser menu PNGs exported, with dimensions checked: every theme
  at 1920×1080 and 1024×768. Exports include live text and selection, not just
  background images. Files remain locally in `artifacts/snapshots/`.
- `npm run build`: validated allowlisted static site at `artifacts/site/`.
  Installer, tests, VM media, repository history and dependencies excluded.
- ShellCheck passed for all three shell entry points; Bash/Node syntax checks,
  Python compile checks and `git diff --check` passed. All three workflow YAML
  files parsed. `npm audit --audit-level=high`: zero vulnerabilities.
- All 21 preserved original artwork files compared byte-for-byte with local grub-themes. Reference
  Git status remained clean. No real installer operation or host bootloader write.

Website: http://127.0.0.1:8000/ (local server, not published). Desktop/mobile
screenshots retained at `artifacts/website-desktop.png` and `artifacts/website-mobile.png`.
The local browser was opened for review.

Limits: browser glyphs/rounding and firmware help remain approximate; built-in
8×16 text is compact at 1080p. Blueprint’s transparent layout is checked for
five sample entries; longer lists need separate composition review.
No installed OS boot, physical hardware display, real installation, or hosted CI
run is certified. Rollback tests cover process-level failures, not power loss.

No-tint revision: all 21 configurations use `ff` terminal transparency. Contrast
is now measured over the artwork in contrast-results.json, with low regions
reported explicitly rather than claiming that a transparent terminal guarantees
4.5:1 everywhere. Interactive GTK QEMU was opened for Afterlife at 1024×768;
the user supplied a screenshot confirming the actual displayed native menu.

Visual limitation confirmed in the current full-size QEMU capture: Miku's white
text disappears over its white silhouette. Contact-sheet review also identifies
other bright/busy regions needing entry-specific composition work. These are
known readability issues; the functional/static pass is not a readability pass.
The owner explicitly requested no tint, and none was reintroduced.
