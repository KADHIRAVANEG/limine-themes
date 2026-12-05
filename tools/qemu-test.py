#!/usr/bin/env python3
"""Capture native menus using temporary hybrid ISO media, never host disks."""
import argparse
import concurrent.futures
import hashlib
import json
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
import time
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
VENDOR = ROOT / 'artifacts/vendor/limine'
COMMIT = '7a9013f305de0bea1f6310e76e7baba30499fef0'


def qmp(stream, execute, arguments=None):
    stream.write((json.dumps({'execute': execute, 'arguments': arguments or {}})+'\n').encode())
    stream.flush()
    while True:
        line = stream.readline()
        if not line:
            raise RuntimeError('QMP disconnected')
        result = json.loads(line)
        if 'error' in result:
            raise RuntimeError(str(result['error']))
        if 'return' in result:
            return result['return']


def capture(slug, resolution, firmware, entries=5, interactive=False):
    output = ROOT / 'artifacts/qemu'
    output.mkdir(parents=True, exist_ok=True)
    key = f'{slug}-{firmware}-{resolution}' + ('-scroll' if entries > 5 else '')
    if interactive:
        key += '-interactive'
    with tempfile.TemporaryDirectory(prefix='limine-vm-') as temp:
        work = Path(temp)
        media = work / 'iso'
        media.mkdir()
        for name in ['limine-bios.sys', 'limine-bios-cd.bin', 'limine-uefi-cd.bin']:
            shutil.copyfile(VENDOR / name, media / name)
        boot = media / 'EFI/BOOT'
        boot.mkdir(parents=True)
        shutil.copyfile(VENDOR / 'BOOTX64.EFI', boot / 'BOOTX64.EFI')
        shutil.copytree(ROOT / 'themes' / slug, media / 'limine-themes' / slug)
        preset='compact.conf' if resolution=='1024x768' else 'theme.conf'
        config_file=ROOT/'themes'/slug/preset
        config = config_file.read_text()
        config += f'\ntimeout: no\ninterface_resolution: {resolution}\n'
        names = ['Arch Linux', 'Advanced options', 'Ubuntu 24.04 LTS', 'Windows Boot Manager', 'UEFI Firmware']
        for index in range(entries):
            name = names[index] if index < 5 else f'Recovery snapshot {index:02d}'
            config += f'\n/{name}\nprotocol: limine\npath: boot():/preview-only-no-kernel\n'
        (media / 'limine.conf').write_text(config)
        iso = work / 'theme.iso'
        build = ['xorriso','-as','mkisofs','-R','-r','-J','-b','limine-bios-cd.bin','-no-emul-boot','-boot-load-size','4','-boot-info-table','--efi-boot','limine-uefi-cd.bin','-efi-boot-part','--efi-boot-image','--protective-msdos-label',str(media),'-o',str(iso)]
        result = subprocess.run(build, capture_output=True, text=True, check=True)
        subprocess.run([str(VENDOR / 'limine'), 'bios-install', str(iso)], capture_output=True, check=True)
        sock = work / 'qmp.sock'
        cmd = ['qemu-system-x86_64','-accel','tcg','-m','256','-vga','std','-display','none','-nic','none','-no-reboot','-qmp',f'unix:{sock},server=on,wait=off','-cdrom',str(iso),'-boot','d']
        if firmware == 'uefi':
            firmware_path = next((Path(p) for p in ['/usr/share/edk2/x64/OVMF.4m.fd','/usr/share/OVMF/OVMF.fd'] if Path(p).is_file()),None)
            if firmware_path:
                cmd += ['-bios',str(firmware_path)]
            else:
                code = next((Path(p) for p in ['/usr/share/OVMF/OVMF_CODE_4M.fd','/usr/share/OVMF/OVMF_CODE.fd'] if Path(p).is_file()),None)
                if not code:
                    raise RuntimeError('OVMF firmware not found')
                variables = code.with_name(code.name.replace('CODE','VARS'))
                private_vars = work/'OVMF_VARS.fd'
                shutil.copyfile(variables,private_vars)
                cmd += ['-drive',f'if=pflash,format=raw,readonly=on,file={code}','-drive',f'if=pflash,format=raw,file={private_vars}']
        with (output / f'{key}.log').open('w') as log:
            log.write(result.stderr)
            log.flush()
            if interactive:
                cmd[cmd.index('-display')+1]='gtk,zoom-to-fit=on'
                cmd += ['-name',f'Limine preview: {slug} - {firmware} - {resolution}']
            process = subprocess.Popen(cmd, stdout=log, stderr=log)
            try:
                if interactive:
                    time.sleep(.5)
                    if process.poll() is not None:
                        raise RuntimeError(f'QEMU display failed; see {key}.log')
                    print(f'QEMU window open: {slug}, {firmware}, {resolution}. Use arrows to select. Ctrl+Alt+G releases input. Close the window to stop. No OS kernels or host disks are attached.',flush=True)
                    code=process.wait()
                    if code:
                        raise RuntimeError(f'QEMU exited with status {code}; see {key}.log')
                    return None
                deadline = time.monotonic() + 35
                while not sock.exists():
                    if process.poll() is not None or time.monotonic() > deadline:
                        raise RuntimeError(f'{key}: QEMU failed')
                    time.sleep(.1)
                with socket.socket(socket.AF_UNIX) as connection:
                    connection.settimeout(10)
                    connection.connect(str(sock))
                    with connection.makefile('rwb') as stream:
                        stream.readline()
                        qmp(stream,'qmp_capabilities')
                        ppm = work / 'screen.ppm'
                        expected = tuple(map(int,resolution.split('x')))
                        while time.monotonic() < deadline:
                            time.sleep(.5)
                            qmp(stream,'screendump',{'filename':str(ppm)})
                            with Image.open(ppm) as frame:
                                if frame.size == expected:
                                    break
                        else:
                            raise RuntimeError(f'{key}: resolution not reached')
                        time.sleep(1.5)
                        qmp(stream,'screendump',{'filename':str(ppm)})
                        with Image.open(ppm) as frame:
                            frame.save(output / f'{key}.png')
                        qmp(stream,'human-monitor-command',{'command-line':'sendkey end' if entries > 5 else 'sendkey down'})
                        time.sleep(.35)
                        qmp(stream,'screendump',{'filename':str(ppm)})
                        with Image.open(ppm) as changed, Image.open(output / f'{key}.png') as original:
                            assert changed.size == expected
                            difference = ImageChops.difference(original.convert('RGB'),changed.convert('RGB'))
                            assert difference.getbbox(), f'{key}: no selection change'
                            changed.save(output / f'{key}-selected.png')
                result = {'slug':slug,'firmware':firmware,'resolution':resolution,'entries':entries,'status':'captured','visualReview':False,'configFile':f'themes/{slug}/{preset}','configSha256':hashlib.sha256(config_file.read_bytes()).hexdigest(),'screenshot':f'artifacts/qemu/{key}.png','sha256':hashlib.sha256((output/f'{key}.png').read_bytes()).hexdigest()}
                manifest = json.loads((ROOT / 'themes.json').read_text())
                wallpaper = next(theme['background'] for theme in manifest if theme['slug'] == slug)
                result['wallpaperSha256'] = hashlib.sha256((ROOT / wallpaper).read_bytes()).hexdigest()
                print(key, 'captured', flush=True)
                return result
            finally:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('theme', nargs='?', default='all')
    parser.add_argument('--firmware', nargs='+', choices=['bios','uefi'],default=['bios','uefi'])
    parser.add_argument('--resolutions',nargs='+',choices=['1920x1080','1024x768'],default=['1920x1080','1024x768'])
    parser.add_argument('--entries',type=int,default=5)
    parser.add_argument('--interactive',action='store_true',help='Open a GTK QEMU window for one theme; no automated key input or captures')
    parser.add_argument('--jobs',type=int,default=2)
    args = parser.parse_args()
    if not 1 <= args.entries <= 1000 or not 1 <= args.jobs <= 4:
        parser.error("entries must be 1..1000 and jobs 1..4")
    actual = subprocess.check_output(['git','-C',str(VENDOR),'rev-parse','HEAD'],text=True).strip()
    assert actual == COMMIT, 'Wrong Limine binary revision'
    slugs = sorted(p.name for p in (ROOT/'themes').iterdir() if p.is_dir())
    assert args.theme == 'all' or args.theme in slugs, 'Unknown theme'
    if args.interactive:
        if args.theme=='all' or len(args.firmware)!=1 or len(args.resolutions)!=1:
            parser.error('--interactive requires one explicit theme, firmware and resolution')
        capture(args.theme,args.resolutions[0],args.firmware[0],args.entries,interactive=True)
        return
    tasks = [(slug,res,fw,args.entries) for slug in slugs if args.theme in ('all',slug) for res in args.resolutions for fw in args.firmware]
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        runs = list(pool.map(lambda task:capture(*task),tasks))
    report = ROOT/'artifacts/qemu/runs.json'
    previous = json.loads(report.read_text()) if report.exists() else []
    keys = {(r['slug'],r['firmware'],r['resolution'],r['entries']) for r in runs}
    previous = [r for r in previous if (r['slug'],r['firmware'],r['resolution'],r['entries']) not in keys]
    report.write_text(json.dumps(previous+runs,indent=2)+'\n')
    print(f'VERDICT: PASS — {len(runs)} framebuffer/selection pairs; visual review separate')


if __name__ == '__main__':
    main()
