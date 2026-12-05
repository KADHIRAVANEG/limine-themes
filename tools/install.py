#!/usr/bin/env python3
"""Transactional appearance installer. Never writes bootloader binaries or firmware."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import sys
import tempfile

REPO = Path(__file__).resolve().parents[1]
BEGIN = '# BEGIN limine-themes\n'
END = '# END limine-themes\n'
SAVED = '# limine-themes saved: '
KEYS = {'interface_resolution', 'wallpaper', 'wallpaper_style', 'backdrop', 'interface_branding',
        'interface_branding_colour', 'interface_branding_color', 'interface_help_colour',
        'interface_help_color', 'interface_help_hidden', 'term_font', 'term_font_size',
        'term_font_scale', 'term_font_spacing', 'term_palette', 'term_palette_bright',
        'term_background', 'term_foreground', 'term_background_bright',
        'term_foreground_bright', 'term_margin', 'term_margin_gradient'}


def failpoint(name, sandbox):
    if sandbox and name in os.environ.get('LIMINE_TEST_FAIL', '').split(','):
        raise OSError(f'injected {name} failure')


def safe_path(path, root):
    path = Path(os.path.abspath(path))
    if not path.is_relative_to(root):
        raise ValueError(f'Path outside root: {path}')
    for item in [path, *path.parents]:
        if item.is_symlink():
            raise ValueError(f'Symlink path refused: {item}')
        if item == root:
            break
    return path


def unmanage(text):
    if text.count(BEGIN) != text.count(END) or text.count(BEGIN) > 1:
        raise ValueError('Malformed managed block; recover manually')
    if BEGIN not in text:
        return text
    if BEGIN in text:
        start, end = text.index(BEGIN), text.index(END)
        if end < start:
            raise ValueError('Malformed managed block order')
        text = text[:start] + text[end + len(END):]
    return ''.join(line[len(SAVED):] if line.startswith(SAVED) else line for line in text.splitlines(keepends=True))


def key_of(line):
    match = re.match(r'^\s*([a-zA-Z_]+)\s*:', line)
    return match[1].lower() if match else None


def validate_fragment(text):
    values = {}
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        key = key_of(line)
        if key not in KEYS or key in values:
            raise ValueError('Theme contains non-appearance or duplicate options')
        value = line.split(':',1)[1].strip()
        if not value or any(ord(c)<32 for c in value):
            raise ValueError('Invalid appearance value')
        values[key] = value
    for key in ['term_foreground','term_foreground_bright','term_background_bright']:
        if not re.fullmatch('[0-9a-fA-F]{6}',values.get(key,'')):
            raise ValueError('Invalid terminal color')
    if not re.fullmatch('[0-9a-fA-F]{8}',values.get('term_background','')):
        raise ValueError('Invalid terminal background')
    if not (values['term_background'].lower().startswith('ff') or values['term_background'].lower()=='d9000000'):
        raise ValueError('Unsupported terminal tint; only transparent or subtle black is supported')
    for key in ['term_palette','term_palette_bright']:
        if not re.fullmatch('[0-9a-fA-F]{6}(;[0-9a-fA-F]{6}){7}',values.get(key,'')):
            raise ValueError('Invalid terminal palette')
    for key in ['interface_help_colour','interface_branding_colour']:
        if not re.fullmatch('[0-7]',values.get(key,'')):
            raise ValueError('Invalid interface color')
    if (values.get('interface_resolution'),values.get('term_font_scale')) not in [('1920x1080','2x2'),('1024x768','1x1')] or values.get('term_font_spacing')!='1':
        raise ValueError('Unverified font metrics; validate and update installer first')
    if values.get('term_margin')!='32' or values.get('term_margin_gradient')!='0':
        raise ValueError('Unverified terminal margins')
    if values.get('wallpaper_style')!='stretched' or not values.get('interface_branding'):
        raise ValueError('Unverified wallpaper style or missing branding')
    return values


def atomic_write(path, data, mode=0o644):
    descriptor, temporary = tempfile.mkstemp(prefix='.limine-write-', dir=path.parent)
    try:
        with os.fdopen(descriptor, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temporary, mode)
        os.replace(temporary, path)
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('theme', nargs='?')
    parser.add_argument('--resolution',choices=['1920x1080','1024x768'],default='1920x1080',help='Full-HD large text or compact preset')
    parser.add_argument('--root', type=Path, help='Disposable test root; all target paths isolated here')
    parser.add_argument('--config', help='Absolute path within target root, e.g. /boot/limine/limine.conf')
    parser.add_argument('--boot-root', help='Filesystem mount containing config; absolute path within target root')
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument('--restore', action='store_true', help='Restore exact original config backup')
    actions.add_argument('--uninstall', action='store_true', help='Remove managed appearance, preserving later entry edits')
    actions.add_argument('--list', action='store_true')
    parser.add_argument('--purge', action='store_true', help='With uninstall/restore: remove unreferenced managed generations')
    args = parser.parse_args()
    manifest = json.loads((REPO / 'themes.json').read_text())
    slugs = {t['slug'] for t in manifest}
    if args.list:
        print('\n'.join(sorted(slugs)))
        return
    if args.theme and (not re.fullmatch(r'[a-z0-9][a-z0-9_-]*', args.theme) or args.theme not in slugs):
        parser.error('Invalid or unknown theme identifier')
    if bool(args.theme) == bool(args.restore or args.uninstall):
        parser.error('Choose a theme OR --restore OR --uninstall')
    if args.purge and not (args.restore or args.uninstall):
        parser.error('--purge requires --restore or --uninstall')
    sandbox = args.root is not None
    if sandbox:
        if not args.root.is_absolute() or args.root == Path('/') or args.root.is_symlink() or not args.root.is_dir():
            parser.error('--root must be an existing absolute disposable directory, never /')
        root = args.root.resolve()
    else:
        root = Path('/')
        if os.geteuid() != 0:
            parser.error('Real installation requires root privileges')
    def target(value):
        if not value.startswith('/') or '..' in Path(value).parts or any(c in value for c in '\n\r\x00'):
            raise ValueError('Target paths must be absolute without ..')
        return safe_path(root / value.lstrip('/'), root)
    if args.config:
        config = target(args.config)
    else:
        candidates = [target(p) for p in ['/boot/limine/limine.conf','/boot/limine.conf','/limine/limine.conf','/limine.conf','/boot/efi/EFI/BOOT/limine.conf','/efi/EFI/BOOT/limine.conf']]
        # Find EFI-adjacent candidates as well, never select silently among multiple configs.
        for prefix in ['/boot/efi/EFI','/efi/EFI','/boot/EFI']:
            directory = target(prefix)
            if directory.is_dir():
                candidates += [safe_path(p,root) for p in directory.glob('*/limine.conf')]
        found = sorted({p for p in candidates if p.is_file()})
        if len(found) != 1:
            raise ValueError('Expected one config; specify --config after verifying which Limine loads')
        config = found[0]
    if not config.is_file() or config.stat().st_nlink != 1:
        raise ValueError('Config must be an existing regular file, not a hard link')
    if config.stat().st_size > 4 * 1024 * 1024:
        raise ValueError('Config exceeds 4 MiB safety limit')
    if args.boot_root:
        boot_root = target(args.boot_root)
    elif sandbox:
        boot_root = root
    else:
        boot_root = next(p for p in config.parents if os.path.ismount(p))
    if not boot_root.is_dir() or not config.is_relative_to(boot_root):
        raise ValueError('--boot-root must contain config')
    lock = safe_path(config.parent / '.limine-themes.lock', root)
    descriptor = os.open(lock, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    with os.fdopen(descriptor, 'w') as lockfile:
        fcntl.flock(lockfile, fcntl.LOCK_EX | fcntl.LOCK_NB)
        original = config.read_bytes()
        text = original.decode('utf8')
        if '\x00' in text or not re.search(r'^/[^/\n]', text, re.M):
            raise ValueError('Config must contain native menu entries and no NUL bytes')
        # Macro assignments could hide appearance settings; fail closed.
        if re.search(r'^\s*\$\{', text, re.M):
            raise ValueError('Macro configs require manual theme integration')
        state = safe_path(config.parent / '.limine-themes', root)
        state.mkdir(mode=0o700,exist_ok=True)
        backup = safe_path(state / 'original.conf', root)
        if backup.exists() and not backup.is_file():
            raise ValueError('Invalid original backup')
        clean = unmanage(text)
        destination = None
        stage = None
        asset_new = False
        if args.restore:
            if not backup.is_file():
                raise ValueError('No original backup exists')
            updated = backup.read_bytes()
        elif args.uninstall:
            updated = clean.encode()
        else:
            source = REPO / 'themes' / args.theme
            files = sorted(source.rglob('*'))
            if any(p.is_symlink() or not (p.is_file() or p.is_dir()) for p in files):
                raise ValueError('Theme assets must be regular files')
            preset='compact.conf' if args.resolution=='1024x768' else 'theme.conf'
            data = (source / preset).read_text()
            validate_fragment(data)
            match = re.search(r'^wallpaper: boot\(\):/limine-themes/'+re.escape(args.theme)+r'/([a-zA-Z0-9_.-]+)$',data,re.M)
            if not match or not (source / match[1]).is_file():
                raise ValueError('Missing wallpaper asset')
            if 'term_font:' in data:
                raise ValueError('External fonts require a new installer asset validation rule')
            image = (source / match[1]).read_bytes()
            metadata = next(t for t in manifest if t['slug']==args.theme)
            if hashlib.sha256(image).hexdigest() != metadata['backgroundSha256']:
                raise ValueError('Wallpaper differs from validated manifest hash')
            for notice in ['CREDITS.txt','LIMINE-LICENSE']:
                if not (source/notice).is_file() or not (source/notice).stat().st_size:
                    raise ValueError('Required package notice missing')
            if not (image.startswith(b'\x89PNG\r\n\x1a\n') or image.startswith(b'\xff\xd8\xff') or image.startswith(b'BM')):
                raise ValueError('Unsupported wallpaper encoding')
            digest = hashlib.sha256()
            for path in files:
                if path.is_file():
                    digest.update(path.relative_to(source).as_posix().encode()+b'\0'+path.read_bytes())
            generation = args.theme + '-' + digest.hexdigest()[:16]
            assets = safe_path(config.parent / 'limine-themes',root)
            destination = safe_path(assets / generation,root)
            required = sum(p.stat().st_size for p in files if p.is_file()) + len(original)*3 + 1024*1024
            if shutil.disk_usage(config.parent).free < required:
                raise ValueError('Insufficient free space for assets and recovery snapshot')
            assets.mkdir(exist_ok=True)
            stage = Path(tempfile.mkdtemp(prefix='.stage-',dir=assets))
            try:
                failpoint('copy',sandbox)
                shutil.copytree(source,stage,dirs_exist_ok=True)
                for path in files:
                    if path.is_file() and path.read_bytes() != (stage/path.relative_to(source)).read_bytes():
                        raise OSError('Staged asset differs from source')
                if destination.exists():
                    actual = sorted(p.relative_to(destination) for p in destination.rglob('*') if p.is_file())
                    expected = sorted(p.relative_to(source) for p in files if p.is_file())
                    if actual != expected or any((destination/p).read_bytes() != (source/p).read_bytes() for p in expected):
                        raise ValueError('Existing immutable generation was modified; recover manually')
                boot_path = '/' + destination.relative_to(boot_root).as_posix()
                data = data.replace(f'boot():/limine-themes/{args.theme}/',f'boot():{boot_path}/')
                preserved = ''.join(SAVED+line if key_of(line) in KEYS or line.startswith(SAVED) else line for line in clean.splitlines(keepends=True))
                updated = (BEGIN + data.rstrip()+'\n'+END+preserved).encode()
            except BaseException:
                shutil.rmtree(stage)
                raise
        journal = None
        try:
            if not backup.exists():
                descriptor, temporary = tempfile.mkstemp(prefix='.original-',dir=state)
                try:
                    with os.fdopen(descriptor,'wb') as stream:
                        stream.write(original)
                        stream.flush()
                        os.fsync(stream.fileno())
                    os.link(temporary,backup)
                finally:
                    os.unlink(temporary)
            journal = Path(tempfile.mkdtemp(prefix='recovery-',dir=state))
            (journal/'config.before').write_bytes(original)
            (journal/'config.after').write_bytes(updated)
            (journal/'transaction.json').write_text(json.dumps({'config':str(config),'assets':str(destination) if destination else None}))
        except BaseException:
            if stage and stage.exists():
                shutil.rmtree(stage)
            if journal:
                shutil.rmtree(journal)
            raise
        try:
            if stage:
                if not destination.exists():
                    os.replace(stage,destination)
                    asset_new = True
                else:
                    shutil.rmtree(stage)
            failpoint('config',sandbox)
            atomic_write(config,updated,stat.S_IMODE(config.stat().st_mode))
            failpoint('after-config',sandbox)
        except BaseException:
            try:
                failpoint('rollback',sandbox)
                atomic_write(config,original,stat.S_IMODE(config.stat().st_mode))
                if asset_new:
                    shutil.rmtree(destination)
                shutil.rmtree(journal)
            except OSError:
                print(f'Rollback incomplete. Recovery snapshots retained: {journal}',file=sys.stderr)
            raise
        shutil.rmtree(journal)
        if args.purge:
            assets = safe_path(config.parent/'limine-themes',root)
            # Conservative: never purge when other recovery snapshots exist.
            if list(state.glob('recovery-*')):
                print('Retaining assets: unresolved recovery snapshots exist')
            elif assets.exists():
                references = config.read_text()+'\n'+backup.read_text()
                for child in assets.iterdir():
                    safe_path(child,root)
                    if re.fullmatch(r'[a-z0-9_-]+-[0-9a-f]{16}',child.name) and child.is_dir():
                        if child.name not in references and '${' not in references:
                            shutil.rmtree(child)
        print(f'Updated {config}. Original backup: {backup}. Bootloader binaries untouched.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, UnicodeError) as error:
        print(f'error: {error}',file=sys.stderr)
        sys.exit(1)
