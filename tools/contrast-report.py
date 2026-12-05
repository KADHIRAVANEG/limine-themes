#!/usr/bin/env python3
"""Measure artwork-dependent contrast without applying a terminal tint."""
import hashlib
import json
import sys
from pathlib import Path
from PIL import Image
from validate import contrast

ROOT=Path(__file__).resolve().parents[1]
themes=json.loads((ROOT/'themes.json').read_text())
runs=[]
for theme in themes:
    source=(ROOT/'themes'/theme['slug']/'theme.conf').read_text()
    config=dict(line.split(': ',1) for line in source.splitlines() if ': ' in line and not line.startswith('#'))
    margin=int(config['term_margin'])
    foreground=config['term_foreground']
    for width,height in [(1024,768),(1920,1080)]:
        cols=(width-2*margin)//9; rows=(height-2*margin)//16
        longest=max(map(len,theme['menu']['entries']))
        start=margin+(max(0,cols//2-(longest+6)//2-2)+3)*9
        top=margin+(rows//2-len(theme['menu']['entries'])//2)*16
        regions={'menu':[(start,top,start+(longest+2)*9,top+len(theme['menu']['entries'])*16)],
                 'help':[(margin+36,margin+48,margin+36+38*9,margin+64),(width-margin-37*9,margin+48,width-margin-18,margin+64)],
                 'branding':[(width//2-len(config['interface_branding'])*9//2,margin+16,width//2+(len(config['interface_branding'])*9+1)//2,margin+32)]}
        with Image.open(ROOT/theme['background']) as original:
            image=original.convert('RGB').resize((width,height))
        minima={}
        for name,boxes in regions.items():
            minimum=21.0
            for box in boxes:
                colors=image.crop(box).getcolors(width*height)
                for _,rgb in colors:
                    minimum=min(minimum,contrast(foreground,''.join(f'{c:02x}' for c in rgb)))
            minima[name]=round(minimum,2)
        runs.append({'slug':theme['slug'],'resolution':f'{width}x{height}','wallpaperSha256':hashlib.sha256((ROOT/theme['background']).read_bytes()).hexdigest(),
                     'configSha256':hashlib.sha256(source.encode()).hexdigest(),'minimumSampleRegionContrast':minima,
                     'regionsBelow4_5':[name for name,ratio in minima.items() if ratio<4.5],
                     'configuredReverseSelectionContrast':round(contrast(foreground,config['term_background'][2:]),2)})
report={'meaning':'Conservative checks over entire sample text rectangles, including pixels between glyphs. These are not glyph-by-glyph native readability certification. No tint is applied; low values require visual review/composition adjustments, not an automatic wash.',
        'ownerPreference':'Fully transparent terminal on every theme, matching Blueprint.', 'runs':runs}
output=json.dumps(report,indent=2)+'\n'
if '--check' in sys.argv:
    assert (ROOT/'docs/contrast-results.json').read_text()==output,'Contrast report stale; run python3 tools/contrast-report.py'
else:
    (ROOT/'docs/contrast-results.json').write_text(output)
flagged=sum(bool(r['regionsBelow4_5']) for r in runs)
print(f'Contrast measured: {len(runs)} theme/resolution combinations; {flagged} contain sample regions below 4.5:1. See docs/contrast-results.json; this is a measurement, not a readability pass.')
