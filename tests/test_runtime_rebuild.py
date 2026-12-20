"""Maintainer supply/path rejection tests; separate from the frozen BP04 suite."""
import importlib.util
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('owned_rebuild', ROOT / 'tools/rebuild_runtime.py')
rebuild = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rebuild)


class RebuildBoundaries(unittest.TestCase):
    def invoke(self, archive, work, prefix):
        with patch.object(sys, 'argv', ['rebuild_runtime.py', '--archive', str(archive),
                          '--work-dir', str(work), '--prefix', str(prefix),
                          '--cc', '/missing-compiler', '--sdk', '/missing-sdk']):
            rebuild.main()

    def test_foreign_source_is_rejected_before_destinations(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name).resolve(); archive = root / 'foreign.tar.xz'
            archive.write_bytes(b'not the pinned source')
            with self.assertRaisesRegex(ValueError, 'Unadmitted source'):
                self.invoke(archive, root / 'work', root / 'runtime')
            self.assertFalse((root / 'work').exists())
            self.assertFalse((root / 'runtime').exists())

    def test_redirected_source_is_rejected(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name).resolve(); source = root / 'source'; source.write_bytes(b'owned')
            redirect = root / 'redirect'; redirect.symlink_to(source)
            with self.assertRaisesRegex(ValueError, 'Redirected path'):
                self.invoke(redirect, root / 'work', root / 'runtime')
            self.assertEqual(source.read_bytes(), b'owned')
            self.assertFalse((root / 'work').exists())

    def test_existing_destination_is_preserved(self):
        archive = os.environ.get('AREXON_PINNED_PYTHON_SOURCE')
        if not archive:
            self.skipTest('Required pinned source unavailable; maintainer boundary case NOT_RUN')
        with tempfile.TemporaryDirectory() as name:
            root = Path(name).resolve(); prefix = root / 'runtime'; prefix.mkdir()
            canary = prefix / 'owned'; canary.write_bytes(b'keep')
            with self.assertRaisesRegex(ValueError, 'Fresh disjoint destinations'):
                self.invoke(Path(archive), root / 'work', prefix)
            self.assertEqual(canary.read_bytes(), b'keep')
            self.assertFalse((root / 'work').exists())


if __name__ == '__main__':
    unittest.main()
