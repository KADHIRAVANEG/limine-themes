#!/usr/bin/env python3
"""Exercise the public installer exclusively against disposable target roots."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('installer',ROOT/'tools/install.py')
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='limine-installer-test-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.config = self.root/'boot/limine/limine.conf'
        self.config.parent.mkdir(parents=True)
        self.original = b'# existing machine\ntimeout: 4\nTeRm_Foreground: abcdef\nterm_margin: 5\n/Arch Linux\nprotocol: linux\npath: boot():/vmlinuz\ncmdline: root=UUID=example rw\n//Recovery\nprotocol: linux\npath: boot():/vmlinuz-old\n'
        self.config.write_bytes(self.original)
        self.backup = self.config.parent/'.limine-themes/original.conf'
        self.assets = self.config.parent/'limine-themes'

    def run_install(self,*args,fail=False,point=''):
        result = subprocess.run(['bash',str(ROOT/'install.sh'),'--root',str(self.root),*args],env=dict(os.environ,LIMINE_TEST_FAIL=point),capture_output=True,text=True)
        self.assertEqual(result.returncode==0,not fail,result.stdout+result.stderr)
        return result

    def test_install_switch_reinstall(self):
        self.run_install('miku')
        installed = self.config.read_text()
        self.assertIn('wallpaper: boot():/boot/limine/limine-themes/miku-',installed)
        self.assertIn('timeout: 4',installed)
        self.assertIn('cmdline: root=UUID=example rw',installed)
        self.run_install('penguin')
        self.assertNotIn('wallpaper: boot():/boot/limine/limine-themes/miku-',self.config.read_text())
        self.assertEqual(self.config.read_text().count(installer.BEGIN),1)
        self.run_install('penguin')
        self.assertEqual(len(list(self.assets.iterdir())),2)
        self.assertEqual(self.backup.read_bytes(),self.original)
        self.assertEqual(installer.unmanage(self.config.read_text()).encode(),self.original)

    def test_original_art_with_subtle_tint_switch_and_restore(self):
        self.run_install('gas_station')
        installed=self.config.read_text()
        self.assertIn('term_background: d9000000',installed)
        self.assertIn('/background.png',installed)
        wallpapers=list(self.assets.glob('gas_station-*/background.png'))
        self.assertEqual(len(wallpapers),1)
        self.assertEqual(wallpapers[0].read_bytes(),(ROOT/'themes/gas_station/background.png').read_bytes())
        self.run_install('ben')
        self.assertNotIn('term_background: d9000000',self.config.read_text())
        self.run_install('--restore')
        self.assertEqual(self.config.read_bytes(),self.original)

    def test_uninstall_preserves_later_entry_edits(self):
        self.run_install('miku')
        with self.config.open('a') as stream:
            stream.write('/New OS\nprotocol: linux\npath: boot():/new\n')
        self.run_install('--uninstall','--purge')
        self.assertTrue(self.config.read_bytes().startswith(self.original))
        self.assertIn('/New OS',self.config.read_text())
        self.assertEqual(list(self.assets.iterdir()),[])
        self.assertEqual(self.backup.read_bytes(),self.original)

    def test_restore_exact_original(self):
        self.run_install('miku')
        with self.config.open('a') as stream:
            stream.write('/Later\nprotocol: linux\n')
        self.run_install('--restore')
        self.assertEqual(self.config.read_bytes(),self.original)
        self.assertEqual(len(list(self.assets.iterdir())),1)

    def test_copy_failure_leaves_config(self):
        self.run_install('miku',fail=True,point='copy')
        self.assertEqual(self.config.read_bytes(),self.original)
        self.assertFalse(list(self.assets.iterdir()))

    def test_configuration_failure_rolls_back_new_assets(self):
        self.run_install('miku',fail=True,point='config')
        self.assertEqual(self.config.read_bytes(),self.original)
        self.assertFalse(list(self.assets.iterdir()))
        self.assertFalse(list(self.backup.parent.glob('recovery-*')))

    def test_after_write_failure_restores_config(self):
        self.run_install('miku',fail=True,point='after-config')
        self.assertEqual(self.config.read_bytes(),self.original)
        self.assertFalse(list(self.assets.iterdir()))

    def test_failed_switch_preserves_old_assets(self):
        self.run_install('miku')
        before=self.config.read_bytes()
        folders=list(self.assets.iterdir())
        self.run_install('penguin',fail=True,point='after-config')
        self.assertEqual(self.config.read_bytes(),before)
        self.assertEqual(list(self.assets.iterdir()),folders)

    def test_rollback_failure_retains_recovery(self):
        self.run_install('miku',fail=True,point='after-config,rollback')
        recovery=list(self.backup.parent.glob('recovery-*'))
        self.assertEqual(len(recovery),1)
        self.assertEqual((recovery[0]/'config.before').read_bytes(),self.original)
        self.assertEqual((recovery[0]/'config.after').read_bytes(),self.config.read_bytes())
        self.run_install('--uninstall','--purge')
        self.assertEqual(len(list(self.assets.iterdir())),1,'recovery assets must be retained')

    def test_failed_restore_rolls_back(self):
        self.run_install('miku')
        before=self.config.read_bytes()
        self.run_install('--restore','--purge',fail=True,point='after-config')
        self.assertEqual(self.config.read_bytes(),before)
        self.assertEqual(len(list(self.assets.iterdir())),1)

    def test_purge_retains_references(self):
        self.run_install('miku')
        generation=next(self.assets.iterdir()).name
        with self.config.open('a') as stream:
            stream.write(f'# retained reference: {generation}\n')
        self.run_install('--uninstall','--purge')
        self.assertTrue((self.assets/generation).exists())

    def test_immutable_generation_tamper_refused(self):
        self.run_install('miku')
        marker=next(self.assets.iterdir())/'CREDITS.txt'
        marker.write_text('tampered')
        before=self.config.read_bytes()
        self.run_install('miku',fail=True)
        self.assertEqual(before,self.config.read_bytes())

    def test_symlink_config_and_assets_refused(self):
        other=self.root/'outside'
        other.write_bytes(self.original)
        self.config.unlink()
        self.config.symlink_to(other)
        self.run_install('miku',fail=True)
        self.assertEqual(other.read_bytes(),self.original)
        self.config.unlink()
        self.config.write_bytes(self.original)
        self.assets.symlink_to(self.root)
        self.run_install('miku',fail=True)
        self.assertEqual(self.config.read_bytes(),self.original)

    def test_invalid_arguments(self):
        for arguments in [('..',),('miku/../../x',),('x;touch bad',),('no-such-theme',),('miku','extra'),('miku','--purge'),('--restore','miku'),('--config','../bad','miku')]:
            with self.subTest(arguments=arguments):
                self.run_install(*arguments,fail=True)
        self.assertEqual(self.config.read_bytes(),self.original)

    def test_multiple_candidates_require_explicit_selection(self):
        other=self.root/'limine.conf'
        other.write_bytes(self.original)
        self.run_install('miku',fail=True)
        self.run_install('--config','/boot/limine/limine.conf','miku')
        self.assertEqual(other.read_bytes(),self.original)

    def test_explicit_boot_filesystem_path(self):
        self.run_install('--boot-root','/boot','miku')
        self.assertIn('boot():/limine/limine-themes/',self.config.read_text())

    def test_macro_and_malformed_config_refused(self):
        for text in ['${STYLE}=term_margin: 0\n'+self.original.decode(),installer.BEGIN+self.original.decode(),'/Entry\x00\n']:
            self.config.write_text(text)
            self.run_install('miku',fail=True)
            self.assertEqual(self.config.read_text(),text)

    def test_unmanaged_comment_is_preserved(self):
        text=installer.SAVED+'term_foreground: abcdef\n'+self.original.decode()
        self.config.write_text(text)
        self.run_install('--uninstall')
        self.assertEqual(self.config.read_text(),text)
        self.run_install('miku')
        self.run_install('--uninstall')
        self.assertEqual(self.config.read_text(),text)

    def test_corrupt_package_values_refused(self):
        valid=(ROOT/'themes/miku/theme.conf').read_text()
        installer.validate_fragment(valid)
        for changed in [valid+'term_margin: 32\n',valid.replace('term_foreground: ffffff','term_foreground: nope'),valid.replace('term_font_scale: 2x2','term_font_scale: 8x8'),valid+'protocol: linux\n',valid.replace('term_background: ff000000','term_background: 70000000')]:
            with self.assertRaises(ValueError):
                installer.validate_fragment(changed)

    def test_retired_themes_are_not_installable(self):
        slugs=self.run_install('--list').stdout.splitlines()
        self.assertEqual(len(slugs),22)
        self.assertIn('blueprint',slugs)
        removed=json.loads((ROOT/'docs/collection-selection.json').read_text())['removed']
        for slug in removed:
            self.assertNotIn(slug,slugs)
            self.run_install(slug,fail=True)

    def test_blueprint_installs_centered_native_wallpaper(self):
        self.run_install('blueprint')
        self.assertIn('/native-wallpaper.png',self.config.read_text())
        generation=next(self.assets.iterdir())
        self.assertTrue((generation/'native-wallpaper.png').is_file())
        self.assertTrue((generation/'background.png').is_file())

    def test_large_and_compact_resolution_presets(self):
        self.run_install('miku')
        self.assertIn('term_font_scale: 2x2',self.config.read_text())
        self.assertIn('interface_resolution: 1920x1080',self.config.read_text())
        self.run_install('--resolution','1024x768','miku')
        self.assertIn('term_font_scale: 1x1',self.config.read_text())
        self.assertIn('interface_resolution: 1024x768',self.config.read_text())
        self.run_install('--uninstall')
        self.assertEqual(self.config.read_bytes(),self.original)

    def test_mocked_disk_full_preflight(self):
        with patch('sys.argv',['install.py','--root',str(self.root),'miku']),patch.object(installer.shutil,'disk_usage',return_value=type('Usage',(),{'free':0})()):
            with self.assertRaisesRegex(ValueError,'Insufficient'):
                installer.main()
        self.assertEqual(self.config.read_bytes(),self.original)
        self.assertFalse(self.assets.exists())

    def test_root_and_config_hardlink_refused(self):
        result=subprocess.run(['bash',str(ROOT/'install.sh'),'--root','/','miku'],capture_output=True)
        self.assertNotEqual(result.returncode,0)
        os.link(self.config,self.root/'hardlink')
        self.run_install('miku',fail=True)


if __name__=='__main__':
    unittest.main(verbosity=2)
