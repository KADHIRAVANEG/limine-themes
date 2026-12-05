#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
revision=7a9013f305de0bea1f6310e76e7baba30499fef0
if [[ ! -d artifacts/vendor/limine ]]; then
 mkdir -p artifacts/vendor
 git clone --depth 1 --branch v10.8.5-binary https://github.com/Limine-Bootloader/Limine.git artifacts/vendor/limine
fi
[[ "$(git -C artifacts/vendor/limine rev-parse HEAD)" == "$revision" ]] || { echo 'Wrong Limine revision' >&2; exit 1; }
make -C artifacts/vendor/limine
