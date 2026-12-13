#!/usr/bin/env python3
"""Build, install, exercise, measure and uninstall BP01 in an owned test workspace."""
import sys
sys.dont_write_bytecode = True
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import statistics
import subprocess
import time
import urllib.request

REPO=Path(__file__).resolve().parents[1]
BACKEND_URL='https://files.pythonhosted.org/packages/ef/55/6dc6d6bb953bdfc52519a0059592c52b6e3b8ad51cf8256dffceb55b0610/setuptools-84.2.1-py3-none-any.whl'
BACKEND_SHA='ca140b45d5325a9478f880e351484f62fef15f336462e449ca0c03c873d589c2'


def load(name):
    spec=importlib.util.spec_from_file_location('owned_'+name,REPO/'tools'/f'{name}.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module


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


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work-dir',type=Path,required=True)
    parser.add_argument('--backend-wheel',type=Path)
    args=parser.parse_args();work=args.work_dir.resolve();work.parent.mkdir(parents=True,exist_ok=True);work.mkdir(mode=0o700)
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
    built=builder.build(backend,work/'build')
    wheel=Path(built['wheel']);artifacts=work/'artifacts';artifacts.mkdir()
    import shutil
    shutil.copyfile(wheel,artifacts/wheel.name)
    env=builder.clean_environment(work/'test-home');(work/'test-home').mkdir()
    test_output=work/'product-tests.json'
    result=subprocess.run([sys.executable,'-I','-S',str(REPO/'tools/test_bp01.py'),'--wheel',str(wheel),
                           '--temp-root',str(work/'tests'),'--output',str(test_output)],env=env,capture_output=True,timeout=240)
    # Full failure diagnostics remain in CI's public ephemeral-runner log; never include host secrets.
    sys.stderr.write(result.stderr.decode('utf-8',errors='replace'))
    if result.returncode:raise ValueError('Actual product tests failed')
    tests=json.loads(test_output.read_text())
    bp02_output=work/'bp02-tests.json'
    bp02_process=subprocess.run([sys.executable,'-I','-S',str(REPO/'tools/test_bp02.py'),'--wheel',str(wheel),
                                '--temp-root',str(work/'bp02-tests'),'--output',str(bp02_output)],env=env,capture_output=True,timeout=240)
    sys.stderr.write(bp02_process.stderr.decode('utf-8',errors='replace'))
    if bp02_process.returncode:raise ValueError('BP02 product tests failed')
    bp02_tests=json.loads(bp02_output.read_bytes())
    bp03_output=work/'bp03-tests.json'
    bp03_process=subprocess.run([sys.executable,'-I','-S',str(REPO/'tools/test_bp02.py'),'--suite','BP03','--wheel',str(wheel),
                                '--temp-root',str(work/'bp03-tests'),'--output',str(bp03_output)],env=env,capture_output=True,timeout=240)
    sys.stderr.write(bp03_process.stderr.decode('utf-8',errors='replace'))
    if bp03_process.returncode:raise ValueError('BP03 product tests failed')
    bp03_tests=json.loads(bp03_output.read_bytes())
    bp04_output=work/'bp04-tests.json'
    bp04_process=subprocess.run([sys.executable,'-I','-S',str(REPO/'tools/test_bp02.py'),'--suite','BP04','--wheel',str(wheel),
                                '--temp-root',str(work/'bp04-tests'),'--output',str(bp04_output)],env=env,capture_output=True,timeout=240)
    sys.stderr.write(bp04_process.stderr.decode('utf-8',errors='replace'))
    if bp04_process.returncode:raise ValueError('BP04 product tests failed')
    bp04_tests=json.loads(bp04_output.read_bytes())
    target=work/'measured-install';receipt=lifecycle.install(wheel,target,built['sha256'])
    argv=receipt['qualified_entrypoint']+['--format','json','doctor','runtime']
    samples=[measure(argv,env) for _ in range(7)]
    if any(s['returncode'] or s['stderr_bytes'] for s in samples):raise ValueError('Measurement attempt failed')
    diagnostic=subprocess.run(argv,env=env,capture_output=True,check=True,timeout=30)
    observation=json.loads(diagnostic.stdout)
    installed_bytes=sum(p.stat().st_size for p in target.rglob('*') if p.is_file())
    removed=lifecycle.uninstall(target)
    if removed['state']!='REMOVED' or target.exists():raise ValueError('Measured install uninstall failed')
    files=sorted(lifecycle.APP_FILES)
    source_identity=hashlib.sha256()
    for name in ['pyproject.toml','README.md','LICENSE']+['src/'+n for n in files]:
        source_identity.update(name.encode()+b'\0'+hashlib.sha256((REPO/name).read_bytes()).digest())
    result={'status':tests['status'],'scope':'BP01 actual applicable product cases only; no full framework/client/security certification',
            'package_source_fingerprint_sha256':source_identity.hexdigest(),'package_version':lifecycle.VERSION,'python':runtime['python_version'],'implementation':runtime['implementation'],
            'os':platform.system(),'os_release':platform.release(),'architecture':platform.machine(),
            'wheel_name':wheel.name,'wheel_sha256':built['sha256'],'wheel_bytes':built['bytes'],
            'installed_logical_bytes':installed_bytes,'runtime_dependencies':0,'build_backend':'setuptools84.2.1 (build-only; vendors separately licensed)',
            'runtime_binary_sha256':runtime['executable_digest'],'runtime_code_inventory_sha256':runtime['stdlib_digest'],
            'runtime_code_file_count':runtime['stdlib_file_count'],'tests':tests,'installation':'PASS','uninstallation':'PASS',
            'runtime_observation':observation,'measurements':samples,'median_startup_ns':int(statistics.median(s['elapsed_ns'] for s in samples)),
            'measurement_scope':'Fresh CLI process each attempt including interpreter/bootstrap/full admitted code inventory; filesystem cache uncontrolled after tests; POSIX reap polling adds up to 5ms scheduler observation delay',
            'disk_read_bytes':None,'disk_write_bytes':None,'disk_counter_reason':'No portable native byte-I/O collector; audited runtime test forbids app writes, SQLite, network and child processes',
            'token_usage':None,'token_reason':'No model/provider invoked; no token-saving claim',
            'future_project_native_integration':'NOT_RUN'}
    (artifacts/'bp01-result.json').write_text(json.dumps(result,indent=2)+'\n')
    combined=dict(result)
    combined.update(scope='BP02 actual installed contracts/policy/source plus full available BP01 regression; no full UCF/BP08 closure',bp01_regression=tests,bp02_tests=bp02_tests,
                    status='PARTIAL' if tests['status']=='PARTIAL' or bp02_tests['status']=='PARTIAL' else 'PASS',
                    source_path_backend='POSIX anchored no-follow descriptors; Windows source reads UNAVAILABLE',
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


if __name__=='__main__':main()
