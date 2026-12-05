#!/usr/bin/env python3
"""Derive the compact native preset from each theme's full-HD source."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
for folder in sorted((ROOT/'themes').iterdir()):
    if not folder.is_dir():
        continue
    source=(folder/'theme.conf').read_text()
    compact=source.replace('term_font_scale: 2x2','term_font_scale: 1x1').replace('interface_resolution: 1920x1080','interface_resolution: 1024x768')
    path=folder/'compact.conf'
    if '--check' in sys.argv:
        assert path.read_text()==compact,f'{folder.name}: compact preset stale'
    else:
        path.write_text(compact)
print('VERDICT: PASS — compact native presets fresh' if '--check' in sys.argv else 'Generated 21 compact native presets')
