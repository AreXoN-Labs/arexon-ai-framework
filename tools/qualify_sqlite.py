#!/usr/bin/env python3
"""SQ-COMPAT-01 isolated native-helper research, never product admission.

Installs the owned wheel with the existing lifecycle, uses its real private C06
connection helper on disposable data, and proves public build admission unchanged.
No SQLiteBuild/ProjectStore bypass, floor change, foreign code or system mutation.
"""
import sys
sys.dont_write_bytecode=True
import argparse
import ctypes
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import sqlite3
import subprocess
import tempfile
import time

ROOT=Path(__file__).resolve().parents[1]


def load(name):
    spec=importlib.util.spec_from_file_location('owned_'+name,ROOT/'tools'/(name+'.py'))
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module


def sha(raw):return 'sha256:'+hashlib.sha256(raw).hexdigest()
def json_digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def child(code,*args):
    p=subprocess.run([sys.executable,'-I','-S','-c',code,*map(str,args)],capture_output=True,timeout=15)
    if p.returncode not in (0,5,23,24):raise AssertionError('Owned child unexpected exit; raw details withheld')
    return p.returncode,p.stdout


MODE_CHILD="""import sqlite3,sys
c=sqlite3.connect(sys.argv[1],timeout=0.15,autocommit=True)
try:
 r=c.execute('PRAGMA journal_mode=WAL').fetchone()
 sys.exit(0 if r==('wal',) else 7)
except sqlite3.OperationalError as e:sys.exit(5 if e.sqlite_errorcode&255==sqlite3.SQLITE_BUSY else 7)
finally:c.close()
"""
CRASH_CHILD="""import sqlite3,sys,os,time
from pathlib import Path
c=sqlite3.connect(sys.argv[1],autocommit=True)
c.execute('PRAGMA synchronous=FULL');c.execute('PRAGMA cache_size=1');c.execute('BEGIN IMMEDIATE')
c.execute('UPDATE durable SET payload=?',(b'changed'*2048,))
if sys.argv[2]=='committed':c.execute('COMMIT');os._exit(24)
if sys.argv[2]=='abrupt':os._exit(23)
Path(sys.argv[3]).write_text('READY')
deadline=time.monotonic()+5
while time.monotonic()<deadline:time.sleep(0.01)
os._exit(25)
"""
CAS_CHILD="""import sqlite3,sys,json,time
from pathlib import Path
p=json.loads(sys.argv[2]);c=sqlite3.connect(sys.argv[1],timeout=2,autocommit=True)
c.execute('PRAGMA foreign_keys=ON');c.execute('PRAGMA synchronous=FULL')
Path(sys.argv[4]).write_text('READY');deadline=time.monotonic()+8
while not Path(sys.argv[3]).exists():
 if time.monotonic()>deadline:sys.exit(7)
 time.sleep(0.005)
try:
 c.execute('BEGIN IMMEDIATE');won=c.execute(Path(sys.argv[5]).read_text(),p).rowcount==1
 if won:assert c.execute('UPDATE projects SET generation=generation+1 WHERE project_id=? AND generation=? AND fence=1',(p['project_id'],p['expected_generation'])).rowcount==1
 c.execute('COMMIT' if won else 'ROLLBACK');print(json.dumps({'cas':'WON' if won else 'CONFLICT'}))
finally:c.close()
"""


def wait_markers(paths,processes):
    deadline=time.monotonic()+8
    while not all(p.is_file() for p in paths):
        if any(p.poll() is not None for p in processes) or time.monotonic()>deadline:raise AssertionError('Owned child readiness failed')
        time.sleep(0.005)


def native_provider():
    """Public C API from the already loaded SQLite image, never find/load another."""
    import _sqlite3
    extension=Path(_sqlite3.__file__)
    observed={'python_extension_sha256':sha(extension.read_bytes()),'provider_authentication':'NOT_QUALIFIED','backports':'NOT_INFERRED','default_vfs':None,'provider_sha256':None}
    try:
        if os.name=='nt':
            kernel=ctypes.WinDLL('kernel32',use_last_error=True)
            kernel.GetModuleHandleW.argtypes=[ctypes.c_wchar_p];kernel.GetModuleHandleW.restype=ctypes.c_void_p
            handle=kernel.GetModuleHandleW('sqlite3.dll')
            if not handle:raise ValueError('Already-loaded provider unavailable')
            api=ctypes.CDLL(None,handle=handle)
        else:api=ctypes.CDLL(str(extension))  # Existing module image/dependency handle.
        api.sqlite3_libversion.argtypes=[];api.sqlite3_libversion.restype=ctypes.c_char_p
        api.sqlite3_sourceid.argtypes=[];api.sqlite3_sourceid.restype=ctypes.c_char_p
        with sqlite3.connect(':memory:',autocommit=True) as con:expected=con.execute('SELECT sqlite_source_id()').fetchone()[0]
        if api.sqlite3_libversion().decode()!=sqlite3.sqlite_version or api.sqlite3_sourceid().decode()!=expected:raise ValueError('C API identity mismatch')
        class Prefix(ctypes.Structure):
            _fields_=[('version',ctypes.c_int),('file_size',ctypes.c_int),('path_size',ctypes.c_int),('next',ctypes.c_void_p),('name',ctypes.c_char_p)]
        api.sqlite3_vfs_find.argtypes=[ctypes.c_char_p];api.sqlite3_vfs_find.restype=ctypes.POINTER(Prefix)
        vfs=api.sqlite3_vfs_find(None)
        if not vfs:raise ValueError('No default VFS')
        observed['default_vfs']=vfs.contents.name.decode();observed['C_API_matches_binding']='PASS'
        provider=None
        if os.name=='nt':
            kernel.GetModuleFileNameW.argtypes=[ctypes.c_void_p,ctypes.c_wchar_p,ctypes.c_uint];kernel.GetModuleFileNameW.restype=ctypes.c_uint
            buf=ctypes.create_unicode_buffer(32768);n=kernel.GetModuleFileNameW(handle,buf,len(buf))
            if n and n<len(buf):provider=Path(buf.value)
        else:
            class DlInfo(ctypes.Structure):
                _fields_=[('filename',ctypes.c_char_p),('base',ctypes.c_void_p),('symbol',ctypes.c_char_p),('address',ctypes.c_void_p)]
            system=ctypes.CDLL(None);system.dladdr.argtypes=[ctypes.c_void_p,ctypes.POINTER(DlInfo)];system.dladdr.restype=ctypes.c_int;info=DlInfo()
            if system.dladdr(ctypes.cast(api.sqlite3_sourceid,ctypes.c_void_p),ctypes.byref(info)) and info.filename:provider=Path(os.fsdecode(info.filename))
        if provider is not None:
            provider=provider.resolve()
            observed['provider_basename']=provider.name
            if provider.is_file():observed['provider_sha256']=sha(provider.read_bytes())
            else:observed['provider_hash_limit']='Image may be in OS shared cache; no independent file digest available'
            if platform.system()=='Linux':
                # Read installed package metadata only. Never update/download/install.
                q=subprocess.run(['dpkg-query','-S',str(provider)],capture_output=True,timeout=10)
                if q.returncode==0:
                    package=q.stdout.decode().split(': ',1)[0].splitlines()[0]
                    v=subprocess.run(['dpkg-query','-W','-f=${Package}\t${Version}\t${source:Package}\t${source:Version}',package],capture_output=True,timeout=10)
                    if v.returncode==0:observed['os_package_metadata']=v.stdout.decode().strip()
        observed['VFS_scope']='Current default selection in isolated process; no arbitrary registration/URI-vfs; not filesystem certification'
    except (OSError,ValueError,AttributeError,subprocess.SubprocessError) as error:
        observed['native_observation_limit']=type(error).__name__+'; native identity/VFS not qualified'
    return observed


def candidate_identity(native):
    with sqlite3.connect(':memory:',autocommit=True) as c:
        source=c.execute('SELECT sqlite_source_id()').fetchone()[0];options=sorted(r[0] for r in c.execute('PRAGMA compile_options'))
    identity=dict(os=platform.system(),architecture=platform.machine(),python=platform.python_version(),sqlite_version=sqlite3.sqlite_version,source_id=source,compile_options_sha256=json_digest(options),python_extension_sha256=native['python_extension_sha256'])
    return identity, options


def candidate_pin(native, diagnostic, identity, options):
    candidates=json.loads((ROOT/'docs/research/sqlite-qualification/candidate-builds.json').read_text())['candidates']
    matches=[p for p in candidates if all(p[k]==v for k,v in identity.items())]
    if not matches and not diagnostic:raise ValueError('Exact candidate identity changed; no fallback')
    if matches:
        profile=matches[0]
        if 'native_provider_sha256' in profile and profile['native_provider_sha256']!=native.get('provider_sha256'):raise ValueError('Native provider digest drift')
        if 'default_vfs' in profile and profile['default_vfs']!=native.get('default_vfs'):raise ValueError('Default VFS drift')
    return dict(identity=identity,compile_options=options,candidate_id=matches[0]['candidate_id'] if matches else 'LOCAL_CONTROL_NOT_A_CANDIDATE',pin_match='PASS' if matches else 'NOT_APPLICABLE_DIAGNOSTIC',native_provider_pin='PASS' if matches and 'native_provider_sha256' in matches[0] else 'DISCOVERY_ONLY_NOT_YET_PINNED',profile_status='NOT_ADMITTED')


def native_suite(work,state,probe,checks,blocked_forced_termination_reason=None):
    observations={}
    def checked(name,callback):
        start=time.perf_counter_ns()
        try:
            outcome=callback() or 'PASS'
            checks.append(dict(check=name,status=outcome,elapsed_ns=time.perf_counter_ns()-start))
        except Exception as e:checks.append(dict(check=name,status='FAIL',error_type=type(e).__name__));raise
    def make(path):
        fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_RDWR,0o600);os.close(fd);return state._connect(path,'rw')
    path=work/'native.sqlite3';con=make(path)
    try:
        con.execute('CREATE TABLE durable(id INTEGER PRIMARY KEY,payload BLOB NOT NULL) STRICT')
        con.executemany('INSERT INTO durable VALUES(?,?)',[(i,b'original'*2048) for i in range(32)])
        def guard():
            for mode in ('WAL','OFF','MEMORY','TRUNCATE','PERSIST'):
                try:con.execute('PRAGMA journal_mode='+mode)
                except sqlite3.DatabaseError as e:assert e.sqlite_errorcode==sqlite3.SQLITE_AUTH
                else:raise AssertionError('C06 permitted journal policy mutation')
            assert con.execute('PRAGMA synchronous').fetchone()==(2,)
        checked('installed_C06_helper_journal_authorizer_and_FULL',guard)
        def exclusion():
            for statement in ('BEGIN','BEGIN IMMEDIATE'):
                con.execute(statement);con.execute('SELECT count(*) FROM durable').fetchone()
                try:
                    assert child(MODE_CHILD,path)[0]==5
                    assert probe.child_writer(path)==5 if statement=='BEGIN IMMEDIATE' else True
                finally:con.execute('ROLLBACK')
        checked('external_journal_switch_busy_under_held_read_and_write_transactions',exclusion)
        def descriptor():
            con.execute('BEGIN IMMEDIATE')
            try:
                before=probe.child_writer(path);other=state._connect(path,'ro');other.close();other.close();after=probe.child_writer(path)
                assert before==after==5
            finally:con.execute('ROLLBACK')
        checked('installed_C06_second_connection_close_preserves_writer_exclusion',descriptor)
    finally:con.close()
    def crash():
        signal_blocked=False
        for mode,expected in [('abrupt',b'original'*2048),('killed',b'original'*2048),('committed',b'changed'*2048)]:
            if mode=='killed' and blocked_forced_termination_reason:
                signal_blocked=True
                observations[mode]={'status':'BLOCKED','termination':'NOT_RUN',
                    'reason':blocked_forced_termination_reason,'child_started':False,
                    'native_recovery':'NOT_RUN','scope':'Required forced-termination evidence remains missing; no retry or self-exit substitute'}
                continue
            marker=work/(mode+'-ready')
            if mode=='killed':
                p=subprocess.Popen([sys.executable,'-I','-S','-c',CRASH_CHILD,str(path),mode,str(marker)],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
                try:
                    wait_markers([marker],[p])
                    try:p.kill()
                    except PermissionError:signal_blocked=True
                    p.communicate(timeout=10)
                    expected_exit=25 if signal_blocked else 1 if os.name=='nt' else -9
                    assert p.returncode==expected_exit,'Forced termination mechanism not observed'
                finally:
                    if p.poll() is None:
                        try:p.kill()
                        except PermissionError:pass
                        p.communicate(timeout=10)
            else:assert child(CRASH_CHILD,path,mode,marker)[0]==(23 if mode=='abrupt' else 24)
            journal=Path(str(path)+'-journal');size=journal.stat().st_size if journal.exists() else 0
            # Intentional native recovery, not a claim that the product performs it.
            recovered=sqlite3.connect(path,autocommit=True)
            try:
                assert recovered.execute('PRAGMA journal_mode').fetchone()==('delete',)
                assert recovered.execute('SELECT id,payload FROM durable ORDER BY id').fetchall()==[(i,expected) for i in range(32)]
                assert recovered.execute('PRAGMA integrity_check').fetchall()==[('ok',)]
            finally:recovered.close()
            observations[mode]={'native_recovery':'PASS','rows':32,'journal_bytes_before_recovery':size,'scope':'Process failure only; hardware/power-loss NOT_RUN; product hot-journal repair NOT_IMPLEMENTED','termination':('BLOCKED_FORCED_TERMINATION; bounded child self-exit25' if signal_blocked else 'TerminateProcess' if os.name=='nt' else 'SIGKILL') if mode=='killed' else mode}
        assert not state._LIVE_INODES
        return 'PARTIAL' if signal_blocked else 'PASS'
    checked('uncommitted_abrupt_exit_forced_process_termination_rollback_and_committed_exit_durability',crash)
    def cas():
        records=json.loads((ROOT/'docs/specification/stage-05/fixtures/valid-records.json').read_text());proto=next(r for r in records if r['record_type']=='Source');processes=[];ready=[];barrier=work/'cas-start'
        try:
            for i in (101,102):
                value=dict(proto,project_id=probe.PID,record_id='src-'+format(i,'032x'),revision=1)
                params=dict(project_id=probe.PID,record_id=value['record_id'],record_type='Source',schema_version='1.0',revision=1,body_json=probe.canonical(value).decode(),body_digest=probe.digest(probe.canonical(value)),expected_revision=0,expected_generation=36,expected_fence=1)
                marker=work/('cas-ready-'+str(i));ready.append(marker)
                processes.append(subprocess.Popen([sys.executable,'-I','-S','-c',CAS_CHILD,str(work/'contracts.sqlite3'),json.dumps(params),str(barrier),str(marker),str(ROOT/'src/arexon/state/append-record.sql')],stdout=subprocess.PIPE,stderr=subprocess.PIPE))
            wait_markers(ready,processes);barrier.write_text('START');out=[]
            for p in processes:
                stdout,stderr=p.communicate(timeout=10);assert p.returncode==0 and not stderr;out.append(json.loads(stdout)['cas'])
            assert sorted(out)==['CONFLICT','WON'];observations['concurrent_CAS']=out
            c=state._connect(work/'contracts.sqlite3','ro')
            try:assert c.execute('SELECT generation FROM projects').fetchone()==(37,) and c.execute('SELECT count(*) FROM records').fetchone()==(37,)
            finally:c.close()
        finally:
            for p in processes:
                if p.poll() is None:p.kill();p.communicate(timeout=10)
    checked('two_process_exact_schema_CAS_one_winner_one_conflict',cas)
    def backups():
        source=state._connect(path,'ro');target=make(work/'native-backup.sqlite3');seen=[]
        try:
            source.execute('BEGIN');source.execute('SELECT count(*) FROM durable').fetchone();assert child(MODE_CHILD,path)[0]==5
            def progress(*args):
                if not seen:seen.append(child(MODE_CHILD,work/'native-backup.sqlite3')[0])
            source.backup(target,pages=8,progress=progress,sleep=0.01)
            assert seen==[5]
            assert target.execute('PRAGMA integrity_check').fetchall()==[('ok',)]
            assert target.execute('SELECT id,payload FROM durable ORDER BY id').fetchall()==source.execute('SELECT id,payload FROM durable ORDER BY id').fetchall()
        finally:source.close();target.close()
        source=state._connect(work/'native-backup.sqlite3','ro');dest=make(work/'native-restored.sqlite3')
        try:
            source.execute('BEGIN');source.execute('SELECT count(*) FROM durable').fetchone();source.backup(dest,pages=8)
            assert dest.execute('PRAGMA integrity_check').fetchall()==[('ok',)]
            assert dest.execute('SELECT id,payload FROM durable ORDER BY id').fetchall()==source.execute('SELECT id,payload FROM durable ORDER BY id').fetchall()
            assert dest.execute('PRAGMA journal_mode').fetchone()==('delete',)
        finally:source.close();dest.close()
        observations['backup_destination_switch_during_copy']=seen
    checked('native_backup_restore_exact_rows_integrity_and_mode_under_copy_lock',backups)
    def cancellation():
        before=sha(path.read_bytes());source=state._connect(path,'ro');dest=make(work/'cancelled.sqlite3')
        class Cancelled(Exception):pass
        try:
            try:source.backup(dest,pages=1,progress=lambda *args:(_ for _ in ()).throw(Cancelled()))
            except Cancelled:pass
            else:raise AssertionError('Cancellation ignored')
        finally:source.close();dest.close()
        assert sha(path.read_bytes())==before
    checked('cancelled_native_backup_raises_and_preserves_source',cancellation)
    def outside_scope():
        assert child(MODE_CHILD,path)[0]==0
        con=sqlite3.connect(path,autocommit=True)
        try:assert con.execute('PRAGMA journal_mode').fetchone()==('wal',)
        finally:con.close()
        try:state._connect(path,'ro')
        except state.ContractError as e:assert e.code=='UNSUPPORTED'
        else:raise AssertionError('C06 accepted externally changed WAL')
        observations['external_idle_journal_switch']={'result':'wal','C06_open':'UNSUPPORTED','global_WAL_exclusion':'NOT_PROVEN','reason':'Owned authorizer cannot control other connections/processes; preflight/open boundary requires enforced host exclusion'}
    checked('external_idle_tool_can_switch_WAL_and_C06_helper_refuses_it',outside_scope)
    assert not state._LIVE_INODES
    return observations


def main():
    if not(sys.flags.isolated and sys.flags.no_site):raise SystemExit('Use -I -S')
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--wheel',type=Path,required=True);p.add_argument('--work-parent',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--diagnostic',action='store_true')
    p.add_argument('--blocked-forced-termination-reason',choices=['HOST_PERMISSION_DENIED_PREVIOUSLY'],help='Preserve a known required BLOCKED case without starting/killing its child; never counts as PASS')
    args=p.parse_args()
    args.work_parent.mkdir(parents=True,exist_ok=True);checks=[];result={'failure_phase':'INSTALL_OWNED_FIXTURE'};lifecycle=load('lifecycle')
    try:
        with tempfile.TemporaryDirectory(prefix='sq-compat-',dir=args.work_parent) as name:
            work=Path(name).resolve();app=work/'installed';wheel=args.wheel.resolve();lifecycle.install(wheel,app,sha(wheel.read_bytes()))
            try:
                result.update(installation='PASS', failure_phase='ADMIT_OWNED_FIXTURE')
                spec=importlib.util.spec_from_file_location('installed_bootstrap',app/'arexon_bootstrap.py');bootstrap=importlib.util.module_from_spec(spec);spec.loader.exec_module(bootstrap);bootstrap.admitted_load(app)
                import arexon.state as state
                result['failure_phase'] = 'OBSERVE_NATIVE_PROVIDER'
                native = native_provider()
                observed, options = candidate_identity(native)
                result.update(native_provider=native, observed_candidate_identity=observed)
                result['failure_phase'] = 'CHECK_RESEARCH_PIN'
                pin = candidate_pin(native, args.diagnostic, observed, options)
                result.update(candidate=pin, failure_phase='EXERCISE_OWNED_SQL')
                denied=False
                try:state.SQLiteBuild(observed['source_id'],options)
                except state.ContractError as e:assert e.code=='UNAVAILABLE';denied=True
                if sqlite3.sqlite_version_info<(3,51,3):assert denied,'Public production floor was bypassed'
                else:assert args.diagnostic,'Unexpected above-floor candidate'
                probe=load('probe_sqlite_contracts');primitive=probe.run(work,checks)
                primitive['checks']=list(checks)  # Freeze the six SQL-only observations.
                observations=native_suite(work,state,probe,checks,args.blocked_forced_termination_reason)
                result=dict(installation='PASS',format_version='1.0',status='PARTIAL',experiment_execution='PARTIAL' if any(c['status']!='PASS' for c in checks) else 'PASS',sqlite_candidate_qualification='BLOCKED',product_admission='NOT_GRANTED',scope='Actual installed private C06 native-helper research only; public ProjectStore flows below floor NOT_RUN',wheel_sha256=sha(wheel.read_bytes()),candidate=pin,native_provider=native,public_older_build_denial='PASS' if denied else 'N/A_DIAGNOSTIC_ABOVE_FLOOR',production_floor='UNCHANGED >=3.51.3',checks=checks,primitive_observation=primitive,observations=observations,qualification_gates={'full_product_flow':('NOT_RUN_BY_NATIVE_HELPER; see separate installed product result' if sqlite3.sqlite_version_info>=(3,51,3) else 'BLOCKED_BY_UNCHANGED_FLOOR'),'WAL_reset_exclusion_entire_host_scope':'BLOCKED_NOT_PROVEN','native_security_backports':'UNQUALIFIED','physical_power_loss':'NOT_RUN','safe_Windows_file_backend':'BLOCKED' if os.name=='nt' else 'SEPARATE_PRODUCT_GATE','native_vendor_loader_authenticity':'PARTIAL'},helper_test_scope='C06 _connect/_configure/managed close plus owned SQL; no public SQLiteBuild/ProjectStore workaround or alternate runtime',system_libraries_modified=False,runner_image={'os':os.environ.get('ImageOS'),'version':os.environ.get('ImageVersion')})
            finally:
                primary_phase = result.get('failure_phase')
                result['failure_phase'] = 'UNINSTALL_OWNED_FIXTURE'
                if primary_phase is not None:
                    result['prior_failure_phase'] = primary_phase
                removed=lifecycle.uninstall(app)
                if removed['state']!='REMOVED' or app.exists():raise ValueError('Owned application uninstall incomplete')
                result.pop('prior_failure_phase', None)
                result['failure_phase'] = primary_phase or 'REMOVE_RESEARCH_SCRATCH'
                result['installation']='PASS';result['uninstallation']='PASS'
        result.pop('failure_phase', None)
    except Exception as error:
        if args.diagnostic:
            import traceback
            traceback.print_exc(file=sys.stderr)  # Local ignored diagnostics only; never enable in public CI.
        result.update(format_version='1.0',status='FAIL',experiment_execution='FAIL',product_admission='NOT_GRANTED',production_floor='UNCHANGED >=3.51.3',checks=checks,error_type=type(error).__name__,details='Owned fixture failure; raw details withheld')
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','experiment_execution','sqlite_candidate_qualification','product_admission','public_older_build_denial','error_type','failure_phase','observed_candidate_identity') if k in result},indent=2))
    return 1 if result['status']=='FAIL' else 0


if __name__=='__main__':raise SystemExit(main())
