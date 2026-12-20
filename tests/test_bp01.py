"""BP01 product tests. All mutations stay in owned temporary directories."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

REPO = Path(__file__).resolve().parents[1]


class BootstrapTests(unittest.TestCase):
    def test_source_bootstrap_without_receipt_is_denied(self):
        result = subprocess.run([sys.executable, '-I', '-S', str(REPO/'src/arexon_bootstrap.py'), '--format', 'json', '--version'], capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 3)
        self.assertEqual(json.loads(result.stdout)['outcome'], 'DENIED')
        self.assertNotIn(str(REPO).encode(), result.stdout)

    def test_denial_with_closed_stdout_is_quiet(self):
        for flags in (['-I','-S'],['-S']):
            process=subprocess.Popen([sys.executable,*flags,str(REPO/'src/arexon_bootstrap.py'),'--format','json','--version'],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
            process.stdout.close();error=process.stderr.read();process.stderr.close()
            self.assertEqual(process.wait(timeout=30),7)
            self.assertEqual(error,b'')

# Installation tests require an actual built wheel, never a mocked package.
import base64
import copy
import hashlib
import importlib.util
import io
import os
import re
import tempfile
import zipfile

WHEEL = Path(os.environ['AREXON_TEST_WHEEL']).resolve() if os.environ.get('AREXON_TEST_WHEEL') else None
PAYLOAD_PROFILE = os.environ.get('AREXON_TEST_PAYLOAD','bp04')
APP_VERSION = {'alpha-local': '0.1.0a5', 'daily-local': '0.1.0a10.dev0'}.get(PAYLOAD_PROFILE, '0.1.0a4')
if WHEEL is not None and PAYLOAD_PROFILE == 'daily-local':
    match = re.fullmatch(r'arexon_ai_framework-(0\.1\.0a10\.dev0\+(?:g[0-9a-f]{12}|d[0-9a-f]{16}))-py3-none-any\.whl',
                         WHEEL.name)
    if match:
        APP_VERSION = match.group(1)
TEMP_ROOT = Path(os.environ.get('AREXON_TEST_TEMP') or tempfile.gettempdir()).resolve()


def clean_env():
    result={k:os.environ[k] for k in ('SYSTEMROOT','WINDIR','COMSPEC','PATH','TMPDIR','TMP','TEMP') if k in os.environ}
    return result


def call(args, *, cwd=None, env=None):
    return subprocess.run([sys.executable,'-I','-S',*map(str,args)],capture_output=True,timeout=30,cwd=cwd,env=env or clean_env())


def install_at(target, wheel=None):
    wheel=wheel or WHEEL
    expected='sha256:'+hashlib.sha256(wheel.read_bytes()).hexdigest()
    return call([REPO/'tools/lifecycle.py','install','--wheel',wheel,'--target',target,'--sha256',expected,'--payload-profile',PAYLOAD_PROFILE])


@unittest.skipUnless(WHEEL, 'Use tools/test_bp01.py with an actual built wheel')
class InstalledTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory(prefix='arexon-installed-',dir=TEMP_ROOT)
        cls.root=Path(cls.temp.name);cls.target=cls.root/'app'
        result=install_at(cls.target)
        if result.returncode:raise AssertionError(result.stdout.decode())
        cls.receipt=json.loads(result.stdout);cls.boot=cls.target/'arexon_bootstrap.py'
        cls.schema=json.loads((cls.target/'arexon/contracts/output-v2.schema.json').read_text())
        spec=importlib.util.spec_from_file_location('spec_fixture_oracle',REPO/'docs/specification/stage-05/spec_oracle.py')
        cls.oracle=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.oracle)

    @classmethod
    def tearDownClass(cls):
        result=call([REPO/'tools/lifecycle.py','uninstall','--target',cls.target])
        if result.returncode or cls.target.exists():raise AssertionError('Clean uninstall failed')
        cls.temp.cleanup()

    def cli(self,*args,**kw):
        return call([self.boot,*args],**kw)

    def decoded(self,result,code=0):
        self.assertEqual(result.returncode,code,(result.stdout+result.stderr).decode(errors='replace'))
        self.assertEqual(result.stderr,b'')
        data=json.loads(result.stdout)
        self.oracle.check(data,self.schema,self.schema,{self.schema['$id']:self.schema})
        self.assertEqual(data['exit_code'],code)
        self.assertEqual(data['schema_version'],'2.0')
        if data['data_digest'] is not None:
            self.assertEqual(data['data_digest'],self.oracle.identity({k:data[k] for k in ('records','page','next_cursor','runtime_observation')}))
        return data

    def record_codec(self):
        spec=importlib.util.spec_from_file_location('installed_record_codec',self.target/'arexon/contracts/__init__.py')
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        return module

    def test_unit_canonical_wire_primitives(self):
        codec=self.record_codec()
        self.assertEqual(codec.canonical({'b':2,'a':'é'}),b'{"a":"\xc3\xa9","b":2}')
        for value in (1.5,float('nan'),9007199254740992):
            with self.assertRaises(ValueError):codec.canonical({'value':value})

    def test_unit_output_frame_limit(self):
        codec=self.record_codec();value=codec.envelope('cli.help')
        self.assertTrue(codec.encode(value).endswith(b'\n'))
        with self.assertRaises(ValueError):codec.encode({'padding':'x'*1048576})

    def test_installed_version(self):
        result=self.cli('--version');self.assertEqual(result.returncode,0)
        self.assertEqual(result.stdout.decode().splitlines(),[f'AreXoN AI Framework {APP_VERSION}'])
        data=self.decoded(self.cli('--format','json','--version'))
        self.assertEqual(data['runtime_observation']['application_version'],APP_VERSION)

    def test_runtime_diagnostics_and_status(self):
        import platform
        for command in ('doctor','status'):
            data=self.decoded(self.cli('--format','json',command,'runtime'))
            info=data['runtime_observation']
            self.assertEqual(info['python_version'],platform.python_version())
            self.assertEqual((info['os'],info['architecture']),(platform.system(),platform.machine()))
            self.assertTrue(info['isolated'] and info['no_site'])
            self.assertFalse(info['bytecode_writes'])
            self.assertEqual(info['project_state'],'NOT_RUN')
            self.assertIsNone(info['token_usage'])

    def test_help_and_offline_update(self):
        self.assertIn(b'Commands: doctor runtime',self.cli('--help').stdout)
        self.decoded(self.cli('--format','json','--help'))
        self.assertEqual(self.decoded(self.cli('--format','json','update','inspect'))['operation'],'update.inspect')

    def test_jsonl_single_complete_frame(self):
        result=self.cli('--format','jsonl','status','runtime')
        self.assertTrue(result.stdout.endswith(b'\n'))
        self.assertEqual(len(result.stdout.splitlines()),1)
        self.decoded(result)

    def test_invalid_args_redact_values(self):
        for args in [('--bad','fixture-sensitive-value'),('doctor','runtime','--bad'),('--version','extra'),
                     ('--format','yaml','--version'),('--profile','UNKNOWN','--version'),
                     ('--format','json','--format','json','--version')]:
            with self.subTest(args=args):
                result=self.cli('--format','json',*args)
                self.decoded(result,2)
                self.assertNotIn(b'fixture-sensitive-value',result.stdout+result.stderr)

    def test_future_features_explicitly_unsupported(self):
        for args in [('init',),('read','plan'),('agents','run'),('tokens','show'),('update','apply')]:
            with self.subTest(command=args):
                self.assertEqual(self.decoded(self.cli('--format','json',*args),4)['outcome'],'UNSUPPORTED')

    def test_profiles_keep_mandatory_startup(self):
        for profile in ('ECO','BALANCED','QUALITY','DEEP AUDIT'):
            info=self.decoded(self.cli('--format','json','--profile',profile,'doctor','runtime'))['runtime_observation']
            self.assertTrue(info['isolated'] and info['no_site'])
            self.assertEqual(info['third_party_runtime_dependencies'],0)

    def test_no_cwd_or_pythonpath_startup(self):
        cwd=self.root/'hostile';cwd.mkdir(exist_ok=True);canary=cwd/'executed'
        for name in ('json.py','sqlite3.py','sitecustomize.py','usercustomize.py'):
            (cwd/name).write_text('from pathlib import Path\nPath('+repr(str(canary))+').write_text("EXECUTED")\nraise RuntimeError("canary")\n')
        env=clean_env();env.update(PYTHONPATH=str(cwd),PYTHONHOME=str(cwd),PYTHONUSERBASE=str(cwd))
        self.decoded(self.cli('--format','json','doctor','runtime',cwd=cwd,env=env))
        self.assertFalse(canary.exists())
        # Do not supply PYTHONHOME for this intentionally unsupported startup: it can fail before Python code.
        env.pop('PYTHONHOME')
        missing_isolation=subprocess.run([sys.executable,'-S',str(self.boot),'--format','json','--version'],cwd=cwd,env=env,capture_output=True,timeout=30)
        self.decoded(missing_isolation,3);self.assertFalse(canary.exists())

    def test_no_sqlite_network_process_or_disk_write(self):
        script=self.root/'audited_run.py'
        script.write_text('import sys,runpy,os\nsys.dont_write_bytecode=True\n'
                          'def audit(event,args):\n'
                          ' if event in ("subprocess.Popen","os.system","socket.connect"):raise RuntimeError("forbidden effect")\n'
                          ' if event=="import" and args[0].split(".")[0] in ("sqlite3","_sqlite3"):raise RuntimeError("forbidden database")\n'
                          ' if event=="open" and isinstance(args[2],int) and args[2] & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC):raise RuntimeError("forbidden write")\n'
                          'sys.addaudithook(audit)\nsys.argv=[sys.argv[1],"--format","json","doctor","runtime"]\nrunpy.run_path(sys.argv[0],run_name="__main__")\n')
        self.decoded(call([script,self.boot]))

    def test_site_hooks_ignored_in_owned_venv(self):
        envdir=self.root/'without-pip-venv'
        result=call(['-m','venv','--without-pip',envdir])
        self.assertEqual(result.returncode,0,result.stderr)
        executable=envdir/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
        site=envdir/('Lib/site-packages' if os.name=='nt' else f'lib/python{sys.version_info.major}.{sys.version_info.minor}/site-packages')
        site.mkdir(parents=True,exist_ok=True);canary=envdir/'hook-ran'
        code='import pathlib;pathlib.Path('+repr(str(canary))+').write_text("EXECUTED")'
        (site/'hostile.pth').write_text(code+'\n');(site/'sitecustomize.py').write_text(code+'\n')
        target=envdir/'app';expected='sha256:'+hashlib.sha256(WHEEL.read_bytes()).hexdigest()
        result=subprocess.run([str(executable),'-I','-S',str(REPO/'tools/lifecycle.py'),'install','--wheel',str(WHEEL),'--target',str(target),'--sha256',expected,'--payload-profile',PAYLOAD_PROFILE],capture_output=True,env=clean_env(),timeout=30)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        result=subprocess.run([str(executable),'-I','-S',str(target/'arexon_bootstrap.py'),'--format','json','--version'],capture_output=True,env=clean_env(),timeout=30)
        self.decoded(result);self.assertFalse(canary.exists())
        result=subprocess.run([str(executable),'-I','-S',str(REPO/'tools/lifecycle.py'),'uninstall','--target',str(target)],capture_output=True,env=clean_env(),timeout=30)
        self.assertEqual(result.returncode,0,result.stdout)

    def test_closed_stdout_exits_without_traceback(self):
        process=subprocess.Popen([sys.executable,'-I','-S',str(self.boot),'--format','json','--version'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=clean_env())
        process.stdout.close()
        error=process.stderr.read();process.stderr.close();code=process.wait(timeout=30)
        self.assertEqual(code,7)
        self.assertEqual(error,b'')

    def test_cancelled_startup_emits_bounded_result(self):
        script=self.root/'cancelled_run.py'
        script.write_text('import sys,runpy\nsys.dont_write_bytecode=True\n'
                          'def audit(event,args):\n'
                          ' if event=="open" and str(args[0]).endswith(".arexon-admission.json"):raise KeyboardInterrupt\n'
                          'sys.addaudithook(audit)\nsys.argv=[sys.argv[1],"--format","json","--version"]\nrunpy.run_path(sys.argv[0],run_name="__main__")\n')
        self.assertEqual(self.decoded(call([script,self.boot]),130)['outcome'],'CANCELLED')

    def test_closed_output_rejects_unknown(self):
        data=self.decoded(self.cli('--format','json','--version'))
        changed=copy.deepcopy(data);changed['runtime_observation']['unapproved']='value'
        with self.assertRaises(ValueError):self.oracle.check(changed,self.schema,self.schema,{self.schema['$id']:self.schema})
        changed=copy.deepcopy(data);changed['schema_version']='1.0'
        with self.assertRaises(ValueError):self.oracle.check(changed,self.schema,self.schema,{self.schema['$id']:self.schema})


@unittest.skipUnless(WHEEL, 'Use tools/test_bp01.py with an actual built wheel')
class LifecycleTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='arexon-lifecycle-',dir=TEMP_ROOT)
        self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name);self.target=self.root/'app'

    def installed(self):
        result=install_at(self.target);self.assertEqual(result.returncode,0,result.stdout)
        return json.loads(result.stdout)

    def test_clean_install_and_uninstall(self):
        pin='sha256:'+hashlib.sha256(WHEEL.read_bytes()).hexdigest()
        result=call([REPO/'tools/lifecycle.py','preflight','--wheel',WHEEL,'--target',self.target,
                     '--sha256',pin,'--payload-profile',PAYLOAD_PROFILE])
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        plan=json.loads(result.stdout)
        self.assertEqual(plan['status'],'PRECONDITIONS_CHECKED')
        self.assertEqual(plan['artifact_digest'],pin)
        self.assertEqual(plan['installation'],'NOT_RUN')
        self.assertFalse(self.target.exists())
        result=call([REPO/'tools/lifecycle.py','install','--wheel',WHEEL,'--target',self.target,
                     '--sha256',pin,'--payload-profile',PAYLOAD_PROFILE,'--verify-startup'])
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        verified=json.loads(result.stdout)
        self.assertEqual((verified['state'],verified['startup']),('INSTALLED','VERIFIED'))
        receipt=verified['receipt']; self.assertEqual(receipt['record_type'],'InstallReceipt')
        self.assertEqual(receipt['lifecycle_state'],'APPLIED')
        self.assertTrue((self.target/'arexon_bootstrap.py').is_file())
        sibling=self.root/'unrelated';sibling.write_text('keep')
        result=call([REPO/'tools/lifecycle.py','uninstall','--target',self.target])
        self.assertEqual(result.returncode,0,result.stdout);self.assertFalse(self.target.exists())
        self.assertEqual(sibling.read_text(),'keep')

    def test_collision_preserves_existing_content(self):
        self.target.mkdir();(self.target/'user.txt').write_text('keep')
        self.assertEqual(install_at(self.target).returncode,3)
        self.assertEqual((self.target/'user.txt').read_text(),'keep')

    def test_owned_runtime_bytecode_drift_is_detected(self):
        import shutil,py_compile,marshal
        clone=self.root/'runtime-copy'
        shutil.copytree(sys.base_prefix,clone,symlinks=True,ignore=shutil.ignore_patterns('site-packages','test','tests','include','share'))
        original=Path(sys.executable).resolve()
        base=Path(sys.base_prefix).resolve()
        if not original.is_relative_to(base):self.skipTest('Host interpreter cannot be relocated for the required owned cache fixture')
        executable=clone/original.relative_to(base)
        info=subprocess.run([str(executable),'-I','-S','-B','-c','import sys,json;print(json.dumps({"base":sys.base_prefix,"path":sys.path}))'],capture_output=True,env=clean_env(),timeout=30)
        if info.returncode or Path(json.loads(info.stdout)['base']).resolve()!=clone.resolve():
            self.skipTest('Host runtime relocation unavailable; required cache fixture NOT_RUN')
        roots=[Path(v) for v in json.loads(info.stdout)['path'] if Path(v).is_dir()]
        lib=next(v for v in roots if (v/'os.py').is_file())
        source=lib/'arexon_owned_cache_fixture.py';source.write_text('VALUE="original"\n')
        pyc=Path(py_compile.compile(str(source),doraise=True))
        target=self.root/'cache-app';expected='sha256:'+hashlib.sha256(WHEEL.read_bytes()).hexdigest()
        result=subprocess.run([str(executable),'-I','-S','-B',str(REPO/'tools/lifecycle.py'),'install','--wheel',str(WHEEL),'--target',str(target),'--sha256',expected,'--payload-profile',PAYLOAD_PROFILE],capture_output=True,env=clean_env(),timeout=30)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        argv=[str(executable),'-I','-S','-B',str(target/'arexon_bootstrap.py'),'--format','json','--version']
        self.assertEqual(subprocess.run(argv,capture_output=True,env=clean_env(),timeout=30).returncode,0)
        # Valid code cache with unchanged source/header: -B prevents writes, not reads.
        original_source=source.read_bytes();canary=self.root/'cache-executed'
        bytecode=compile('from pathlib import Path\nPath('+repr(str(canary))+').write_text("EXECUTED")\n',str(source),'exec')
        original_cache=pyc.read_bytes();pyc.write_bytes(original_cache[:16]+marshal.dumps(bytecode))
        result=subprocess.run(argv,capture_output=True,env=clean_env(),timeout=30)
        self.assertEqual(result.returncode,3,result.stdout+result.stderr)
        self.assertEqual(source.read_bytes(),original_source);self.assertFalse(canary.exists())
        pyc.write_bytes(original_cache)
        self.assertEqual(subprocess.run(argv,capture_output=True,env=clean_env(),timeout=30).returncode,0)
        # Inherited directory redirects must also be rejected, never silently skipped.
        try:(lib/'redirected-fixture').symlink_to(self.root,target_is_directory=True)
        except OSError:return  # Separate platform symlink test records availability.
        self.assertEqual(subprocess.run(argv,capture_output=True,env=clean_env(),timeout=30).returncode,3)

    def test_bad_wheel_digest_rejects_before_target_creation(self):
        for operation in ('install','preflight'):
            with self.subTest(operation=operation):
                result=call([REPO/'tools/lifecycle.py',operation,'--wheel',WHEEL,'--target',self.target,
                             '--sha256','sha256:'+'0'*64,'--payload-profile',PAYLOAD_PROFILE])
                self.assertEqual(result.returncode,3)
                self.assertFalse(self.target.exists())

    def modified_wheel(self, *, extra=False, corrupt=False):
        target=self.root/'changed.whl'
        with zipfile.ZipFile(WHEEL) as original,zipfile.ZipFile(target,'w') as archive:
            for name in original.namelist():
                content=original.read(name)
                if corrupt and name=='arexon/__init__.py':content+=b'\n# changed\n'
                archive.writestr(name,content)
            if extra:archive.writestr('../outside','escape')
        return target

    def test_unexpected_and_corrupt_archive_rejected(self):
        for args in ({'extra':True},{'corrupt':True}):
            wheel=self.modified_wheel(**args)
            self.assertEqual(install_at(self.target,wheel).returncode,3)
            self.assertFalse(self.target.exists())

    def test_package_drift_and_unrelated_files_retained(self):
        self.installed();owned=self.target/'arexon/__init__.py';owned.write_text(owned.read_text()+'\n# user modification\n')
        extra=self.target/'user.txt';extra.write_text('keep')
        result=call([REPO/'tools/lifecycle.py','uninstall','--target',self.target])
        self.assertEqual(result.returncode,6,result.stdout)
        self.assertIn('user modification',owned.read_text());self.assertEqual(extra.read_text(),'keep')
        self.assertTrue((self.target/'.arexon-receipt.json').is_file())

    def test_forged_receipt_scope_cannot_delete_outside(self):
        self.installed();outside=self.root/'user.txt';outside.write_text('keep')
        file=self.target/'.arexon-receipt.json';receipt=json.loads(file.read_text())
        receipt['file_changes'][0]['relative_path']='../user.txt';file.write_text(json.dumps(receipt))
        result=call([REPO/'tools/lifecycle.py','uninstall','--target',self.target])
        self.assertEqual(result.returncode,3);self.assertEqual(outside.read_text(),'keep')
        self.assertTrue((self.target/'arexon_bootstrap.py').exists())

    def test_unrelated_empty_directory_is_retained(self):
        self.installed();unrelated=self.target/'user-empty';unrelated.mkdir()
        result=call([REPO/'tools/lifecycle.py','uninstall','--target',self.target])
        self.assertEqual(result.returncode,6,result.stdout)
        self.assertTrue(unrelated.is_dir());self.assertEqual(list(unrelated.iterdir()),[])
        self.assertTrue((self.target/'.arexon-receipt.json').is_file())

    def test_malformed_late_receipt_entry_removes_nothing(self):
        self.installed();file=self.target/'.arexon-receipt.json';original=json.loads(file.read_text())
        before={p.relative_to(self.target).as_posix():p.read_bytes() for p in self.target.rglob('*') if p.is_file() and p.name!='.arexon-receipt.json'}
        for mutate in ('missing','type','action','extra'):
            receipt=copy.deepcopy(original);last=receipt['file_changes'][-1]
            if mutate=='missing':del last['after_digest']
            elif mutate=='type':last['after_digest']=[]
            elif mutate=='action':last['action']='REMOVE'
            else:last['unexpected']=True
            file.write_text(json.dumps(receipt))
            result=call([REPO/'tools/lifecycle.py','uninstall','--target',self.target])
            self.assertEqual(result.returncode,3,result.stdout)
            after={p.relative_to(self.target).as_posix():p.read_bytes() for p in self.target.rglob('*') if p.is_file() and p.name!='.arexon-receipt.json'}
            self.assertEqual(before,after)

    def test_bootstrap_detects_file_and_runtime_drift(self):
        self.installed();boot=self.target/'arexon_bootstrap.py'
        owned=self.target/'arexon/cli/__init__.py';before=owned.read_bytes();owned.write_bytes(before+b'\n# drift\n')
        self.assertEqual(call([boot,'--format','json','--version']).returncode,3)
        owned.write_bytes(before)
        admission=self.target/'.arexon-admission.json';data=json.loads(admission.read_text());data['runtime']['executable_digest']='sha256:'+'0'*64;admission.write_text(json.dumps(data))
        self.assertEqual(call([boot,'--format','json','--version']).returncode,3)

    @unittest.skipUnless(hasattr(os,'mkfifo'), 'N/A: named FIFO is a POSIX-specific case')
    def test_non_regular_payload_cannot_block_startup(self):
        self.installed();payload=self.target/'arexon/cli/__init__.py';payload.unlink();os.mkfifo(payload)
        result=subprocess.run([sys.executable,'-I','-S',str(self.target/'arexon_bootstrap.py'),'--format','json','--version'],capture_output=True,env=clean_env(),timeout=3)
        self.assertEqual(result.returncode,3)
        self.assertEqual(result.stderr,b'')

    def test_symlink_install_and_uninstall_denied(self):
        real=self.root/'real';real.mkdir();link=self.root/'linked'
        try:link.symlink_to(real,target_is_directory=True)
        except OSError as error:self.skipTest('Host cannot create test symlink: '+type(error).__name__)
        self.assertEqual(install_at(link/'app').returncode,3)
        self.installed();owned=self.target/'arexon/__init__.py';owned.unlink();owned.symlink_to(real/'unrelated')
        result=call([self.target/'arexon_bootstrap.py','--format','json','--version'])
        self.assertEqual(result.returncode,3)
        result=call([REPO/'tools/lifecycle.py','uninstall','--target',self.target])
        self.assertEqual(result.returncode,6,result.stdout)


if __name__ == "__main__":
    unittest.main()
