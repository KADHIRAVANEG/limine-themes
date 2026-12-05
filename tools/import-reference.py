#!/usr/bin/env python3
"""Reproduce the initial collection from a read-only local GRUB checkout."""
import argparse
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('reference',type=Path)
args = parser.parse_args()
source = json.loads((ROOT/'tools/reference-metadata.json').read_text())
base = (ROOT/'themes/miku/theme.conf').read_text().replace('term_font_scale: 2x2','term_font_scale: 1x1')
manifest = []
for theme in source:
    slug = theme['slug']
    folder = ROOT/'themes'/slug
    folder.mkdir(parents=True,exist_ok=True)
    original = args.reference/theme['background'].removeprefix('./')
    background = folder/original.name
    if not background.exists():
        shutil.copyfile(original,background)
    assert background.read_bytes() == original.read_bytes()
    accent = theme['palette'][1].lstrip('#')
    # Ensure branding/help contrast against opaque near-black terminal surface.
    values = [int(accent[i:i+2],16)/255 for i in (0,2,4)]
    luminance = sum(c*w for c,w in zip(values,[.2126,.7152,.0722]))
    if luminance < .5:
        accent = theme['palette'][2].lstrip('#')
        values = [int(accent[i:i+2],16)/255 for i in (0,2,4)]
        if sum(c*w for c,w in zip(values,[.2126,.7152,.0722])) < .5:
            accent = 'eeeeee'
    config = base.replace('miku/background.png',f'{slug}/{background.name}').replace('Miku / Limine',f'{theme["title"]} / Limine').replace('86f6ff',accent)
    (folder/'theme.conf').write_text(config)
    (folder/'CREDITS.txt').write_text('Artwork: KADHIRAVANEG (owner-confirmed, 2026-12-05).\nOriginal background bytes preserved from local grub-themes. Included with owner permission; no separate standard artwork license specified.\nFont: built-in Limine 10.8.5 terminal font; no GRUB PF2 files distributed.\nSee LIMINE-LICENSE for upstream license.\n')
    shutil.copyfile(ROOT/'docs/LIMINE-LICENSE',folder/'LIMINE-LICENSE')
    manifest.append({'slug':slug,'title':theme['title'],'tagline':json.loads((ROOT/'tools/native-descriptions.json').read_text())[slug],'tags':[tag for tag in theme['tags'] if tag not in ['horizontal','maintenance']],'layoutLabel':'Native centered terminal','background':f'themes/{slug}/{background.name}','backgroundSha256':hashlib.sha256(background.read_bytes()).hexdigest(),'menu':{'entries':['Arch Linux','Advanced options','Ubuntu 24.04 LTS','Windows Boot Manager','UEFI Firmware'],'selected':0},'attribution':{'artwork':{'author':'KADHIRAVANEG','status':'owner-confirmed','date':'2026-12-05','license':'Owner permission; no separate standard artwork license specified.'},'font':{'family':'Limine built-in 8x16','notice':f'themes/{slug}/LIMINE-LICENSE'}},'testing':{'runs':[]}})
(ROOT/'themes.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(f'Imported {len(manifest)} native packages; background bytes unchanged')
