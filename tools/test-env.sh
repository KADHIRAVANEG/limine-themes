#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
case "${1:-check}" in
 check) python3 tools/generate-presets.py --check; python3 tools/validate.py; python3 tools/contrast-report.py --check; python3 tests/manifest.py; python3 tests/installer.py ;;
 serve) python3 -m http.server "${2:-8000}" --bind 127.0.0.1 ;;
 snapshot) node tools/snapshot.cjs "${2:?theme required}" "${3:-1920x1080}" ;;
 qemu) python3 tools/qemu-test.py "${2:-thugs}" --interactive --firmware "${3:-bios}" --resolutions "${4:-1024x768}" ;;
 *) echo 'Usage: test-env.sh check|serve [port]|snapshot theme [resolution]|qemu [theme] [bios|uefi] [resolution]' >&2; exit 2 ;;
esac
