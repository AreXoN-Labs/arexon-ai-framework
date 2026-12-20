#!/usr/bin/env python3
"""Run BP02 tests only after installing and admitting the actual product wheel."""
import sys
sys.dont_write_bytecode=True
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import unittest
import traceback

REPO=Path(__file__).resolve().parents[1]


def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module


qualification=load('owned_qualification',REPO/'tools/qualification.py')


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--suite',choices=('BP02','BP03','BP04'),default='BP02');p.add_argument('--wheel',type=Path,required=True);p.add_argument('--temp-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--payload-profile',choices=('bp04','bp05','mvp-next','intensive-02','intensive-03','intensive-core','native-library','intelligent-rules','local-assurance','automation-local','alpha-local','daily-local'),default='bp04');p.add_argument('--qualification-profile',choices=qualification.PROFILES,default=qualification.PROFILE);args=p.parse_args()
    r=None;errors=[];observations={};installed=False
    target=args.temp_root/('installed-'+args.suite.lower())
    try:
        if not (sys.flags.isolated and sys.flags.no_site):raise ValueError('Use -I -S')
        qualification.admit_profile(args.qualification_profile,args.payload_profile)
        args.temp_root.mkdir(parents=True,exist_ok=True);os.environ['AREXON_TEST_TEMP']=str(args.temp_root.resolve())
        lifecycle=load('trusted_lifecycle',REPO/'tools/lifecycle.py')
        install_options={} if args.payload_profile=='bp04' else {'profile':args.payload_profile}
        lifecycle.install(args.wheel,target,'sha256:'+hashlib.sha256(args.wheel.read_bytes()).hexdigest(),**install_options);installed=True
        bootstrap=load('installed_bootstrap',target/'arexon_bootstrap.py');bootstrap.admitted_load(target)
        os.environ['AREXON_TEST_BOOTSTRAP']=str(target/'arexon_bootstrap.py')
        module=load('test_'+args.suite.lower(),REPO/'tests'/('test_'+args.suite.lower()+'.py'))
        suite=unittest.defaultTestLoader.loadTestsFromModule(module);r=unittest.TextTestRunner(verbosity=2,resultclass=qualification.CaseResult).run(suite)
        if args.suite=='BP04':
            try:
                import sqlite3
                import _sqlite3
                with sqlite3.connect(':memory:',autocommit=True) as con:
                    observations['sqlite_observation']={'availability':'AVAILABLE','version':sqlite3.sqlite_version,
                        'source_id':con.execute('SELECT sqlite_source_id()').fetchone()[0],
                        'compile_options':[row[0] for row in con.execute('PRAGMA compile_options')],
                        'python_extension_sha256':'sha256:'+hashlib.sha256(Path(_sqlite3.__file__).read_bytes()).hexdigest(),
                        'native_library_admission':'PARTIAL; identity observation is not independent vendor or loader authentication'}
            except ImportError:
                observations['sqlite_observation']={'availability':'UNAVAILABLE','version':None,'source_id':None,'compile_options':None,'python_extension_sha256':None,'native_library_admission':'BLOCKED'}
    except Exception:
        errors.append(traceback.format_exc())
    finally:
        if installed:
            try:
                removed=lifecycle.uninstall(target)
                if removed['state']!='REMOVED' or target.exists():raise ValueError('BP02 uninstall failed')
            except Exception:
                errors.append(traceback.format_exc())
    report=qualification.make_report(args.suite,r,errors,qualification_profile=args.qualification_profile,
        payload_profile=args.payload_profile,local_admission=qualification.local_admission() if args.qualification_profile==qualification.LOCAL_PROFILE else None,source='Actual installed and bootstrap-admitted '+args.suite+' package; synthetic owned fixtures',**observations)
    qualification.write_report(args.output,report)
    return qualification.exit_code(report,args.suite)


if __name__=='__main__':raise SystemExit(main())
