#!/usr/bin/env python3
"""Historical command name; now verifies originals without re-importing retired themes."""
import argparse
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('reference',type=Path)
args=parser.parse_args()
for theme in json.loads((ROOT/'themes.json').read_text()):
    # Blueprint's active wallpaper is a separate native adaptation.
    paths=[theme.get('originalBackground',theme['background'])]
    if theme['slug']!='blueprint':
        paths.append(theme['background'])
    for name in set(paths):
        path=ROOT/name
        assert path.read_bytes()==(args.reference/theme['slug']/path.name).read_bytes(),name
print('VERDICT: PASS — retained original artwork matches read-only reference; no import or mutation')
