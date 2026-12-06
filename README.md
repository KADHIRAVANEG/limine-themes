# Limine Themes

22 native themes for **Limine 10.8.5**, with a lightweight gallery, interactive
browser approximations, transactional appearance installer, and isolated QEMU
evidence. Original artwork by **KADHIRAVANEG**, preserved unchanged. Street and Nimbus keep their full-scene native adaptations. Gas Station, BMW, Road King, BMW GTR and YoRHa use the unchanged original images with approximately 15% native black tint. Other themes retain their existing compositions.

**For reference, look at [grub-themes](https://github.com/KADHIRAVANEG/grub-themes).**
This collection retains 21 themes from its local main checkout, including
improvements not yet published there. The website now has its own Limine design: a wide native preview with a theme
information sidebar, larger two-column artwork library, and responsive mobile
layout. Search, style filters, slideshow and interactive previews remain. At the owner’s request, Brutalist through Neo-Brutal were removed, except Blueprint,
which has a centered composition. Gas Station, Street and Omnitrix use clean
originals without baked-in GRUB panels. Native Limine menus replace
GRUB widgets/PF2 typography; see [capabilities and differences](docs/NATIVE-LIMINE.md).

## Preview the collection

```sh
npm ci
python3 -m http.server 8000 --bind 127.0.0.1
# Open http://127.0.0.1:8000
```

You can also open `index.html` directly while offline: the generated catalog
bundles the native configuration text and all artwork/UI assets are local.
Search by name/style, filter artwork styles, and open any theme. The featured
monitor cycles through every theme at 10-second intervals, pauses when hidden
or a dialog is open, and offers pause/resume. Reduced-motion preferences pause
autoplay initially. The monitor always opens its currently displayed theme.

Light/dark mode follows the system initially and remembers explicit choices when
storage is available. Dark mode uses neutral `#242424`, `#2e2e2e`, and `#383838`.
Five original-art themes use approximately 15% black terminal tint; all other themes remain fully transparent.
Site mode does not change theme artwork or preview colors.

The preview receives keyboard focus immediately. Up/Down, Home/End, Enter/Space/
Right and number-key activation approximate Limine's flat menu behavior. Click
entries or accessible selection buttons, try the 1024×768 compact or 1920×1080 large-text preset, simulate
a boot and reset, or enter fullscreen. Copy/Close keep their normal keyboard
behavior. Simulation starts no OS and does not emulate the native config editor,
firmware setup, or nested directories. Browser fonts and firmware help differ:
**these are approximations, not pixel-identical bootloader screenshots**.

## Install a theme

Use an existing supported Limine installation and read
[installation/recovery](docs/INSTALLER.md) before running as root:

```sh
./install.sh --list
sudo ./install.sh miku                     # 1920×1080, 32px text
sudo ./install.sh --resolution 1024x768 miku # compact 16px text
# If discovery finds multiple configs, select the one Limine actually loads:
sudo ./install.sh --config /boot/limine/limine.conf kyoto
sudo ./install.sh --uninstall       # restore appearance; keep later entry edits
sudo ./install.sh --restore         # restore exact original config, including entries
```

The installer changes appearance options in the selected native configuration
and copies a versioned asset directory beside it. It preserves unrelated entries,
settings and the original backup; the selected preset manages interface resolution
and native font scale along with appearance; stages and verifies asset copies; atomically
activates the config; and rolls back failures. Failed rollback retains recovery
snapshots and assets. `--purge` is explicit and reference-aware. It never installs
bootloader binaries, writes boot sectors, changes firmware, or enrolls config
hashes. Secure Boot/hash-enrolled and macro/SMBIOS configs require manual handling.
No real installer invocation was used during development or tests.

## Development and verification

Requires Node.js 22+, Python 3.10+, and development dependencies:

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
source .venv/bin/activate
npm ci
npx playwright install chromium
python3 tools/generate-presets.py   # derive compact.conf from theme.conf
npm run catalog                    # after changing manifests/native configs
npm test                           # static validation + isolated installer tests
npm run test:browser
npm run snapshot -- miku 1024x768   # complete browser menu, not background-only
npm run build                      # validates, then stages artifacts/site only
```

An existing Chromium-family browser can be selected with
`BROWSER_EXECUTABLE=/path/to/browser`; the test helper also recognizes common local
Chromium, Chrome and Brave paths. Browser tests include file:// operation,
slideshow full-loop virtual timing, immediate keys, copy/close, fullscreen,
resolution, color-mode persistence/storage failure, unchanged artwork pixels,
and 320/390/768/1440-pixel layouts.

For an interactive native boot menu (QEMU with GTK and a desktop session):

```sh
bash tools/test-env.sh qemu thugs bios 1024x768
bash tools/test-env.sh qemu blueprint uefi 1920x1080
```

Use arrows to select; Ctrl+Alt+G releases input. Close the window when finished.
These disposable VMs contain no installed OS or host disks.

For automated bootloader captures (QEMU, xorriso, make/C compiler and OVMF required):

```sh
bash tools/setup-qemu.sh            # pinned official binaries in ignored artifacts/
python3 tools/qemu-test.py all       # BIOS + UEFI, both requested resolutions
python3 tools/qemu-test.py miku --entries 70
python3 tools/contact-sheets.py
python3 tools/verify-qemu.py
npm run catalog
```

The harness creates temporary hybrid ISOs and supplies **no host disks**. Tests
capture menus at 1920×1080 and 1024×768 and verify changed selection, dimensions
and hashes. 84 collection capture pairs plus four long-list pairs were captured.
All four contact sheets were inspected; selected full-size screenshots received
closer review. [Evidence index](docs/qemu-results.json) and
[review record](docs/visual-review.json) distinguish capture from review.
Menu rendering is **not proof of an installed OS boot**. Logs, screenshots and
contact sheets remain locally in `artifacts/qemu/`; representative native images
are committed in [docs/evidence](docs/evidence).

Raw artwork can affect unselected-text contrast. [Measured sample-region results](docs/contrast-results.json)
are recorded separately; tint is never reintroduced automatically.

See [testing details](docs/TESTING.md), [theme authoring](docs/THEME-AUTHORING.md),
and [asset/font credits](docs/ASSET-CREDITS.md). Full-HD packages use native 2×2 font scaling (32px). Compact 1024×768 packages use
1×1 (16px), keeping firmware/help controls readable. Choose the compact preset
if the firmware cannot provide 1080p; font scaling does not adapt automatically
on firmware fallback. Spider-Man and both Batman artworks are intentionally
unchanged at the owner’s request and retain contrast/overlap warnings. Real hardware and real OS boot are untested.

## CI and publication

Every push/PR validates all packages and assets, runs isolated installer/browser
checks, and stages a website artifact. No path filter skips artwork changes.
A manual QEMU workflow retains VM evidence. Website publication is a separate
manual workflow requiring the literal `publish` approval input; its deployment
job depends on successful static, installer, browser and staging checks. Configure
the GitHub Pages environment's required reviewers for an additional review gate.
No merge, push, workflow dispatch or publication is performed by local builds.

## Licensing

Project code/docs: [MIT](LICENSE). Artwork: KADHIRAVANEG, **owner-confirmed**,
included with owner permission; no separate standard artwork license specified.
Native font is provided by Limine, with upstream notices copied into each theme.
Website Space Grotesk uses SIL OFL 1.1 with bundled notice. See
[credits](docs/ASSET-CREDITS.md); do not treat the project MIT license as a separate
artwork license.

## Zoro

The Zoro theme preserves the supplied green silhouette wallpaper as background.png.
Its active native-wallpaper.png relocates the quote to the lower-left using built-in
imagegen, keeping the OROJACKSON.COM source mark and clearing the native header. It uses black native text without tint.
Menu sample contrast passes at both resolutions; header/help sample minima can
fall below 4.5:1. The artwork creator and redistribution license are unverified;
the supplied file is not covered by the repository's code MIT license or the
owner-confirmed attribution for the earlier collection.
