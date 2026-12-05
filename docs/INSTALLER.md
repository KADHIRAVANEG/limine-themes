# Installation and recovery

This is an appearance installer for an **existing Limine 10.8.5 installation**.
It never runs `bios-install`, enrolls hashes, writes boot sectors, replaces EFI
executables, changes NVRAM, or generates machine boot entries. Python 3 and Bash
are required; image dependencies are bundled. Pillow/Node are development-only.
Read the package configuration before running code with root privileges.

```sh
./install.sh --list
sudo ./install.sh miku                  # full-HD large text
sudo ./install.sh --resolution 1024x768 miku # compact text
sudo ./install.sh --config /boot/limine/limine.conf miku
sudo ./install.sh --uninstall
sudo ./install.sh --restore
sudo ./install.sh --uninstall --purge
```

Discovery examines `/boot/limine/limine.conf`, `/boot/limine.conf`,
`/limine/limine.conf`, `/limine.conf`, and EFI-adjacent candidates under `/boot/efi/EFI`,
`/efi/EFI`, and `/boot/EFI`. Multiple candidates fail closed. With unusual mounts,
firmware paths or a config shadowed by another candidate, verify the file Limine
actually loads and pass `--config` explicitly. SMBIOS-provided configs and configs
using macro assignments need manual integration. Config hash enrollment/Secure
Boot policies may reject a changed config; this tool does not enroll or sign it.

The containing filesystem mount is detected for `boot():` paths. An explicit
`--boot-root /boot` overrides it when needed. It must contain the selected config.
Options are absolute target paths, not repository paths. Separate mounted `/boot`
and ESP filesystems must be mounted before installing. Check the resulting URI
before rebooting; unusual bind mounts and firmware partition selection require
manual confirmation on that machine.

## Exact changes

Next to the selected `limine.conf`, the installer creates:

- `.limine-themes.lock`: exclusive advisory lock against concurrent installers.
- `.limine-themes/original.conf`: exact first-run backup, never overwritten.
- `.limine-themes/recovery-…/`: config before/after and transaction information
  while an operation is in progress; retained if rollback fails.
- `limine-themes/<slug>-<content-hash>/`: immutable package assets and notices.

The default full-HD preset requests 1920×1080 with 32-pixel native text.
`--resolution 1024x768` selects generated compact.conf with 16-pixel text.
The interface_resolution option is managed and restored with the appearance
block. Select compact when firmware cannot supply 1080p; fallback resolutions
do not automatically reduce font scale.

Appearance options in the existing config become reversible
`# limine-themes saved: …` lines. A single marked native appearance block is
prepended. Switching replaces that block rather than stacking conflicting
options; original appearance lines are restored before each replacement.
Unrelated entries and settings retain their original text. Config publication
uses a same-directory temporary file, fsync, and atomic rename. Assets are copied
and byte-verified before activation; existing modified generations fail closed.
Free space is checked for staging and recovery. Package values, duplicate options,
wallpaper hashes and required notices are checked before activation. Symlink paths, config hard links,
unsafe IDs, invalid arguments and non-appearance package options are rejected.
Run from a trusted checkout and a trusted, administrator-controlled boot tree;
this is not a defense against another privileged process modifying files.

`--uninstall` removes the managed block and restores saved appearance lines,
keeping entry edits added since installation. `--restore` restores the **entire
original configuration**, including its original boot entries; subsequent edits
to the config will be lost. Assets remain by default for safe recovery.

`--purge` is allowed only with restore/uninstall. It removes only recognized
managed generations with no textual reference in the resulting active config or
original backup. Macros or unresolved recovery snapshots disable deletion.
Unknown files/directories are retained. Switched generations are intentionally
retained until this explicit cleanup; there are no active conflicting settings.
References in arbitrary external configs are outside this tool's ownership:
retain assets if other config files also use them.

## Failure recovery

Copy/configuration errors restore the pre-transaction config and remove newly
activated assets. If rollback itself fails, both config snapshots and all assets
are kept, and the error prints the recovery directory. Inspect
`transaction.json`, `config.before`, and `config.after` before manually copying the
correct config back. Keep the matching assets until you have checked every path.
Power loss or SIGKILL may leave a recovery journal/staging directory: recover
manually using the same snapshots. This tool does not promise power-loss atomicity
across assets and config as a combined transaction.

Tests always invoke `--root /absolute/disposable/directory`; `/` is refused.
No host path is used for config/assets in this mode. Fault hooks
`LIMINE_TEST_FAIL=copy,config,after-config,rollback` work only with `--root`.
Do not point `--root` at a real boot filesystem. Development and CI never invoke
a real installation.
