#!/usr/bin/env python3
"""Create labeled contact sheets from full QEMU menus, grouped by firmware/resolution."""
import json
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parents[1]
runs=json.loads((ROOT/'artifacts/qemu/runs.json').read_text())
active={t['slug'] for t in json.loads((ROOT/'themes.json').read_text())}
runs=[run for run in runs if run['slug'] in active]
for firmware in ['bios','uefi']:
    for resolution in ['1920x1080','1024x768']:
        selected=sorted([r for r in runs if r['firmware']==firmware and r['resolution']==resolution and r['entries']==5],key=lambda r:r['slug'])
        width=384; height=216 if resolution=='1920x1080' else 288
        sheet=Image.new('RGB',(width*4,(height+24)*((len(selected)+3)//4)),'#242424')
        draw=ImageDraw.Draw(sheet)
        for index,run in enumerate(selected):
            x=index%4*width;y=index//4*(height+24)
            draw.text((x+5,y+5),run['slug'],fill='white')
            with Image.open(ROOT/run['screenshot']) as source:
                sheet.paste(source.resize((width,height)),(x,y+24))
        path=ROOT/f'artifacts/qemu/contact-{firmware}-{resolution}.jpg'
        sheet.save(path,quality=90)
        print(path)
