"""Data-only C09 candidate recipes; no install, bootstrap or backend execution."""
import ast
import hashlib
import importlib.util
from pathlib import Path
import sys
import unittest
import base64
import csv
import io
import tempfile
import zipfile
import copy

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('payload_lifecycle', ROOT/'tools/lifecycle.py')
lifecycle = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lifecycle)


class ProductPayloadTests(unittest.TestCase):
    def test_both_exact_uninstall_plans_validate_but_never_admit_foreign_or_missing_paths(self):
        root=ROOT/'not-created-payload-vector'
        digest='sha256:'+'1'*64
        for profile in ('bp04','bp05'):
            payload={p:digest for p in lifecycle.payload_files(profile)|lifecycle.META_FILES}
            runtime=dict(python_version='3.14.11',executable_digest=digest)
            receipt=dict(record_type='InstallReceipt',schema_version='1.0',record_id='rcp-'+'2'*32,
                project_id=None,revision=1,created_at='2026-12-14T00:00:00.000000Z',
                application_version='0.1.0a4',artifact_digest=digest,runtime_version='3.14.11',
                runtime_artifact_digest=digest,bootstrap_digest=digest,lifecycle_state='APPLIED',rights_status='PASS',
                qualified_entrypoint=[str(Path(sys.executable).absolute()),'-I','-S',str(root/'arexon_bootstrap.py')],
                file_changes=[dict(relative_path=p,before_digest=None,after_digest=digest,
                                   ownership='OWNED_UNCHANGED',action='CREATE') for p in sorted(payload)])
            admission=dict(format_version='1.0',runtime=runtime,payload=payload,wheel_digest=digest)
            self.assertEqual(len(lifecycle.validate_uninstall_plan(root,receipt,admission)),len(payload))
            for name in ('../foreign','unowned.py'):
                bad=copy.deepcopy(receipt);bad['file_changes'][0]['relative_path']=name
                with self.assertRaises(ValueError):lifecycle.validate_uninstall_plan(root,bad,admission)
            bad=copy.deepcopy(receipt);bad['file_changes'].pop()
            with self.assertRaises(ValueError):lifecycle.validate_uninstall_plan(root,bad,admission)

    def fixture_wheel(self, root, profile, *, extra=False, corrupt=False):
        # A ZIP test vector, never a backend-built or admitted install artifact.
        data={name:(ROOT/'src'/name).read_bytes() for name in lifecycle.payload_files(profile)}
        data.update({lifecycle.DIST+'/METADATA':b'Name: arexon-ai-framework\nVersion: 0.1.0a4\nLicense-Expression: MIT\n',
                     lifecycle.DIST+'/WHEEL':b'Root-Is-Purelib: true\nTag: py3-none-any\n',
                     lifecycle.DIST+'/top_level.txt':b'arexon\narexon_bootstrap\n',
                     lifecycle.DIST+'/licenses/LICENSE':(ROOT/'LICENSE').read_bytes()})
        if extra:data['arexon/plugin.py']=b'not admitted'
        record=io.StringIO();writer=csv.writer(record,lineterminator='\n')
        for name,raw in data.items():
            digest=base64.urlsafe_b64encode(hashlib.sha256(raw).digest()).rstrip(b'=').decode()
            writer.writerow([name,'sha256='+digest,len(raw)])
        writer.writerow([lifecycle.DIST+'/RECORD','',''])
        data[lifecycle.DIST+'/RECORD']=record.getvalue().encode()
        if corrupt:data['arexon/__init__.py']+=b'\n# drift'
        path=root/'fixture.whl'
        with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED) as z:
            for name,raw in data.items():z.writestr(name,raw)
        return path,'sha256:'+hashlib.sha256(path.read_bytes()).hexdigest()

    def test_exact_bp04_and_bp05_wheel_vectors_remain_separate(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            for profile in ('bp04','bp05'):
                path,pin=self.fixture_wheel(root,profile)
                data=lifecycle.read_wheel(path,pin,profile=profile)
                self.assertEqual(set(data),lifecycle.payload_files(profile)|lifecycle.META_FILES)
                other='bp05' if profile=='bp04' else 'bp04'
                with self.assertRaises(ValueError):lifecycle.read_wheel(path,pin,profile=other)

    def test_extra_payload_and_record_tampering_rejected_even_with_matching_archive_hash(self):
        with tempfile.TemporaryDirectory() as temp:
            for kwargs in (dict(extra=True),dict(corrupt=True)):
                path,pin=self.fixture_wheel(Path(temp),'bp05',**kwargs)
                with self.assertRaises(ValueError):lifecycle.read_wheel(path,pin,profile='bp05')

    def test_explicit_bp05_recipe_contains_runtime_modules_without_changing_bp04(self):
        legacy = lifecycle.payload_files('bp04')
        candidate = lifecycle.payload_files('bp05')
        self.assertEqual(legacy, lifecycle.APP_FILES)
        self.assertNotIn('arexon/cli/semantic.py', legacy)
        for name in ('arexon/cli/semantic.py', 'arexon/cli/workflow.py',
                     'arexon/cli/decisions.py', 'arexon/contracts/supplied.py',
                     'arexon/performance/__init__.py', 'arexon/context/delivery.py'):
            self.assertIn(name, candidate)
        self.assertTrue(legacy < candidate)
        self.assertLess(len(candidate | lifecycle.META_FILES), 128)

    def test_unknown_profile_and_mutable_recipe_do_not_widen_scope(self):
        with self.assertRaises(ValueError):
            lifecycle.payload_files('future')
        detached = lifecycle.payload_files('bp05')
        self.assertIsInstance(detached, frozenset)

    def test_candidate_closes_all_original_arexon_imports_and_has_no_tools_or_tests(self):
        files = lifecycle.payload_files('bp05')
        for name in files:
            self.assertTrue((ROOT/'src'/name).is_file(), name)
            self.assertNotIn(name.split('/')[0], ('tests', 'tools', 'examples'))
            if not name.endswith('.py'):
                continue
            module = name.removesuffix('.py').replace('/', '.')
            package = module.removesuffix('.__init__') if module.endswith('.__init__') else module.rpartition('.')[0]
            for node in ast.walk(ast.parse((ROOT/'src'/name).read_text())):
                target = None
                if isinstance(node, ast.ImportFrom):
                    if node.level:
                        target = '.'.join(package.split('.')[:len(package.split('.'))-node.level+1])
                        if node.module: target += '.'+node.module
                    else: target = node.module
                elif isinstance(node, ast.Import):
                    for alias in node.names:
                        if alias.name.startswith('arexon.'):
                            self.assert_module(files, alias.name)
                if target and (target == 'arexon' or target.startswith('arexon.')):
                    self.assert_module(files, target)

    def assert_module(self, files, module):
        path = module.replace('.', '/')
        self.assertTrue(path+'.py' in files or path+'/__init__.py' in files, module)


if __name__ == '__main__':
    unittest.main()
