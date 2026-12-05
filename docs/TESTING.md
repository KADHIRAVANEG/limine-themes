# Reproducible checks and evidence

Run commands from the repository root; README lists dependencies and commands.
`npm test` checks 21 unique IDs, manifest/directory agreement, native appearance
allowlist, duplicate keys, original artwork hashes, decoded image formats,
selected indices, notices, font metrics/prefix padding, contrast, and generated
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
full-size checks include Gas Station BIOS 1024×768, Blueprint UEFI 1024×768,
Celebrate BIOS 1024×768, and Miku's scrolled
BIOS 1024×768 menu. Help/selection visible without obvious clipping; fixed font
looks small at 1080p. See docs/evidence for representative native captures.
No real installation, actual operating-system boot or physical display was tested.

CI stages an allowlisted static site under artifacts/site, excluding VM media,
installer/test tools, caches, repository history and local journals. Workflow
runs on asset changes as well as code. Publishing is manual and validation-gated.
CI definitions were inspected locally; hosted GitHub Actions were not dispatched.
