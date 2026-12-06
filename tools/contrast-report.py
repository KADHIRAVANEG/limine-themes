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
    for width,height in [(1024,768),(1920,1080)]:
        preset='compact.conf' if width==1024 else 'theme.conf'
        source=(ROOT/'themes'/theme['slug']/preset).read_text()
        config=dict(line.split(': ',1) for line in source.splitlines() if ': ' in line and not line.startswith('#'))
        margin=int(config['term_margin']);foreground=config['term_foreground']
        sx,sy=map(int,config['term_font_scale'].split('x'));cw=9*sx;ch=16*sy
        cols=(width-2*margin)//cw; rows=(height-2*margin)//ch
        longest=max(map(len,theme['menu']['entries']))
        start=margin+(max(0,cols//2-(longest+6)//2-2)+3)*cw
        top=margin+(rows//2-len(theme['menu']['entries'])//2)*ch
        regions={'menu':[(start,top,start+(longest+2)*cw,top+len(theme['menu']['entries'])*ch)],
                 'help':[(margin+4*cw,margin+3*ch,margin+4*cw+38*cw,margin+4*ch),(width-margin-37*cw,margin+3*ch,width-margin-2*cw,margin+4*ch)],
                 'branding':[(width//2-len(config['interface_branding'])*cw//2,margin+ch,width//2+(len(config['interface_branding'])*cw+1)//2,margin+2*ch)]}
        with Image.open(ROOT/theme['background']) as original:
            image=original.convert('RGB').resize((width,height))
        transparency=int(config['term_background'][:2],16)/255
        background=tuple(int(config['term_background'][i:i+2],16) for i in (2,4,6))
        minima={}
        for name,boxes in regions.items():
            minimum=21.0
            for box in boxes:
                colors=image.crop(box).getcolors(width*height)
                for _,rgb in colors:
                    blended=tuple(round(c*transparency+b*(1-transparency)) for c,b in zip(rgb,background))
                    minimum=min(minimum,contrast(foreground,''.join(f'{c:02x}' for c in blended)))
            minima[name]=round(minimum,2)
        runs.append({'slug':theme['slug'],'resolution':f'{width}x{height}','wallpaperSha256':hashlib.sha256((ROOT/theme['background']).read_bytes()).hexdigest(),
                     'configSha256':hashlib.sha256(source.encode()).hexdigest(),'minimumSampleRegionContrast':minima,
                     'regionsBelow4_5':[name for name,ratio in minima.items() if ratio<4.5],
                     'configuredReverseSelectionContrast':round(contrast(foreground,config['term_background'][2:]),2)})
selection=json.loads((ROOT/'docs/collection-selection.json').read_text())
deferred=set(selection.get('unchangedArtworkByOwnerRequest',[]))|set(selection.get('originalArtworkWithMinimalTint',[]))|set(selection.get('originalArtworkContrastWarnings',[]))
unexpected=[r for r in runs if r['regionsBelow4_5'] and r['slug'] not in deferred]
assert not unexpected,'Unexpected contrast regressions outside owner-deferred artwork: '+str([(r['slug'],r['resolution']) for r in unexpected])
report={'deferredOverlapThemes':sorted(deferred),'meaning':'Conservative checks over entire sample text rectangles, including pixels between glyphs. These are not glyph-by-glyph native readability certification. Configured native tint is included in the sample calculation. Low values are warnings requiring visual review; subtle tint is not a readability guarantee.',
        'ownerPreference':'Five unchanged originals use approximately 15% native black tint; all other themes remain transparent. Original artwork can retain low-contrast areas.', 'runs':runs}
output=json.dumps(report,indent=2)+'\n'
if '--check' in sys.argv:
    assert (ROOT/'docs/contrast-results.json').read_text()==output,'Contrast report stale; run python3 tools/contrast-report.py'
else:
    (ROOT/'docs/contrast-results.json').write_text(output)
flagged=sum(bool(r['regionsBelow4_5']) for r in runs)
print(f'Contrast measured: {len(runs)} theme/resolution combinations; {flagged} contain sample regions below 4.5:1. See docs/contrast-results.json; this is a measurement, not a readability pass.')
