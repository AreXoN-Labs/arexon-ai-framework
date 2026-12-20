"""Scope and failure checks for cleanup of an installed native setup leaf."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

source = Path(__file__).resolve().parents[1] / 'tools/macos_release.py'
spec = importlib.util.spec_from_file_location('release_for_staging', source)
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)


@unittest.skipUnless(sys.platform == "darwin", "Native exclusive rename is a macOS operation")
class StagingCleanupTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name).resolve()
        self.manifest = {'version': '0.1.0a10.dev0+gaaaa1111bbbb', 'source': '1' * 40, 'target': 'macos-x86_64'}
        self.leaf, self.identifier = release.staging_location(self.manifest)
        self.root = self.home / self.leaf
        self.root.mkdir()
        (self.root / 'bundle.json').write_text(json.dumps(self.manifest))
        (self.root / 'INSTALL.command').write_text('fixture')
        expected = ''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n'
                           for p in sorted(self.root.iterdir()))
        (self.root / 'SHA256SUMS').write_text(expected)
        self.receipt = {'volume': str(self.home), 'pkgid': self.identifier,
                        'install-location': self.leaf, 'install-time': 123, 'pkg-version': '0.1.0'}
        self.addCleanup(patch.stopall)
        patch.object(Path, 'home', return_value=self.home).start()
        patch.object(release, '_staging_receipt', side_effect=self.lookup).start()
        self.commands = patch.object(release, '_run', side_effect=self.run_pkgutil).start()

    def lookup(self, volume, identifier):
        self.assertEqual(identifier, self.identifier)
        if volume == self.home:
            return self.receipt
        self.assertEqual(volume, Path('/'))
        return None

    def run_pkgutil(self, *args):
        self.assertEqual(args[:3], ('/usr/sbin/pkgutil', '--volume', str(self.home)))
        self.assertEqual(args[-1], self.identifier)
        if args[3] == '--files':
            return 'bundle.json\nINSTALL.command\nSHA256SUMS\n._INSTALL.command\n'
        self.assertEqual(args[3], '--forget')
        self.receipt = None
        return ''

    def test_move_exact_leaf_and_forget_its_user_receipt(self):
        record = release.register_staging(self.root, self.manifest)
        self.assertEqual(self.identifier, 'org.arexon.lite.setup.mac-intel.g111111111111')
        release.remove_staging(self.manifest, record)
        self.assertFalse(self.root.exists())
        self.assertIsNone(self.receipt)
        moved, = (self.home / '.Trash').iterdir()
        self.assertEqual(release.staging_inventory(moved), record['files'])
        self.assertEqual(moved.stat().st_ino, record['inode'])

    def test_changed_leaf_is_preserved(self):
        record = release.register_staging(self.root, self.manifest)
        (self.root / 'user.txt').write_text('do not touch')
        with self.assertRaisesRegex(ValueError, 'inventory differs'):
            release.remove_staging(self.manifest, record)
        self.assertEqual((self.root / 'user.txt').read_text(), 'do not touch')
        self.assertIsNotNone(self.receipt)

    def test_forget_failure_restores_exact_leaf(self):
        record = release.register_staging(self.root, self.manifest)

        def refuse(*args):
            if args[3] == '--forget':
                raise ValueError('synthetic refusal')
            return self.run_pkgutil(*args)

        self.commands.side_effect = refuse
        with self.assertRaisesRegex(ValueError, 'synthetic refusal'):
            release.remove_staging(self.manifest, record)
        self.assertEqual(self.root.stat().st_ino, record['inode'])
        self.assertIsNotNone(self.receipt)

    def test_exclusive_move_preserves_existing_destination(self):
        existing = self.home/'already-here'
        existing.mkdir()
        original_identity = existing.stat().st_ino
        with self.assertRaises(FileExistsError):
            release._exclusive_move(self.root, existing)
        self.assertTrue(self.root.is_dir())
        self.assertEqual(existing.stat().st_ino, original_identity)
        self.assertEqual(list(existing.iterdir()), [])

    def test_unconfirmed_forget_preserves_recoverable_copy(self):
        record = release.register_staging(self.root, self.manifest)

        def forget_then_lose_status(*args):
            if args[3] == '--forget':
                self.receipt = None
                raise ValueError('synthetic timeout after receipt changed')
            return self.run_pkgutil(*args)

        self.commands.side_effect = forget_then_lose_status
        with self.assertRaisesRegex(ValueError, 'after receipt changed'):
            release.remove_staging(self.manifest, record)
        self.assertFalse(self.root.exists())
        moved, = (self.home / '.Trash').iterdir()
        self.assertEqual(release.staging_inventory(moved), record['files'])

    def test_receipt_must_describe_exact_leaf(self):
        self.receipt['install-location'] = 'another folder'
        with self.assertRaisesRegex(ValueError, 'matching exclusively user-home'):
            release.register_staging(self.root, self.manifest)
        self.assertTrue(self.root.is_dir())


if __name__ == '__main__':
    unittest.main()
