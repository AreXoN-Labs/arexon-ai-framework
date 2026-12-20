"""Subprocess tests of maintainer qualification tools, not product qualification."""
import ast
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def retain(kind, mode, process, files):
    receipt=json.dumps({'returncode':process.returncode,
        'scope':'Synthetic maintainer harness only; never product/native/platform qualification',
        'optimized':bool(sys.flags.optimize)},indent=2).encode()+b'\n'
    payload=dict(files,**{'process.stdout':process.stdout,'process.stderr':process.stderr,'process.json':receipt})
    archive=os.environ.get('AREXON_GATE_ARCHIVE')
    if archive:
        with zipfile.ZipFile(archive,'a',compression=zipfile.ZIP_DEFLATED) as out:
            for name,data in payload.items():out.writestr(kind+'-'+mode+'/'+name,data)
    destination=os.environ.get('AREXON_GATE_EVIDENCE')
    if destination:
        target=Path(destination)/(kind+'-'+mode);target.mkdir(parents=True)
        for name,data in files.items():(target/name).write_bytes(data)
        (target/'process.stdout').write_bytes(process.stdout)
        (target/'process.stderr').write_bytes(process.stderr)
        (target/'process.json').write_text(json.dumps({'returncode':process.returncode,
            'scope':'Synthetic maintainer harness only; never product/native/platform qualification',
            'optimized':bool(sys.flags.optimize)},indent=2)+'\n')


def declared_cases(suite):
    tree = ast.parse((ROOT / 'tests' / ('test_' + suite.lower() + '.py')).read_text())
    return [node.name + '.' + method.name for node in tree.body if isinstance(node, ast.ClassDef)
            for method in node.body if isinstance(method, ast.FunctionDef) and method.name.startswith('test_')]


# Only unittest discovery is substituted. Real runner main, report writing and
# process exit run in a child. This fixture never qualifies application code.
RUNNER_CHILD = r'''
import importlib.util,json,sys,types,unittest
from pathlib import Path
from unittest.mock import patch
root,work,suite,mode=sys.argv[1:]
root=Path(root);work=Path(work)
spec=importlib.util.spec_from_file_location('runner',root/'tools'/('test_bp01.py' if suite=='BP01' else 'test_bp02.py'))
runner=importlib.util.module_from_spec(spec);spec.loader.exec_module(runner)
ids=json.loads((work/'ids.json').read_text()); cases=[]
na={
 'DiscoveryTests.test_windows_returns_unavailable_without_path_fallback':'N/A: Windows-specific backend denial',
 'BundleTests.test_windows_bundle_intake_is_unavailable':'N/A: Windows-specific bundle backend denial',
 'WindowsState.test_no_path_fallback':'N/A: Windows-specific backend denial'} if sys.platform in ('linux','darwin') else {
 'LifecycleTests.test_non_regular_payload_cannot_block_startup':'N/A: named FIFO is a POSIX-specific case'} if sys.platform=='win32' else {}
if mode=='missing':ids=ids[1:]
if mode=='empty':ids=[]
if mode=='duplicate':ids=ids+[ids[0]]
if mode=='unknown':ids=ids+['Unknown.test_invented']
for i,identity in enumerate(ids):
    cls,method=identity.split('.')
    def body(self, index=i, identity=identity):
        if identity in na:self.skipTest(na[identity]+(' forged' if mode=='wrong-na-reason' else ''))
        if index==0:
            if mode in ('skip','blocked','partial','notrun'):
                self.skipTest({'skip':'SKIP','blocked':'BLOCKED','partial':'PARTIAL','notrun':'NOT_RUN'}[mode]+': required fixture unavailable')
            if mode=='false-na':self.skipTest('N/A: invented qualification exemption')
            if mode=='fail':self.fail('Harness assertion failure')
            if mode=='error':raise RuntimeError('Harness test error')
            if mode=='subtest':
                with self.subTest(value='fixture'):self.fail('Harness failing subtest')
    case=type(cls,(unittest.TestCase,),{'__module__':'test_'+suite.lower(),method:body})(method)
    cases.append(case)
wheel=work/('missing.whl' if mode=='startup' else 'fixture.whl')
sys.argv=['runner','--wheel',str(wheel),'--temp-root',str(work/'temp'),'--output',str(work/'report.json')]
if suite!='BP01':sys.argv+=['--suite',suite]
with patch.object(unittest.defaultTestLoader,'loadTestsFromModule',return_value=unittest.TestSuite(cases)):
    if suite=='BP01':code=runner.main()
    else:
        def uninstall(*a):
            if mode=='cleanup':raise RuntimeError('Harness cleanup error')
            return {'state':'REMOVED'}
        lifecycle=types.SimpleNamespace(install=lambda *a:None,uninstall=uninstall)
        bootstrap=types.SimpleNamespace(admitted_load=lambda *a:None)
        def load(name,path):return lifecycle if name=='trusted_lifecycle' else bootstrap if name=='installed_bootstrap' else types.ModuleType(name)
        class FixtureConnection:
            def __enter__(self):return self
            def __exit__(self,*args):pass
            def execute(self,sql):
                return types.SimpleNamespace(fetchone=lambda:('fixture-only-source',)) if 'sqlite_source_id' in sql else [('FIXTURE_ONLY',)]
        provider=types.SimpleNamespace(sqlite_version='3.54.0',connect=lambda *a,**k:FixtureConnection())
        extension=types.SimpleNamespace(__file__=str(work/'fixture.whl'))
        with patch.object(runner,'load',side_effect=load),patch.dict(sys.modules,{'sqlite3':provider,'_sqlite3':extension}):code=runner.main()
raise SystemExit(code)
'''


# Real CI main and real child runner processes. Only build/measurement/native
# product dependencies are substituted; fixture reports cannot certify a wheel.
CI_CHILD = r'''
import importlib.util,json,os,subprocess,sys,types
from pathlib import Path
from unittest.mock import patch
root,work,mode=sys.argv[1:];root=Path(root);work=Path(work)
spec=importlib.util.spec_from_file_location('ci',root/'tools/ci.py')
ci=importlib.util.module_from_spec(spec);spec.loader.exec_module(ci)
original_run=subprocess.run
def child(argv,**kwargs):
    suite=argv[argv.index('--suite')+1] if '--suite' in argv else ('BP01' if 'test_bp01.py' in str(argv) else 'BP02')
    stage=work/('child-'+suite);stage.mkdir()
    (stage/'ids.json').write_text((work/(suite+'.json')).read_text())
    (stage/'fixture.whl').write_bytes(b'harness-only')
    child_mode='skip' if mode=='partial' and suite=='BP02' else 'fail' if mode=='false-failure-pass' and suite=='BP02' else 'pass'
    command=[sys.executable,'-I','-S','-B']+(['-O'] if sys.flags.optimize else [])+[str(work/'runner-child.py'),str(root),str(stage),suite,child_mode]
    process=original_run(command,capture_output=True,timeout=30)
    raw=(stage/'report.json').read_bytes();report=json.loads(raw)
    if suite=='BP02':
        if mode=='missing':report['cases'].pop(0);report['tests']-=1;report['passed']-=1
        if mode=='duplicate':report['cases'].append(dict(report['cases'][0]));report['tests']+=1;report['passed']+=1
        if mode=='unknown':report['cases'][0]['id']='Unknown.test_invented'
        if mode=='na':report['cases'][0].update(status='N/A',detail='N/A: invented');report['passed']-=1;report['not_applicable']=['N/A: invented']
        if mode=='no-cases':report.pop('cases')
        if mode=='totals':report['passed']+=1
        if mode=='wrong-platform':report['platform']='win32' if sys.platform!='win32' else 'darwin'
        if mode=='axes':report['qualification']['distribution']='PASS'
        if mode=='no-diagnostics':report.pop('execution_errors')
        if mode=='no-gate-errors':report.pop('gate_errors')
        if mode=='bad-gate-errors':report['gate_errors']='invalid'
        if mode=='contradictory-gate-errors':report['gate_errors']=['qualification failed']
        if mode=='wrong-suite':report['suite']='BP01'
        if mode=='wrong-catalog':report['catalog_sha256']='0'*64
        if mode=='bool-count':report['tests']=True
        if mode=='na-object':report['not_applicable']={}
        if mode=='raw-blocked':
            report['cases'][0].update(status='BLOCKED',detail='BLOCKED: required case')
            report['passed']-=1;report['skipped']=['BLOCKED: required case']
        if mode=='false-failure-pass':report['status']='PASS';report['qualification']['local_product']='PASS'
    if suite=='BP04' and mode=='below-floor':report['sqlite_observation']['version']='3.51.2'
    raw=json.dumps(report).encode()
    if suite=='BP02' and mode=='nan':raw=b'{"extra_observation":NaN,'+raw[1:]
    if suite=='BP02' and mode=='infinity':raw=b'{"extra_observation":Infinity,'+raw[1:]
    if suite=='BP02' and mode=='overflow':raw=b'{"extra_observation":1e309,'+raw[1:]
    if suite=='BP02' and mode=='malformed':raw=b'{"status":"PASS"'
    if suite=='BP02' and mode=='duplicate-key':raw=b'{"status":"PASS",'+raw[1:]
    output=Path(argv[argv.index('--output')+1])
    if not (suite=='BP02' and mode=='no-report'):output.write_bytes(raw)
    # Simulate an unreliable producer which always returns success; CI must check
    # content independently, not only propagate returncode or declared PASS.
    if mode!='runner-nonzero':process.returncode=0
    elif suite=='BP02':process.returncode=7
    return process
def install(wheel,target,*args):
    target.mkdir();return {'qualified_entrypoint':['fixture-only']}
def uninstall(target):target.rmdir();return {'state':'REMOVED'}
runtime={'python_version':'3.14.11','implementation':'cpython','executable_digest':'fixture','stdlib_digest':'fixture','stdlib_file_count':0}
lifecycle=types.SimpleNamespace(load_bootstrap=lambda:types.SimpleNamespace(fingerprint=lambda:runtime),install=install,uninstall=uninstall,APP_FILES={'arexon/__init__.py'},payload_files=lambda profile:{'arexon/__init__.py'},VERSION='fixture-only')
def build(*args):
    if mode=='build-error':raise RuntimeError('Harness build error')
    return {'wheel':str(work/'fixture.whl'),'sha256':'fixture','bytes':12,
            'version':'fixture-only','source_revision':None,'source_fingerprint':'fixture-source'}
builder=types.SimpleNamespace(build=build,clean_environment=lambda *a:os.environ.copy())
def load(name):return builder if name=='build' else lifecycle
def measure(*a):
    if mode=='measurement-error':raise RuntimeError('Harness measurement error')
    return {'returncode':0,'stderr_bytes':0,'elapsed_ns':1}
sys.argv=['ci','--work-dir',str(work/'pipeline'),'--backend-wheel',str(work/'fixture.whl')]
def run(argv,**kwargs):
    if '--output' in argv:return child(argv,**kwargs)
    return types.SimpleNamespace(stdout=b'{}',stderr=b'',returncode=0)
with patch.object(ci,'load',side_effect=load),patch.object(ci,'measure',side_effect=measure),patch.object(ci.subprocess,'run',side_effect=run):
    code=ci.main()
raise SystemExit(code)
'''


class RunnerExitTests(unittest.TestCase):
    def invoke(self, suite, mode='skip'):
        with tempfile.TemporaryDirectory() as name:
            work = Path(name)
            (work / 'ids.json').write_text(json.dumps(declared_cases(suite)))
            (work / 'fixture.whl').write_bytes(b'harness-only, never a product wheel')
            command = [sys.executable, '-I', '-S', '-B'] + (['-O'] if sys.flags.optimize else []) + ['-c', RUNNER_CHILD, str(ROOT), name, suite, mode]
            process = subprocess.run(command, capture_output=True, timeout=30)
            report = json.loads((work / 'report.json').read_text())
            retain('runner-'+suite,mode,process,{'report.json':(work/'report.json').read_bytes()})
            return process, report

    def test_required_skip_has_nonzero_process_exit_in_both_runners(self):
        for suite in ('BP01', 'BP02'):
            with self.subTest(suite=suite):
                process, report = self.invoke(suite)
                self.assertEqual(report['status'], 'PARTIAL', process.stderr.decode())
                self.assertNotEqual(process.returncode, 0, 'Required SKIP must fail qualification')

    def test_complete_real_unittest_success_and_declared_na(self):
        for suite in ('BP01','BP02','BP03','BP04'):
            with self.subTest(suite=suite):
                process, report=self.invoke(suite,'pass')
                self.assertEqual(process.returncode,0,report)
                self.assertEqual(report['status'],'PASS')
                self.assertEqual(report['qualification']['platform_qualification'],'NOT_RUN')
                self.assertEqual(len(report['cases']),len(declared_cases(suite)))
                expected=2 if suite=='BP03' and sys.platform in ('linux','darwin') else 1 if suite=='BP04' and sys.platform in ('linux','darwin') else 1 if suite=='BP01' and sys.platform=='win32' else 0
                self.assertEqual(len(report['not_applicable']),expected)

    def test_incomplete_failures_and_unjustified_na_never_exit_zero(self):
        for suite in ('BP01','BP02'):
            for mode in ('blocked','partial','notrun','false-na','fail','error','subtest','missing','empty','duplicate','unknown','startup'):
                with self.subTest(suite=suite,mode=mode):
                    process, report=self.invoke(suite,mode)
                    self.assertNotEqual(process.returncode,0,report)
                    self.assertNotEqual(report['status'],'PASS')
                    self.assertIn('cases',report)
                    self.assertIn('execution_errors',report)
                    if mode=='fail':self.assertIn('Harness assertion failure',str(report['cases']))
        process,report=self.invoke('BP02','cleanup')
        self.assertNotEqual(process.returncode,0)
        self.assertIn('Harness cleanup error',str(report['execution_errors']))
        process,report=self.invoke('BP01' if sys.platform=='win32' else 'BP03','wrong-na-reason')
        self.assertNotEqual(process.returncode,0)
        self.assertNotEqual(report['status'],'PASS')


class AggregateExitTests(unittest.TestCase):
    def invoke(self,mode):
        with tempfile.TemporaryDirectory() as name:
            work=Path(name)
            for suite in ('BP01','BP02','BP03','BP04'):
                (work/(suite+'.json')).write_text(json.dumps(declared_cases(suite)))
            (work/'fixture.whl').write_bytes(b'harness-only')
            (work/'runner-child.py').write_text(RUNNER_CHILD)
            command=[sys.executable,'-I','-S','-B']+(['-O'] if sys.flags.optimize else [])+['-c',CI_CHILD,str(ROOT),name,mode]
            process=subprocess.run(command,capture_output=True,timeout=60)
            artifacts=work/'pipeline/artifacts'
            report=json.loads((artifacts/'bp04-result.json').read_text())
            retained={p.name:p.read_bytes() for p in artifacts.iterdir()}
            retain('aggregate',mode,process,retained)
            return process,report,retained

    def test_complete_child_runners_and_aggregate_exit_zero(self):
        process,report,retained=self.invoke('pass')
        self.assertEqual(process.returncode,0,process.stderr.decode())
        self.assertEqual(report['status'],'PASS')
        self.assertEqual(report['qualification']['distribution'],'NOT_RUN')
        self.assertIsNone(report['package_source_revision'])
        self.assertEqual(report['build_input_fingerprint'], 'fixture-source')
        self.assertEqual(report['package_version'], 'fixture-only')
        self.assertEqual(len([s for s in retained if s.endswith('-tests.json')]),4)

    def test_forged_incomplete_and_failed_reports_exit_nonzero(self):
        for mode in ('partial','false-failure-pass','missing','duplicate','unknown','na','no-cases','totals',
                     'wrong-platform','axes','no-diagnostics','no-gate-errors','bad-gate-errors','contradictory-gate-errors',
                     'wrong-suite','wrong-catalog','bool-count','na-object','raw-blocked',
                     'below-floor','malformed','duplicate-key','nan','infinity','overflow','no-report','runner-nonzero'):
            with self.subTest(mode=mode):
                process,report,retained=self.invoke(mode)
                self.assertNotEqual(process.returncode,0,report)
                self.assertNotEqual(report['status'],'PASS')
                self.assertIn('bp02.stdout.log',retained)
                self.assertIn('bp02.stderr.log',retained)
                self.assertIn('bp01-tests.json',retained)
                if mode=='malformed':self.assertEqual(retained['bp02-tests.json'],b'{"status":"PASS"')
                if mode=='no-report':self.assertIn('bp02.runner-error.log',retained)
                if mode=='runner-nonzero':
                    self.assertEqual(report['stages']['BP02']['status'],'FAIL')
                    self.assertEqual(report['stages']['BP02']['report_status'],'PASS')
                    self.assertEqual(json.loads(retained['bp02-tests.json'])['status'],'PASS')

    def test_build_and_late_errors_preserve_diagnostics(self):
        for mode in ('build-error','measurement-error'):
            with self.subTest(mode=mode):
                process,report,retained=self.invoke(mode)
                self.assertNotEqual(process.returncode,0)
                self.assertEqual(report['status'],'FAIL')
                self.assertIn('pipeline-error.log',retained)
                if mode=='measurement-error':self.assertIn('bp04-tests.json',retained)


class ApplicabilityPolicyTests(unittest.TestCase):
    def test_explicit_three_os_profiles_on_data_not_native_execution(self):
        import importlib.util
        spec=importlib.util.spec_from_file_location('policy',ROOT/'tools/qualification.py')
        q=importlib.util.module_from_spec(spec);spec.loader.exec_module(q)
        import hashlib
        for platform in ('linux','darwin','win32'):
            for suite in ('BP01','BP02','BP03','BP04'):
                na={}
                if platform in ('linux','darwin') and suite=='BP03':na={
                    'DiscoveryTests.test_windows_returns_unavailable_without_path_fallback':'N/A: Windows-specific backend denial',
                    'BundleTests.test_windows_bundle_intake_is_unavailable':'N/A: Windows-specific bundle backend denial'}
                if platform in ('linux','darwin') and suite=='BP04':na={'WindowsState.test_no_path_fallback':'N/A: Windows-specific backend denial'}
                if platform=='win32' and suite=='BP01':na={'LifecycleTests.test_non_regular_payload_cannot_block_startup':'N/A: named FIFO is a POSIX-specific case'}
                cases=[{'id':i,'status':'N/A' if i in na else 'PASS','detail':na.get(i,'')} for i in declared_cases(suite)]
                report=dict(profile='local-product-v1',suite=suite,platform=platform,
                    catalog_sha256=hashlib.sha256((ROOT/'tools/qualification-cases.json').read_bytes()).hexdigest(),
                    tests=len(cases),cases=cases,passed=len(cases)-len(na),failures=0,errors=0,
                    not_applicable=[c['detail'] for c in cases if c['status']=='N/A'],skipped=[],
                    execution_errors=[],gate_errors=[],status='PASS',qualification={'local_product':'PASS','native_profile':'NOT_RUN','platform_qualification':'NOT_RUN','distribution':'NOT_RUN'})
                if suite=='BP04':report['sqlite_observation']={'version':'3.54.0'}
                with self.subTest(platform=platform,suite=suite):
                    self.assertEqual(q.validate(report,suite,platform),('PASS',[]))
                    mandatory=next(c for c in cases if c['status']=='PASS');mandatory.update(status='N/A',detail='N/A: invented')
                    report['passed']-=1;report['not_applicable'].append('N/A: invented')
                    self.assertNotEqual(q.validate(report,suite,platform)[0],'PASS')


if __name__ == '__main__':
    unittest.main()
