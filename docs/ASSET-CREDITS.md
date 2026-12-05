# Asset credits

Artwork: **KADHIRAVANEG**, owner-confirmed attribution on 2026-12-05. All 21
original backgrounds are unchanged copies of the local grub-themes originals, distributed
with owner permission. No separate standard artwork license was specified;
project MIT licensing must not be presented as an invented artwork license.
`themes.json` records original SHA-256 hashes and attribution per package.

Code and website layout are adapted from the MIT-licensed
[grub-themes](https://github.com/KADHIRAVANEG/grub-themes), local main revision
`9bb2910ca41a8812a84431d5987e770c953b9ff1`. Its upstream LICENSE is the same owner's
MIT notice and is retained at the repository root.

The reference `docs/ASSET-CREDITS.md` and `fonts/licenses/index.json` were inspected.
`tools/reference-metadata.json` retains the reference's theme metadata and font
notice inventory for migration traceability; PF2 assets are **not** distributed
or loaded. No historical PF2 conversion ancestry is claimed.

Native font: built-in Limine 10.8.5 terminal font, provided by the existing
bootloader, not an independently converted font asset. Each distributed theme
contains `LIMINE-LICENSE` and `CREDITS.txt`. Limine binaries are downloaded only
into ignored VM tooling artifacts; upstream license is retained there too.

Website UI: Space Grotesk TTF copied unchanged from the local reference,
SIL OFL 1.1, bundled notice at `fonts/licenses/SpaceGrotesk-OFL.txt`. Other reference
TTF families are not needed or shipped. Browser terminal text uses the user's
monospace fallback and remains labeled approximate.

Blueprint additionally includes native-wallpaper.png, an AI-assisted centered
adaptation created with the built-in imagegen tool on 2026-12-05. It removes GRUB
text and the off-center menu box. The original background.png remains unchanged.
The prompt and tool are recorded in blueprint-image-prompt.txt. This derived asset
is identified separately and does not inherit an invented standard artwork license.
Gas Station, Street and Omnitrix now select clean original artwork; previous UI
variants are preserved unchanged for provenance.

Sixteen additional native subject-placement variants were generated with the
built-in imagegen tool for the owner-requested left/right/bottom compositions.
Every original background remains unchanged alongside native-wallpaper.png.
Exact prompts, output paths and positions are in native-artwork-prompts.json.
These AI-assisted adaptations are separately identified in each package's
CREDITS.txt and themes.json; no standard artwork license is invented.
The Spider-Man and two Batman edits were rejected by the image tool, and the
owner chose to retain those three originals unchanged rather than use a script.
