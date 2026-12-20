#!/usr/bin/env python3
"""Build, install, exercise, measure and uninstall BP01 in an owned test workspace."""
import sys
sys.dont_write_bytecode = True
import argparse
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import platform
import statistics
import subprocess
import time
import urllib.request
import traceback

REPO=Path(__file__).resolve().parents[1]
BACKEND_URL='https://files.pythonhosted.org/packages/ef/55/6dc6d6bb953bdfc52519a0059592c52b6e3b8ad51cf8256dffceb55b0610/setuptools-84.2.1-py3-none-any.whl'
BACKEND_SHA='ca140b45d5325a9478f880e351484f62fef15f336462e449ca0c03c873d589c2'


def load(name):
    spec=importlib.util.spec_from_file_location('owned_'+name,REPO/'tools'/f'{name}.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module


qualification=load('qualification')


def run_suites(wheel, work, env, artifacts, *, payload_profile='bp04', qualification_profile=qualification.PROFILE):
    """Retain child logs/raw reports before independently checking their claims."""
    reports={};issues=[];stages={}
    for suite in ('BP01','BP02','BP03','BP04'):
        output=artifacts/(suite.lower()+'-tests.json')
        script='test_bp01.py' if suite=='BP01' else 'test_bp02.py'
        argv=[sys.executable,'-I','-S','-B',str(REPO/'tools'/script),'--wheel',str(wheel),
              '--temp-root',str(work/(suite.lower()+'-tests')),'--output',str(output)]
        if suite in ('BP03','BP04'):argv+=['--suite',suite]
        if payload_profile!='bp04':argv+=['--payload-profile',payload_profile]
        if qualification_profile!=qualification.PROFILE:argv+=['--qualification-profile',qualification_profile]
        try:
            process=subprocess.run(argv,env=env,capture_output=True,timeout=240)
            (artifacts/(suite.lower()+'.stdout.log')).write_bytes(process.stdout)
            (artifacts/(suite.lower()+'.stderr.log')).write_bytes(process.stderr)
            sys.stderr.write(process.stderr.decode('utf-8',errors='replace'))
            # Size and duplicate-key validation are independent of runner exit.
            def unique(pairs):
                obj={}
                for key,value in pairs:
                    if key in obj:raise ValueError('Duplicate report key')
                    obj[key]=value
                return obj
            if output.stat().st_size>2097152:raise ValueError('Oversized report')
            def reject_constant(value):
                raise ValueError('Non-JSON numeric constant: '+value)
            def finite_float(value):
                number=float(value)
                if not math.isfinite(number):raise ValueError('Unrepresentable JSON number')
                return number
            report=json.loads(output.read_bytes(),object_pairs_hook=unique,
                              parse_constant=reject_constant,parse_float=finite_float)
            status,errors=qualification.validate(report,suite)
            if report.get('profile')!=qualification_profile or (payload_profile!='bp04' and report.get('payload_profile')!=payload_profile):errors.append('Runner profile mismatch')
            if process.returncode:errors.append('Runner exit nonzero: '+str(process.returncode))
            reports[suite]=report
            stages[suite]={'status':'FAIL' if errors else status,
                           'report_status':report.get('status') if type(report) is dict else None,
                           'exit_code':process.returncode,'gate_errors':errors}
            if errors or status!='PASS':issues.append(suite+' qualification incomplete/failed')
        except Exception as error:
            # Raw report (including invalid JSON) is never overwritten by a verdict.
            if isinstance(error,subprocess.TimeoutExpired):
                (artifacts/(suite.lower()+'.stdout.log')).write_bytes(error.stdout or b'')
                (artifacts/(suite.lower()+'.stderr.log')).write_bytes(error.stderr or b'')
            detail=traceback.format_exc()
            (artifacts/(suite.lower()+'.runner-error.log')).write_text(detail)
            stages[suite]={'status':'FAIL','exit_code':None,'gate_errors':[detail]}
            issues.append(suite+' report unavailable/invalid')
    summary={'status':'FAIL' if issues else 'PASS','profile':qualification_profile,'payload_profile':payload_profile,
             'scope':'Installed local-product BP01-BP04 tests only; no native/platform/distribution qualification',
             'qualification':{'local_product':'FAIL' if issues else 'PASS','native_profile':'NOT_RUN',
                              'platform_qualification':'NOT_RUN','distribution':'NOT_RUN'},
             'stages':stages,'gate_errors':issues}
    qualification.write_report(artifacts/'qualification-result.json',summary)
    return reports,summary


def measure(argv, env):
    start=time.perf_counter_ns()
    process=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env)
    if hasattr(os,'wait4'):
        deadline=time.monotonic()+30
        while True:
            pid,status,usage=os.wait4(process.pid,os.WNOHANG)
            if pid:break
            if time.monotonic()>deadline:
                process.kill();_,status,usage=os.wait4(process.pid,0);break
            time.sleep(0.005)
        process.returncode=os.waitstatus_to_exitcode(status)
        stdout=process.stdout.read();stderr=process.stderr.read();process.stdout.close();process.stderr.close()
        user=int(usage.ru_utime*1000000000);system=int(usage.ru_stime*1000000000)
        rss=int(usage.ru_maxrss)*(1 if sys.platform=='darwin' else 1024)
        source='wait4: fresh single child; CPU seconds converted to ns; RSS Darwin bytes/Linux KiB converted to bytes'
    else:
        stdout,stderr=process.communicate(timeout=30);user=system=rss=None
        source='Wall time available; native per-child CPU/RSS collector unavailable on this platform'
    return {'elapsed_ns':time.perf_counter_ns()-start,'cpu_user_ns':user,'cpu_system_ns':system,
            'peak_rss_bytes':rss,'returncode':process.returncode,'collector':source,
            'stdout_bytes':len(stdout),'stderr_bytes':len(stderr),
            'filesystem_input_ops':int(usage.ru_inblock) if hasattr(os,'wait4') else None,
            'filesystem_output_ops':int(usage.ru_oublock) if hasattr(os,'wait4') else None}


def execute(args,work,artifacts):
    qualification.admit_profile(args.qualification_profile,args.payload_profile)
    if args.qualification_profile==qualification.LOCAL_PROFILE and args.backend_wheel is None:
        raise ValueError('Trusted local profile requires the retained explicit backend wheel; no network intake')
    builder=load('build');lifecycle=load('lifecycle')
    runtime=lifecycle.load_bootstrap().fingerprint()  # Exact version checked before any product tests.
    if args.backend_wheel:
        backend=args.backend_wheel.resolve(strict=True)
    else:
        backend=work/'setuptools-84.2.1-py3-none-any.whl'
        with urllib.request.urlopen(BACKEND_URL,timeout=60) as response:
            raw=response.read(2097153)
        if len(raw)>2097152 or hashlib.sha256(raw).hexdigest()!=BACKEND_SHA:raise ValueError('Backend integrity')
        backend.write_bytes(raw)
    options={} if args.payload_profile=='bp04' else {'profile':args.payload_profile}
    built=builder.build(backend,work/'build',**options)
    wheel=Path(built['wheel'])
    import shutil
    shutil.copyfile(wheel,artifacts/wheel.name)
    env=builder.clean_environment(work/'test-home');(work/'test-home').mkdir()
    reports,summary=run_suites(wheel,work,env,artifacts,payload_profile=args.payload_profile,qualification_profile=args.qualification_profile)
    if summary['status']!='PASS':
        qualification.write_report(artifacts/'bp04-result.json',summary)
        return 1
    tests,bp02_tests,bp03_tests,bp04_tests=[reports[s] for s in ('BP01','BP02','BP03','BP04')]
    target=work/'measured-install';receipt=lifecycle.install(wheel,target,built['sha256'],**options)
    argv=receipt['qualified_entrypoint']+['--format','json','doctor','runtime']
    samples=[measure(argv,env) for _ in range(7)]
    if any(s['returncode'] or s['stderr_bytes'] for s in samples):raise ValueError('Measurement attempt failed')
    diagnostic=subprocess.run(argv,env=env,capture_output=True,check=True,timeout=30)
    observation=json.loads(diagnostic.stdout)
    installed_bytes=sum(p.stat().st_size for p in target.rglob('*') if p.is_file())
    removed=lifecycle.uninstall(target)
    if removed['state']!='REMOVED' or target.exists():raise ValueError('Measured install uninstall failed')
    files=sorted(lifecycle.payload_files(args.payload_profile))
    source_identity=hashlib.sha256()
    for name in ['pyproject.toml','README.md','LICENSE']+['src/'+n for n in files]:
        source_identity.update(name.encode()+b'\0'+hashlib.sha256((REPO/name).read_bytes()).digest())
    result={'status':tests['status'],'scope':'BP01 actual applicable product cases only; no full framework/client/security certification',
            'package_source_fingerprint_sha256':source_identity.hexdigest(),
            'package_source_revision':built['source_revision'],'build_input_fingerprint':built['source_fingerprint'],
            'package_version':built['version'],'python':runtime['python_version'],'implementation':runtime['implementation'],
            'os':platform.system(),'os_release':platform.release(),'architecture':platform.machine(),
            'wheel_name':wheel.name,'wheel_sha256':built['sha256'],'wheel_bytes':built['bytes'],
            'installed_logical_bytes':installed_bytes,'runtime_dependencies':0,'build_backend':'setuptools84.2.1 (build-only; vendors separately licensed)',
            'runtime_binary_sha256':runtime['executable_digest'],'runtime_code_inventory_sha256':runtime['stdlib_digest'],
            'runtime_code_file_count':runtime['stdlib_file_count'],'tests':tests,'installation':'PASS','uninstallation':'PASS',
            'runtime_observation':observation,'measurements':samples,'median_startup_ns':int(statistics.median(s['elapsed_ns'] for s in samples)),
            'measurement_scope':'Fresh CLI process each attempt including interpreter/bootstrap/full admitted code inventory; filesystem cache uncontrolled after tests; POSIX reap polling adds up to 5ms scheduler observation delay',
            'disk_read_bytes':None,'disk_write_bytes':None,'disk_counter_reason':'No portable native byte-I/O collector; audited runtime test forbids app writes, SQLite, network and child processes',
            'token_usage':None,'token_reason':'No model/provider invoked; no token-saving claim',
            'future_project_native_integration':'NOT_RUN','profile':args.qualification_profile,'payload_profile':args.payload_profile,
            'qualification':summary['qualification']}
    (artifacts/'bp01-result.json').write_text(json.dumps(result,indent=2)+'\n')
    combined=dict(result)
    combined.update(scope='BP02 actual installed contracts/policy/source plus full available BP01 regression; no full UCF/BP08 closure',bp01_regression=tests,bp02_tests=bp02_tests,
                    status='PARTIAL' if tests['status']=='PARTIAL' or bp02_tests['status']=='PARTIAL' else 'PASS',
                    source_path_backend=('Explicit read-only local NTFS handle admission; shipped hosts remain opt-out'
                                         if os.name == 'nt' else 'POSIX anchored no-follow descriptors'),
                    source_git_backend='Local bounded loose sha1/sha256 objects only; packed/worktree/remote backends unqualified')
    (artifacts/'bp02-result.json').write_text(json.dumps(combined,indent=2)+'\n')
    bp03=dict(combined)
    bp03.update(scope='BP03 actual metadata/hierarchy plus available BP01/BP02 regression; no native/parity/BP08 qualification',bp03_tests=bp03_tests,
                status='PARTIAL' if combined['status']=='PARTIAL' or bp03_tests['status']=='PARTIAL' else 'PASS')
    (artifacts/'bp03-result.json').write_text(json.dumps(bp03,indent=2)+'\n')
    bp04=dict(bp03)
    bp04.update(scope='BP04 admitted project metadata state/journal/rights plus full available BP01-BP03 regression; no native/parity/BP08 qualification',bp04_tests=bp04_tests,status='PARTIAL' if bp03['status']=='PARTIAL' or bp04_tests['status']=='PARTIAL' else 'PASS')
    (artifacts/'bp04-result.json').write_text(json.dumps(bp04,indent=2)+'\n')
    print(json.dumps({k:bp04[k] for k in ('status','package_version','python','os','architecture','wheel_bytes','median_startup_ns')},indent=2))
    return 0


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work-dir',type=Path,required=True)
    parser.add_argument('--backend-wheel',type=Path)
    parser.add_argument('--payload-profile',choices=('bp04','bp05','mvp-next','intensive-02','intensive-03','intensive-core','native-library','intelligent-rules'),default='bp04')
    parser.add_argument('--qualification-profile',choices=qualification.PROFILES,default=qualification.PROFILE)
    args=parser.parse_args();work=args.work_dir.resolve()
    work.parent.mkdir(parents=True,exist_ok=True);work.mkdir(mode=0o700)
    artifacts=work/'artifacts';artifacts.mkdir()
    try:
        return execute(args,work,artifacts)
    except Exception:
        detail=traceback.format_exc()
        (artifacts/'pipeline-error.log').write_text(detail)
        # Preserve stage/raw evidence even if build, measurement or cleanup fails.
        summary={'status':'FAIL','profile':args.qualification_profile,'payload_profile':args.payload_profile,'execution_errors':[detail],
                 'qualification':{'local_product':'FAIL','native_profile':'NOT_RUN',
                                  'platform_qualification':'NOT_RUN','distribution':'NOT_RUN'}}
        qualification.write_report(artifacts/'bp04-result.json',summary)
        return 1


if __name__=='__main__':raise SystemExit(main())
