"""Portable format and native NTFS publication tests for the Windows adapter."""
import importlib.util
import os
from pathlib import Path
import sys
import tempfile
import unittest

SOURCE = Path(__file__).resolve().parents[1] / 'tools/windows_candidate.py'
spec = importlib.util.spec_from_file_location('test_windows_candidate_adapter', SOURCE)
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)


class PortableEnvelopeTests(unittest.TestCase):
    def test_round_trip_config_and_receipt(self):
        data = adapter.encode(b'{"app":"C:\\\\path"}', b'{"operation":"update"}')
        self.assertEqual(adapter.decode(data), (b'{"app":"C:\\\\path"}', b'{"operation":"update"}'))
        self.assertEqual(adapter.decode(adapter.encode(b'{"app":"C:\\\\path"}',None))[1],None)

    def test_reject_duplicate_and_unbound_envelopes(self):
        for value in (b'{"config":"eA==","config":"eQ==","receipt":null,"format":"arexon-candidate-switch-ntfs-1"}',
                      b'{"config":"eA==","receipt":null,"format":"other"}',
                      adapter.encode(b'', None)):
            with self.subTest(value=value), self.assertRaises(ValueError):
                adapter.decode(value)


@unittest.skipUnless(os.name == 'nt', 'Native NTFS adapter')
class NativePublicationTests(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0,str(SOURCE.parents[1]/'src'))
        self.addCleanup(sys.path.pop,0)
        from arexon.state import _windows_backend

        # Match the hosted installer and SQLite harness volume. The Windows
        # default user TEMP can be on a different drive with a smaller reserve.
        scratch = tempfile.TemporaryDirectory(dir=os.environ.get('RUNNER_TEMP'))
        self.addCleanup(scratch.cleanup)
        backend = _windows_backend()
        parent = backend.directory(Path(scratch.name).resolve(), False)
        try:
            parent.mkdir('private')
        finally:
            parent.close()
        self.control = Path(scratch.name).resolve()/'private'/'active.json'
        with self.session(initial=True) as host:
            host.replace(b'{"app":"previous"}', None)

    def session(self, *, initial=False):
        from contextlib import contextmanager

        @contextmanager
        def working():
            item = adapter.Session(self.control, initial=initial)
            try:
                yield item
            finally:
                item.close()
        return working()

    def test_single_selector_replacement_and_conflicting_writer(self):
        with self.session() as host:
            with self.assertRaises(OSError):
                adapter.Session(self.control)
            host.replace(b'{"app":"candidate"}', b'{"previous":"first"}')
        self.assertEqual(adapter.control(self.control),
                         (b'{"app":"candidate"}', b'{"previous":"first"}'))
        with self.session() as host:
            host.replace(b'{"app":"previous"}', b'{"rollback":"first"}')
        self.assertEqual(adapter.control(self.control),
                         (b'{"app":"previous"}', b'{"rollback":"first"}'))

    def test_denial_before_publish_keeps_both_prior_values(self):
        before = self.control.read_bytes()

        def reject(phase, name):
            self.assertEqual((phase, name), ('BEFORE_PUBLISH','active.json'))
            raise ValueError('injected refusal')

        with self.session() as host, self.assertRaisesRegex(ValueError, 'injected refusal'):
            host.replace(b'{"app":"candidate"}', b'{"previous":"first"}', on_event=reject)
        self.assertEqual(self.control.read_bytes(), before)
        self.assertFalse(any(self.control.parent.glob('candidate-stage-*')))


    def test_project_registry_is_atomic_and_independent_from_c09(self):
        registry_source = SOURCE.with_name('project_registry.py')
        registry_spec = importlib.util.spec_from_file_location('native_project_registry',registry_source)
        registry_module = importlib.util.module_from_spec(registry_spec)
        registry_spec.loader.exec_module(registry_module)
        registry = registry_module.Registry(self.control.parent/'projects.json')
        self.assertEqual(registry.read(),[])
        with self.session() as selector:
            added = registry.add('sample','Sample project',self.control.parent)
            self.assertEqual(registry.read(),[added])
            self.assertEqual(selector.observed(),(b'{"app":"previous"}',None))
        with registry.edit():
            with self.assertRaises(OSError):
                registry.add('blocked','Conflicting writer',self.control.parent)
        # Compare a project spelling which differs only in the directory case.
        alternate = {**added,'id':'duplicate','project':added['project'].upper()}
        with self.assertRaises(ValueError):
            registry.validate([added,alternate])
        with self.assertRaises(RuntimeError):
            with registry.edit() as entries:
                entries.clear()
                raise RuntimeError('do not publish')
        self.assertEqual(registry.read(),[added])
        replacement_root = self.control.parent/'next-project'
        replacement_root.mkdir()
        second = registry.add('second','Second project',replacement_root)
        self.assertEqual(registry.read(),[added,second])


if __name__ == '__main__':
    unittest.main()
