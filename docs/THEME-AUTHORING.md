# Authoring a native theme

1. Read [native limitations](NATIVE-LIMINE.md) and the pinned official docs first.
2. Place immutable original artwork in `themes/<safe-slug>/`. Use PNG/JPEG/BMP;
   this collection's validator intentionally accepts only its proven native
   appearance subset. Do not copy GRUB `theme.txt`/PF2 or rEFInd controls.
3. Add `theme.conf` with appearance options only. Follow an existing package for
   `wallpaper: boot():/limine-themes/<slug>/<file>`; installation rewrites this
   template path. Never add timeout, entry definitions, protocols, editor policy,
   kernel command lines, or firmware options to a theme fragment.
4. Bundle CREDITS.txt and LIMINE-LICENSE, add the manifest metadata, original
   background SHA-256, entry examples, valid zero-based selected index and notices.
   Collection size validation is currently pinned at 21; deliberately update it
   and coverage expectations when extending the collection.
5. Run `npm run catalog` then `npm test`. Change config, not preview-only CSS,
   to change native appearance. The browser parses the config in the catalog.
6. Run both firmware modes/resolutions with the QEMU harness and inspect full-size
   captures and contact sheets. Check reverse selection, help, long OS names,
   nested entries on real configs, and scrolling. Store review scope separately.

Current metrics: 8×16 glyphs + one pixel cell spacing, 32-pixel margin. Native
entries reserve three prefix cells and two padding cells; no icon slot. Rows
available to the scrolling menu are terminal rows minus eight. Validation checks
sample label metrics and configured reverse-selection contrast. All terminal
backgrounds must start with `ff` (fully transparent), matching the owner's explicit
no-tint preference. Run `python3 tools/contrast-report.py` to measure unselected
text/help regions over the actual artwork. Low sample contrast is reported for
visual review; it is not hidden by applying a global tint. Blueprint reserves a
five-entry CPU socket. Longer lists need their own composition review.

Changing font/scale/margins requires updating the renderer, validator, installer
allowlist where applicable, and recapturing QEMU evidence.

A future custom font must be a licensed raw CP437 256-glyph bitmap, not a TTF/PF2.
Record the source, pinned hash, conversion recipe, glyph height and notices.
External fonts are currently rejected by the installer until that asset-validation
path is implemented. This avoids shipping an unverified conversion.
