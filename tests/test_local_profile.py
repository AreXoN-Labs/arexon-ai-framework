"""Trusted local admission remains explicit, platform-scoped and fail closed."""
import importlib.util
import json
from pathlib import Path
import platform
import unittest
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('local_qualification',ROOT/'tools/qualification.py')
q=importlib.util.module_from_spec(spec);spec.loader.exec_module(q)

class LocalProfileTests(unittest.TestCase):
    def complete(self):
        cases=[dict(id=k,status='PASS',detail='') for k in q.catalog()['BP04']]
        for c in cases:
            if c['id'] in q.allowed_na('BP04','darwin'):
                c.update(status='SKIP',detail=q.allowed_na('BP04','darwin')[c['id']])
        result=type('Result',(),dict(cases=cases,testsRun=len(cases)))()
        return q.make_report('BP04',result,qualification_profile='trusted-local-macos-v1',
            payload_profile='bp05',local_admission={'trusted_code_only':True,'platform_controls':'UNCHANGED','architecture':platform.machine()},
            sqlite_observation={'version':'3.51.3'})
    def test_explicit_local_profile_needs_actual_complete_cases(self):
        report=self.complete();self.assertEqual(report['profile'],'trusted-local-macos-v1')
        self.assertEqual(q.exit_code(report,'BP04'),0)
        report['cases'][0]['status']='SKIP'
        self.assertNotEqual(q.exit_code(report,'BP04'),0)
    def test_local_profile_cannot_admit_another_os_or_payload_or_missing_controls(self):
        for change in ('payload','controls','platform','missing'):
            report=self.complete()
            if change=='payload':report['payload_profile']='bp04'
            elif change=='controls':report['local_admission']['platform_controls']='DISABLED'
            elif change=='platform':report['platform']='linux'
            else:del report['local_admission']
            self.assertNotEqual(q.exit_code(report,'BP04'),0)
    def test_false_local_native_or_distribution_pass_is_rejected(self):
        for axis in ('native_profile','platform_qualification','distribution'):
            report=self.complete();report['qualification'][axis]='PASS'
            self.assertNotEqual(q.exit_code(report,'BP04'),0)

class LocalProfileProcessTests(unittest.TestCase):
    def child(self,kind,mode):
        import tempfile,subprocess,sys
        spec=importlib.util.spec_from_file_location('gate_fixture',ROOT/'tests/test_qualification_gate.py')
        fixture=importlib.util.module_from_spec(spec);spec.loader.exec_module(fixture)
        runner=fixture.RUNNER_CHILD.replace("if suite!='BP01':sys.argv+=['--suite',suite]", "sys.argv+=['--payload-profile','bp05','--qualification-profile','trusted-local-macos-v1']\nif suite!='BP01':sys.argv+=['--suite',suite]")
        runner=runner.replace('install=lambda *a:None','install=lambda *a,**k:None')
        with tempfile.TemporaryDirectory() as name:
            work=Path(name);(work/'fixture.whl').write_bytes(b'fixture only')
            if kind=='runner':
                (work/'ids.json').write_text(json.dumps(fixture.declared_cases('BP02')))
                code=runner;args=[str(ROOT),name,'BP02',mode]
            else:
                for suite in ('BP01','BP02','BP03','BP04'):(work/(suite+'.json')).write_text(json.dumps(fixture.declared_cases(suite)))
                (work/'runner-child.py').write_text(runner)
                code=fixture.CI_CHILD.replace('def build(*args):','def build(*args,**kwargs):').replace('def install(wheel,target,*args):','def install(wheel,target,*args,**kwargs):')
                code=code.replace("def child(argv,**kwargs):", "def child(argv,**kwargs):\n    assert argv[argv.index('--payload-profile')+1]=='bp05'\n    assert argv[argv.index('--qualification-profile')+1]=='trusted-local-macos-v1'")
                code=code.replace("def run(argv,**kwargs):", "sys.argv+=['--payload-profile','bp05','--qualification-profile','trusted-local-macos-v1']\ndef run(argv,**kwargs):")
                args=[str(ROOT),name,mode]
            process=subprocess.run([sys.executable,'-I','-S','-B','-c',code,*args],capture_output=True,timeout=60)
            path=work/'report.json' if kind=='runner' else work/'pipeline/artifacts/bp04-result.json'
            report=json.loads(path.read_bytes())
            return process,report
    def test_real_runner_exit_with_local_profile_accepts_complete_and_rejects_missing(self):
        for mode in ('pass','missing','false-na','blocked'):
            process,report=self.child('runner',mode)
            self.assertEqual(process.returncode==0,mode=='pass',process.stderr.decode())
            self.assertEqual(report['profile'],'trusted-local-macos-v1')
    def test_real_aggregator_forwards_profiles_and_rejects_forged_pass(self):
        for mode in ('pass','missing','false-failure-pass','axes'):
            process,report=self.child('aggregate',mode)
            self.assertEqual(process.returncode==0,mode=='pass',process.stderr.decode())
            self.assertEqual(report['profile'],'trusted-local-macos-v1')

    def test_missing_retained_backend_fails_before_build_with_local_diagnostic(self):
        import tempfile,subprocess,sys
        with tempfile.TemporaryDirectory() as name:
            work=Path(name)/'work'
            process=subprocess.run([sys.executable,'-I','-S','-B',str(ROOT/'tools/ci.py'),'--work-dir',str(work),'--payload-profile','bp05','--qualification-profile','trusted-local-macos-v1'],capture_output=True,timeout=30)
            self.assertNotEqual(process.returncode,0)
            report=json.loads((work/'artifacts/bp04-result.json').read_bytes())
            self.assertEqual(report['profile'],'trusted-local-macos-v1')
            self.assertIn('requires the retained explicit backend wheel',report['execution_errors'][0])
            self.assertFalse((work/'build').exists())

if __name__=='__main__':unittest.main()
