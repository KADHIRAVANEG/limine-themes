#!/usr/bin/env python3
"""Validate collection, native appearance options, encodings, metrics and credits."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from PIL import Image
from install import KEYS, key_of

ROOT = Path(__file__).resolve().parents[1]


def luminance(color):
    rgb = [int(color[i:i+2],16)/255 for i in (0,2,4)]
    linear = [c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in rgb]
    return sum(c*w for c,w in zip(linear,[.2126,.7152,.0722]))


def contrast(a,b):
    lo,hi=sorted([luminance(a),luminance(b)])
    return (hi+.05)/(lo+.05)


def validate(themes, root=ROOT):
    assert isinstance(themes,list) and len(themes)==21, 'Expected 21 themes'
    seen=set()
    for theme in themes:
        slug=theme['slug']
        assert re.fullmatch('[a-z0-9][a-z0-9_-]*',slug), 'Unsafe slug'
        assert slug not in seen, 'Duplicate slug'
        seen.add(slug)
        for key in ['title','tagline','tags','layoutLabel','background','backgroundSha256','menu','attribution','testing']:
            assert theme.get(key), f'{slug}: missing {key}'
        assert all(isinstance(tag,str) and re.fullmatch('[a-z0-9-]+',tag) for tag in theme['tags'])
        folder=root/'themes'/slug
        assert folder.is_dir() and not folder.is_symlink()
        assert not any(p.is_symlink() for p in folder.rglob('*')), f'{slug}: symlink'
        background=root/theme['background']
        assert background.parent==folder and background.is_file(), f'{slug}: background reference'
        assert hashlib.sha256(background.read_bytes()).hexdigest()==theme['backgroundSha256'],f'{slug}: changed original artwork'
        if 'originalBackground' in theme:
            original=root/theme['originalBackground']
            assert original.parent==folder and original.is_file(),f'{slug}: missing preserved original'
            assert hashlib.sha256(original.read_bytes()).hexdigest()==theme['originalBackgroundSha256'],f'{slug}: modified preserved original'
        with Image.open(background) as image:
            assert image.format in ('PNG','JPEG','BMP'),f'{slug}: unsupported image format'
            image.verify()
        text=(folder/'theme.conf').read_text()
        config={}
        for line in text.splitlines():
            if not line.strip() or line.startswith('#'):
                continue
            key=key_of(line)
            assert key in KEYS,f'{slug}: unsupported/non-appearance option {line}'
            assert key not in config,f'{slug}: duplicate option'
            config[key]=line.split(':',1)[1].strip()
        assert config['wallpaper']==f'boot():/limine-themes/{slug}/{background.name}'
        assert config['wallpaper_style']=='stretched'
        assert config['term_font_scale']=='1x1' and config['term_font_spacing']=='1'
        assert 'term_font' not in config,'External font requires CP437 validation'
        assert config.get('interface_help_hidden','no')=='no','Navigation instructions must remain visible'
        assert config['term_margin']=='32' and config['term_margin_gradient']=='0'
        for key in ['term_foreground','term_foreground_bright','term_background_bright']:
            assert re.fullmatch('[0-9a-fA-F]{6}',config[key]),f'{slug}: bad color'
        assert re.fullmatch('[0-9a-fA-F]{8}',config['term_background'])
        for key in ['term_palette','term_palette_bright']:
            assert re.fullmatch('[0-9a-fA-F]{6}(;[0-9a-fA-F]{6}){7}',config[key])
        # Check both wallpaper extremes: dark-text themes use a light surface.
        assert int(config['term_background'][:2],16)>=0x70,f'{slug}: excessive terminal wash opacity'
        alpha=int(config['term_background'][:2],16)/255
        bg=config['term_background'][2:]
        extremes=[''.join(f'{round(int(bg[i:i+2],16)*(1-alpha)+channel*alpha):02x}' for i in (0,2,4)) for channel in [0,255]]
        palette=config['term_palette'].split(';')
        if slug=='blueprint':
            # The centered native artwork deliberately reserves these regions.
            # Check actual image pixels at both modes rather than washing out all art.
            assert len(theme['menu']['entries'])<=5, 'Recheck Blueprint socket geometry for additional entries'
            with Image.open(background) as original:
                for width,height in [(1024,768),(1920,1080)]:
                    image=original.convert('RGB').resize((width,height))
                    boxes=[(68,80,500,96),(width//2-110,48,width//2+110,64),
                           (width-32-37*9,80,width-50,96),
                           (int(width*.39),int(height*.44),int(width*.61),int(height*.57))]
                    for box in boxes:
                        colors=image.crop(box).getcolors(width*height)
                        for _,rgb in colors:
                            color=''.join(f'{round(int(bg[i*2:i*2+2],16)*(1-alpha)+c*alpha):02x}' for i,c in enumerate(rgb))
                            assert contrast(config['term_foreground'],color)>=4.5, f'{slug}: reserved text region contrast'
                            assert contrast(palette[6],color)>=4.5, f'{slug}: reserved help region contrast'
        else:
            assert min(contrast(config['term_foreground'],color) for color in extremes)>=4.5,f'{slug}: unselected contrast'
            for key in ['interface_help_colour','interface_branding_colour']:
                assert re.fullmatch('[0-7]',config[key])
                assert min(contrast(palette[int(config[key])],color) for color in extremes)>=4.5,f'{slug}: help/branding contrast'
        assert contrast(config['term_foreground'],bg)>=4.5,f'{slug}: reverse selection contrast'
        entries=theme['menu']['entries']
        assert isinstance(entries,list) and entries and all(isinstance(e,str) and e.isascii() and len(e)<60 for e in entries)
        selected=theme['menu']['selected']
        assert type(selected) is int and 0<=selected<len(entries),f'{slug}: selected index'
        for width,height in [(1024,768),(1920,1080)]:
            cols=(width-64)//9; rows=(height-64)//16
            # Native menu reserves three prefix cells and one pad cell on each side, no icons.
            assert max(map(len,entries))+5<=cols,f'{slug}: entry clipped'
            assert len(config['interface_branding'])<=cols,f'{slug}: branding clipped'
            assert cols>=80 and rows-8>=5,f'{slug}: help/menu clipped'
        artwork=theme['attribution']['artwork']
        assert artwork['author']=='KADHIRAVANEG' and artwork['status']=='owner-confirmed'
        assert (folder/'CREDITS.txt').is_file()
        notice=root/theme['attribution']['font']['notice']
        assert notice.parent==folder and notice.is_file(),f'{slug}: font notice missing'
        assert isinstance(theme['testing']['runs'],list)
    assert seen=={p.name for p in (root/'themes').iterdir() if p.is_dir()},'Directory/manifest disagreement'
    assert (root/'fonts/licenses/SpaceGrotesk-OFL.txt').is_file()
    return len(seen)


if __name__=='__main__':
    try:
        count=validate(json.loads((ROOT/'themes.json').read_text()))
        subprocess.run(['node',str(ROOT/'tools/generate-catalog.mjs'),'--check'],check=True)
        print(f'VERDICT: PASS — {count} packages; assets, contrast, metrics, notices and catalog')
    except (AssertionError,KeyError,ValueError,subprocess.CalledProcessError) as error:
        print(f'VERDICT: FAIL — {error}',file=sys.stderr)
        sys.exit(1)
