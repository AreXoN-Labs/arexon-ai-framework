#!/usr/bin/env python3
"""Research-only SQLite primitive experiments; never changes production admission.

Uses only owned synthetic data and the exact project SQL. This does not launch the
framework, import a foreign DB, qualify a platform or bypass SQLiteBuild's floor.
The raw-FD experiment is an intentional negative control, never production logic.
"""
import sys
sys.dont_write_bytecode=True
import argparse
import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import sqlite3
import subprocess
import tempfile
import time

ROOT=Path(__file__).resolve().parents[1]
PID='prj-'+'1'*32
STAMP='2026-12-13T00:00:00.000000Z'


def digest(raw):return 'sha256:'+hashlib.sha256(raw).hexdigest()
def canonical(value):return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def connect(path,readonly=False):
    con=sqlite3.connect(path.as_uri()+'?mode='+('ro' if readonly else 'rw'),uri=True,autocommit=True,timeout=0.2)
    con.execute('PRAGMA foreign_keys=ON');con.execute('PRAGMA trusted_schema=OFF')
    if not readonly:con.execute('PRAGMA synchronous=FULL')
    options={r[0] for r in con.execute('PRAGMA compile_options')}
    if 'OMIT_LOAD_EXTENSION' not in options:
        con.setconfig(sqlite3.SQLITE_DBCONFIG_ENABLE_LOAD_EXTENSION,False)
        assert not con.getconfig(sqlite3.SQLITE_DBCONFIG_ENABLE_LOAD_EXTENSION)
    con.setlimit(sqlite3.SQLITE_LIMIT_ATTACHED,0)
    con.setlimit(sqlite3.SQLITE_LIMIT_SQL_LENGTH,32768)
    con.setlimit(sqlite3.SQLITE_LIMIT_LENGTH,2097152)
    con.set_authorizer(lambda action,*args:sqlite3.SQLITE_DENY if action in (sqlite3.SQLITE_ATTACH,sqlite3.SQLITE_DETACH) or action==sqlite3.SQLITE_FUNCTION and args[1]=='load_extension' else sqlite3.SQLITE_OK)
    return con


def database(path):
    fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_RDWR,0o600);os.close(fd)
    return connect(path)


def check_rejected(callback):
    try:callback()
    except sqlite3.DatabaseError:return
    raise AssertionError('Expected SQLite rejection')


def child_writer(path):
    code="import sqlite3,sys;c=sqlite3.connect(sys.argv[1],timeout=0.2,autocommit=True)\ntry:c.execute('BEGIN IMMEDIATE');c.execute('ROLLBACK');sys.exit(0)\nexcept sqlite3.OperationalError as e:sys.exit(5 if e.sqlite_errorcode&255==sqlite3.SQLITE_BUSY else 7)\nfinally:c.close()"
    p=subprocess.run([sys.executable,'-I','-S','-c',code,str(path)],capture_output=True,timeout=10)
    assert p.returncode in (0,5),'Unexpected child result; raw details withheld'
    return p.returncode


def lock_experiment(path,raw_fd):
    con=database(path)
    try:
        assert con.execute('PRAGMA journal_mode=DELETE').fetchone()==('delete',)
        con.execute('CREATE TABLE owned(v INTEGER) STRICT');con.execute('BEGIN IMMEDIATE')
        before=child_writer(path)
        if raw_fd:
            fd=os.open(path,os.O_RDONLY)
            try:os.read(fd,100)
            finally:os.close(fd)
        else:os.stat(path,follow_symlinks=False)
        after=child_writer(path)
        con.execute('ROLLBACK')
        return {'before_child_exit':before,'after_child_exit':after,'busy_exit':5,
                'status':'LOST_LOCK' if before==5 and after==0 else 'HELD' if before==after==5 else 'UNEXPECTED',
                'row_changes':0,'corruption_claim':'NOT_TESTED_OR_CLAIMED'}
    finally:con.close()


def run(work,checks):
    def checked(name,callback):
        start=time.perf_counter_ns()
        try:callback();checks.append({'check':name,'status':'PASS','elapsed_ns':time.perf_counter_ns()-start})
        except Exception as error:checks.append({'check':name,'status':'FAIL','error_type':type(error).__name__,'details':'Withheld; owned experiment failed','elapsed_ns':time.perf_counter_ns()-start});raise
    ddl=(ROOT/'src/arexon/state/001-initial.sql').read_bytes()
    cas=(ROOT/'src/arexon/state/append-record.sql').read_text()
    state_source=(ROOT/'src/arexon/state/__init__.py').read_text()
    sql=[n.value for n in ast.walk(ast.parse(state_source)) if isinstance(n,ast.Constant) and isinstance(n.value,str) and n.value.startswith("UPDATE eligibility SET status='STALE'")]
    assert len(sql)==1
    con=database(work/'contracts.sqlite3')
    try:
        def configure():
            assert con.execute('PRAGMA journal_mode=DELETE').fetchone()==('delete',)
            assert con.execute('PRAGMA synchronous').fetchone()==(2,)
            assert con.execute('PRAGMA foreign_keys').fetchone()==(1,)
            assert con.execute('PRAGMA trusted_schema').fetchone()==(0,)
            assert con.execute("SELECT json_valid(?),json_type(?,'$.n'),json_extract(?,'$.n')",('{"n":1}',)*3).fetchone()==(1,'integer',1)
            check_rejected(lambda:con.execute('ATTACH DATABASE ? AS denied',(':memory:',)))
            check_rejected(lambda:con.execute('SELECT load_extension(?)',('not-a-library',)))
        checked('readback_JSON_and_security_controls',configure)
        def migrate():
            con.execute('BEGIN IMMEDIATE')
            for stmt in re.sub(r'--[^\n]*','',ddl.decode()).split(';'):
                if stmt.strip():con.execute(stmt)
            con.execute('PRAGMA application_id=1095915598');con.execute('PRAGMA user_version=1')
            con.execute('INSERT INTO schema_migrations VALUES(1,0,?,?)',(digest(ddl),STAMP))
            con.execute('INSERT INTO projects VALUES(?,1,?,?,0,1)',(PID,'probe-instance','sha256:'+'1'*64))
            con.execute('COMMIT')
            assert con.execute('PRAGMA application_id').fetchone()==(1095915598,) and con.execute('PRAGMA user_version').fetchone()==(1,)
            assert len(con.execute("SELECT name FROM sqlite_schema WHERE type='table' AND name NOT LIKE 'sqlite_%'").fetchall())==9
        checked('successful_nine_table_transactional_DDL',migrate)
        fixtures=json.loads((ROOT/'docs/specification/stage-05/fixtures/valid-records.json').read_text())
        prototype=next(r for r in fixtures if r['record_type']=='Source');ids=['src-'+format(i,'032x') for i in range(1,10)];generation=0
        def params(r,prev,gen,fence=1):return dict(project_id=PID,record_id=r['record_id'],record_type='Source',schema_version='1.0',revision=r['revision'],body_json=canonical(r).decode(),body_digest=digest(canonical(r)),expected_revision=prev,expected_generation=gen,expected_fence=fence)
        def history():
            nonlocal generation
            for rev in range(1,5):
                for rid in ids:
                    r=copy.deepcopy(prototype);r.update(project_id=PID,record_id=rid,revision=rev,locator='synthetic-'+rid[4:]+'.txt')
                    con.execute('BEGIN IMMEDIATE');assert con.execute(cas,params(r,rev-1,generation)).rowcount==1
                    assert con.execute('UPDATE projects SET generation=generation+1 WHERE project_id=? AND generation=? AND fence=1',(PID,generation)).rowcount==1
                    con.execute('COMMIT');generation+=1
            assert con.execute('SELECT count(*) FROM records').fetchone()==(36,)
            heads=con.execute('SELECT record_id,revision FROM record_heads ORDER BY record_id').fetchall()
            assert heads==[(rid,4) for rid in ids]
        checked('actual_CAS_generation_and_correlated_record_heads',history)
        def stale_and_fk():
            r=copy.deepcopy(prototype);r.update(project_id=PID,record_id=ids[0],revision=5)
            for prev,gen,fence in ((3,generation,1),(4,generation-1,1),(4,generation,2)):
                con.execute('BEGIN IMMEDIATE');assert con.execute(cas,params(r,prev,gen,fence)).rowcount==0;con.execute('ROLLBACK')
            check_rejected(lambda:con.execute('INSERT INTO record_edges VALUES(?,?,?,?,?,?)',(PID,ids[0],4,ids[1],5,'REQUIRES')))
            check_rejected(lambda:con.execute('INSERT INTO record_edges VALUES(?,?,?,?,?,?)',('prj-'+'2'*32,ids[0],4,ids[1],4,'REQUIRES')))
            check_rejected(lambda:con.execute('INSERT INTO projects VALUES(?,1,?,?,0,1)',('prj-'+'2'*32,'other','sha256:'+'1'*64)))
        checked('stale_CAS_fence_and_cross_scope_FK_rejections',stale_and_fk)
        def semantics():
            for a,b in zip(ids[1:],ids):con.execute('INSERT INTO record_edges VALUES(?,?,?,?,?,?)',(PID,a,4,b,4,'REQUIRES'))
            for rid in ids:con.execute("INSERT INTO eligibility VALUES(?,?,4,'probe',NULL,'CURRENT')",(PID,rid))
            con.execute('BEGIN IMMEDIATE');con.execute(sql[0],(PID,ids[0],ids[0],PID));con.execute('COMMIT')
            assert con.execute('SELECT record_id,status FROM eligibility ORDER BY record_id').fetchall()==[(rid,'STALE') for rid in ids]
            for revs in ((1,4),(2,3)):
                rows=con.execute('SELECT record_id,revision FROM records WHERE project_id=? AND record_id IN (?,?) AND revision IN (?,?) ORDER BY record_id,revision',(PID,ids[0],ids[-1],*revs)).fetchall()
                assert rows==[(rid,rev) for rid in (ids[0],ids[-1]) for rev in revs]
            check_rejected(lambda:con.execute('UPDATE records SET revision=NULL WHERE record_id=?',(ids[0],)))
            check_rejected(lambda:con.execute("UPDATE records SET revision='not-integer' WHERE record_id=?",(ids[0],)))
            assert con.execute('SELECT count(*) FROM records').fetchone()==(36,)
        checked('actual_recursive_invalidation_PK_IN_and_NULL_type_negatives',semantics)
        def backup():
            target=database(work/'backup.sqlite3');source=connect(work/'contracts.sqlite3',True)
            try:
                source.backup(target,pages=16)
                assert target.execute('PRAGMA integrity_check').fetchall()==[('ok',)]
                assert target.execute('PRAGMA foreign_key_check').fetchall()==[]
                assert target.execute('SELECT record_id,revision,body_digest FROM records ORDER BY record_id,revision').fetchall()==con.execute('SELECT record_id,revision,body_digest FROM records ORDER BY record_id,revision').fetchall()
            finally:source.close();target.close()
        checked('backup_API_integrity_FK_and_immutable_history',backup)
        source_id=con.execute('SELECT sqlite_source_id()').fetchone()[0];options=[r[0] for r in con.execute('PRAGMA compile_options')]
    finally:con.close()
    safe=lock_experiment(work/'safe-lock.sqlite3',False);assert safe['status']=='HELD'
    raw=lock_experiment(work/'unsafe-control.sqlite3',True) if os.name=='posix' else {'status':'N/A','reason':'POSIX raw-close hazard not claimed for Windows'}
    if os.name=='posix':
        assert raw['before_child_exit']==5 and raw['status'] in ('HELD','LOST_LOCK'),'Invalid raw-FD control baseline'
        raw['hazard_observation']='REPRODUCED_EXCLUSION_LOSS' if raw['status']=='LOST_LOCK' else 'NOT_REPRODUCED_IN_THIS_BACKEND'
    import _sqlite3
    extension_digest = digest(Path(_sqlite3.__file__).read_bytes())
    return {'format_version':'1.0','status':'PARTIAL','primitive_checks':'PASS','python_extension_sha256':extension_digest,'scope':'SQL primitive contract experiment only; not full product or platform admission','python':platform.python_version(),'os':platform.system(),'architecture':platform.machine(),'sqlite_version':sqlite3.sqlite_version,'sqlite_source_id':source_id,'compile_options':options,'schema_sha256':digest(ddl),'append_sql_sha256':digest(cas.encode()),'invalidation_sql_sha256':digest(sql[0].encode()),'production_state_source_sha256':digest(state_source.encode()),'checks':checks,'safe_stat_only_exclusion':safe,'intentional_raw_FD_negative_control':raw,'production_floor':'UNCHANGED >=3.51.3','production_qualification':'NOT_GRANTED','known_issue_security_review':'PARTIAL; successful SQL probes are not a security clearance','WAL':'NOT_ENABLED','untrusted_SQL_or_DB':'NOT_USED','system_libraries_modified':False}


def main():
    if not(sys.flags.isolated and sys.flags.no_site):raise SystemExit('Use -I -S')
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--work-parent',type=Path,required=True);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
    args.work_parent.mkdir(parents=True,exist_ok=True)
    checks=[]
    try:
        with tempfile.TemporaryDirectory(prefix='sqlite-contract-',dir=args.work_parent) as name:result=run(Path(name).resolve(),checks)
    except Exception as error:
        result={'format_version':'1.0','status':'FAIL','scope':'SQL primitive experiment; no product qualification','python':platform.python_version(),'os':platform.system(),'sqlite_version':sqlite3.sqlite_version,'checks':checks,'error_type':type(error).__name__,'details':'Withheld; owned experiment failed','production_qualification':'NOT_GRANTED','production_floor':'UNCHANGED >=3.51.3'}
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','scope','python','os','sqlite_version','safe_stat_only_exclusion','intentional_raw_FD_negative_control','production_qualification') if k in result},indent=2))
    return 1 if result['status']=='FAIL' else 0


if __name__=='__main__':raise SystemExit(main())
