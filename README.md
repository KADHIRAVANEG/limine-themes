# Limine Themes

A collection of themes and visual customizations for the [Limine bootloader](https://github.com/Limine-Bootloader/Limine), inspired by [grub-themes](https://github.com/KADHIRAVANEG/grub-themes).

Make the first screen of your machine feel like your own. This project will bring a consistent workflow for creating, previewing, testing, and installing native Limine themes.

> **Status: initial repository setup.** Theme packages, the preview website, installer, and automated tests are planned. No installable themes are included yet.

## Reference project

**For reference, look at [grub-themes](https://github.com/KADHIRAVANEG/grub-themes).** It is the reference for this repository's organization, theme gallery, preview interactions, installer safeguards, and QEMU testing workflow.

The local reference checkout is `~/Projects/grub-themes`; this repository lives at `~/Projects/limine-themes`.

Use that project as a design and engineering reference. Limine themes must use Limine's own configuration and supported styling options; GRUB's `theme.txt` files are not drop-in Limine themes. Adapt each composition to the bootloader instead of promising identical layouts.

## Planned features

- **Native theme packages:** Limine configurations, backgrounds, color palettes, and any required supporting assets.
- **Preview gallery:** search, style filters, light/dark website modes, and theme details.
- **Interactive previews:** keyboard navigation, a rotating featured theme, and a clear distinction between browser approximations and actual bootloader output.
- **Safe installation:** preflight checks, configuration backups, staged file updates, rollback on failure, and restore/uninstall support.
- **QEMU testing:** isolated bootloader rendering and navigation checks at multiple resolutions, covering BIOS and UEFI where supported.
- **Validation:** configuration checks, asset references, readability, catalog freshness, and license notices.

## Development principles

1. Treat native Limine configuration as the source of truth for each theme.
2. Keep supplied background artwork unchanged; add supporting artwork separately when the bootloader supports it.
3. Check actual Limine output in QEMU before claiming a browser preview is faithful.
4. Keep text and selection states readable at the resolutions a theme claims to support.
5. Test installers against disposable filesystems before touching a host bootloader.
6. Preserve unrelated boot entries and user configuration.
7. Bundle font and artwork attribution and applicable notices with distributed assets.
8. Describe implemented behavior honestly; do not label planned features as working.

## Getting started

Clone the repository:

```bash
git clone https://github.com/KADHIRAVANEG/limine-themes.git
cd limine-themes
```

For the reference implementation:

```bash
git clone https://github.com/KADHIRAVANEG/grub-themes.git
```

There is no installation command for this project yet. Theme and installer instructions will be added when their implementations have been tested.

## Planned repository structure

The following is the intended structure, not a list of files already implemented:

```text
limine-themes/
├── README.md
├── LICENSE
├── themes.json                 # Theme metadata and attribution
├── themes/
│   └── <theme>/                # Native configuration and theme assets
├── index.html                  # Preview gallery
├── styles.css
├── app.js
├── tools/                      # Catalog, preview, and QEMU tooling
├── tests/                      # Configuration, asset, and installer checks
└── docs/                       # Authoring, installation, and test guidance
```

## Roadmap

- [ ] Verify native styling capabilities against the targeted Limine version.
- [ ] Build and test one reference theme in an isolated QEMU VM.
- [ ] Establish a theme manifest and document the package format.
- [ ] Adapt selected backgrounds and compositions from `grub-themes`.
- [ ] Build the source-driven preview website.
- [ ] Add asset validation and reproducible VM screenshots.
- [ ] Implement and test installer backup, rollback, and restore behavior.
- [ ] Publish a tested initial theme collection.

## Contributing

Bug reports, theme ideas, and contributions are welcome. Include the Limine version, firmware mode, display resolution, and screenshots when reporting rendering issues. For new artwork or fonts, include source and license information.

Start by reviewing the [grub-themes reference](https://github.com/KADHIRAVANEG/grub-themes) and the [official Limine documentation](https://github.com/Limine-Bootloader/Limine).

## Author

**KADHIRAVANEG** — Kadhiravan E.G.

- [GitHub](https://github.com/KADHIRAVANEG)
- [GRUB theme collection](https://github.com/KADHIRAVANEG/grub-themes)

## License

Project code and documentation are available under the [MIT License](LICENSE). Artwork, fonts, and other third-party assets retain their applicable licenses and must include their own notices when added.
