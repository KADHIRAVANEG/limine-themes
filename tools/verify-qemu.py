#!/usr/bin/env python3
"""Verify retained QEMU evidence and export its reproducible index."""
import hashlib
import json
from pathlib import Path
import subprocess
from PIL import Image, ImageChops
ROOT=Path(__file__).resolve().parents[1]
themes=json.loads((ROOT/'themes.json').read_text())
runs=json.loads((ROOT/'artifacts/qemu/runs.json').read_text())
runs=[r for r in runs if r['slug'] in {t['slug'] for t in themes}]
expected={(t['slug'],fw,res,5) for t in themes for fw in ['bios','uefi'] for res in ['1024x768','1920x1080']}
expected|={('miku',fw,res,70) for fw in ['bios','uefi'] for res in ['1024x768','1920x1080']}
assert {(r['slug'],r['firmware'],r['resolution'],r['entries']) for r in runs}==expected,'Incomplete capture matrix'
for run in runs:
    path=ROOT/run['screenshot']
    changed=path.with_name(path.stem+'-selected.png')
    assert hashlib.sha256(path.read_bytes()).hexdigest()==run['sha256'],'Changed evidence'
    with Image.open(path) as first,Image.open(changed) as second:
        assert first.size==second.size==tuple(map(int,run['resolution'].split('x'))),'Wrong resolution'
        bbox=ImageChops.difference(first.convert('RGB'),second.convert('RGB')).getbbox()
        assert bbox,'No selection change'
        if run['entries']==5:
            assert bbox[1]>first.height*.3 and bbox[3]<first.height*.7,'Change outside central menu'
    run['selectedSha256']=hashlib.sha256(changed.read_bytes()).hexdigest()
    wallpaper=next(theme['background'] for theme in themes if theme['slug']==run['slug'])
    assert run.get('wallpaperSha256')==hashlib.sha256((ROOT/wallpaper).read_bytes()).hexdigest(),'Stale artwork capture; rerun QEMU'
    assert run['configSha256']==hashlib.sha256((ROOT/run.get('configFile',f'themes/{run["slug"]}/theme.conf')).read_bytes()).hexdigest(),'Stale native capture; rerun QEMU'
    review=json.loads((ROOT/'docs/visual-review.json').read_text())
    run['visualReview']=any(item['screenshot']==run['screenshot'] and item['sha256']==run['sha256'] for item in review['fullSize'])
    matching=[item for item in review['fullSize'] if item['screenshot']==run['screenshot'] and item['sha256']==run['sha256']]
    run['visualFindings']=[item['finding'] for item in matching]
    run['reviewScope']='full-size screenshot' if run['visualReview'] else 'captured; consult hash-matched contact-sheet review separately'
review=json.loads((ROOT/'docs/visual-review.json').read_text())
reviewed_sheets=[item for item in review['contactSheets'] if (ROOT/item['path']).exists() and hashlib.sha256((ROOT/item['path']).read_bytes()).hexdigest()==item['sha256']]
report={'limine':'10.8.5','binaryCommit':'7a9013f305de0bea1f6310e76e7baba30499fef0','meaning':'Native menus and changed selections; no installed OS boot certified.','qemu':subprocess.check_output(['qemu-system-x86_64','--version'],text=True).splitlines()[0],'graphics':'std VGA; TCG; temporary hybrid ISO; no host disks; networking disabled','captureCount':len(runs),'contactSheetReview':{'matchingReviewedSheets':len(reviewed_sheets),'date':'2026-12-05','scope':'Hash-matched sheets were inspected for missing menus, obvious clipping and contrast; unmatched recaptures need review. Small contact-sheet text is not a full-size readability audit.','findings':review.get('summary','Consult per-image findings; capture does not certify readability.')},'runs':runs}
(ROOT/'docs/qemu-results.json').write_text(json.dumps(report,indent=2)+'\n')
for theme in themes:
    theme['testing']['runs']=[r for r in runs if r['slug']==theme['slug'] and r['entries']==5]
(ROOT/'themes.json').write_text(json.dumps(themes,indent=2)+'\n')
print(f'VERDICT: PASS — {len(runs)} exact-resolution framebuffer/selection pairs; capture and review scope recorded separately')
