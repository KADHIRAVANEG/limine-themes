# Reproducible checks and evidence

Run commands from the repository root; README lists dependencies and commands.
`npm test` checks 21 unique IDs, manifest/directory agreement, native appearance
allowlist, duplicate keys, original artwork hashes, decoded image formats,
selected indices, notices, font metrics/prefix padding, full transparency, configured selection contrast, and generated
catalog freshness. Mutation tests reject malformed manifests. Installer tests
invoke the actual shell entry point in disposable roots, with fault hooks and a
mocked disk-space result. They test switching, reinstall, restore, uninstall,
backup preservation, path rejection, immutable assets, copy/config failures,
rollback failure/recovery retention, and reference-safe purge.

`npm run test:browser` uses Playwright against local file URLs by default;
`PREVIEW_URL=http://127.0.0.1:8000` checks the HTTP version. Virtual time verifies
9999ms without rotation then the 10000ms change through all 21 themes and a loop.
Selection works immediately on dialog open and wraps. Long lists scroll.
Fullscreen entry/exit, Copy/Close keyboard scoping, simulated boot/reset, styles,
search, no results, resolutions, unavailable storage, system and persistent
color modes, reduced motion, and responsive overflow are covered. Pixel
comparisons exclude the monitor shell's three-pixel antialiased rounded edge;
artwork/terminal interior must be identical between site modes.

`tools/snapshot.cjs` clones the complete rendered native approximation (background,
text, selected rectangle, branding/help and scroll indicators) into an exact-size
page. PNG exports go under `artifacts/snapshots/`. Browser terminal glyphs remain
approximate; never relabel those exports as QEMU evidence.

QEMU tooling uses Limine's documented hybrid ISO workflow, a pinned official
binary checkout, std VGA, TCG, no networking and no host disks. Temporary media
are removed automatically. BIOS-install is invoked **only on a temporary ISO**,
never a host device. OVMF discovery supports Arch and Ubuntu common paths; UEFI
variables use a private copy when separate code/vars images are needed. The ISO
contains five representative entries pointing to a deliberately nonexistent
kernel; tests never press boot activation. The long-list test uses 70 entries
and End to force scrolling. Default capture concurrency is two VMs.

`artifacts/qemu/runs.json` is capture data, not a visual review. Each initial PNG
has a matching `-selected.png`, log, dimensions and SHA-256. Verification requires
all 84 collection pairs plus four long-list pairs, changed pixels inside the
central menu for normal captures, and hashes. It exports docs/qemu-results.json
and theme evidence metadata; regenerate the catalog afterwards. Full-size review
is associated with exact image hashes in docs/visual-review.json, not automatically
granted to recaptures. Contact-sheet reviews are an overview, not an audit of
every glyph at full resolution. When reviewing new sheets, update review hashes
and findings explicitly; never infer human review from successful capture.

Current retained evidence: Limine 10.8.5 on local QEMU 11.1.4 (see report for exact
runtime version), 88 capture pairs. All four contact sheets inspected; closer
full-size checks include Afterlife BIOS 1024×768, Miku BIOS 1024×768 and Blueprint
UEFI 1024×768. Miku has confirmed missing/low-contrast glyphs over its white
silhouette; capture success is not readability certification. The fixed font
also looks small at 1080p. See docs/evidence for representative native captures.
No real installation, actual operating-system boot or physical display was tested.

CI stages an allowlisted static site under artifacts/site, excluding VM media,
installer/test tools, caches, repository history and local journals. Workflow
runs on asset changes as well as code. Publishing is manual and validation-gated.
CI definitions were inspected locally; hosted GitHub Actions were not dispatched.

## Interactive QEMU testing

```sh
bash tools/test-env.sh qemu thugs bios 1024x768
bash tools/test-env.sh qemu blueprint uefi 1920x1080
# Equivalent direct command:
python3 tools/qemu-test.py thugs --interactive --firmware bios --resolutions 1024x768
```

The native GTK window accepts real Limine keyboard input. Use Up/Down, Home/End
and selection; Ctrl+Alt+G releases captured input. Close the window to stop and
clean up its temporary ISO. No host disks, networking or installed OS kernels
are attached. Boot activation intentionally fails on the sample missing kernel;
this is a boot menu test. Interactive runs do not inject keys or claim automated
capture evidence. GTK display support and a desktop session are required.

Five owner-selected original-art themes use approximately 15% black tint; others
remain fully transparent. The measured unselected-text/help contrast after native blending is recorded separately by
`python3 tools/contrast-report.py`; entire sample rectangles include pixels
between glyphs, so low minima identify review regions, not certified glyph-level
failures. Static validation enforces the per-theme tint preference and checks configured
reverse-selection colors; it no longer claims global 4.5:1 over arbitrary art.

## Large-text and composition revision

The 1080p capture uses theme.conf (2×2 native font scale, 32px text); 1024×768
uses compact.conf (1×1, 16px text). Each capture records configFile, its hash and the active wallpaper hash,
so a compact capture cannot be presented as evidence of the large preset.
`generate-presets.py --check` gates freshness; installer tests exercise both
presets, switching and restoration of the original configuration. GTK previews
use zoom-to-fit so window chrome does not clip the bottom of the guest image.

Contrast checks cover native-sized sample menu, help and branding rectangles
using each preset's actual cell dimensions. Eighteen themes pass all sampled
regions at 4.5:1; the three original superhero artworks remain owner-deferred
and retain warnings. This is not glyph-level certification of arbitrary OS
entry names. Celebrate’s bottle group is below the five-entry menu; very long
lists may reach bottom artwork and need separate testing.
