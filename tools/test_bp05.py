#!/usr/bin/env python3
"""Qualify actual installed trusted-local BP05 CLI against owned inert fixtures."""
import sys
sys.dont_write_bytecode=True
import argparse
import hashlib
import importlib.util
import os
from pathlib import Path
import traceback
import unittest
REPO=Path(__file__).resolve().parents[1]

def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module

def main():
    q=load('bp05_qualification',REPO/'tools/qualification.py')
    p=argparse.ArgumentParser(description=__doc__)
    for flag in ('wheel','temp-root','fixture','output'):p.add_argument('--'+flag,type=Path,required=True)
    p.add_argument('--payload-profile',choices=('bp05','mvp-next','intensive-02','intensive-03','intensive-core','native-library','intelligent-rules','local-assurance','automation-local','alpha-local','daily-local'),default='bp05')
    args=p.parse_args();result=None;errors=[];installed=False;target=args.temp_root/'installed-bp05'
    try:
        if not (sys.flags.isolated and sys.flags.no_site):raise ValueError('Use -I -S')
        q.admit_profile(q.LOCAL_PROFILE,args.payload_profile)
        args.temp_root.mkdir(mode=0o700,parents=True)
        lifecycle=load('bp05_lifecycle',REPO/'tools/lifecycle.py')
        lifecycle.install(args.wheel,target,'sha256:'+hashlib.sha256(args.wheel.read_bytes()).hexdigest(),profile=args.payload_profile);installed=True
        os.environ.update(AREXON_TEST_TEMP=str(args.temp_root.resolve()),AREXON_BP05_APP=str(target),AREXON_BP05_FIXTURE=str(args.fixture.resolve()))
        module=load('test_bp05_installed',REPO/'tests/test_bp05_installed.py')
        result=unittest.TextTestRunner(verbosity=2,resultclass=q.CaseResult).run(unittest.defaultTestLoader.loadTestsFromModule(module))
    except Exception:errors.append(traceback.format_exc())
    finally:
        if installed:
            try:
                removed=lifecycle.uninstall(target)
                if removed['state']!='REMOVED' or target.exists():raise ValueError('BP05 uninstall incomplete')
            except Exception:errors.append(traceback.format_exc())
    report=q.make_report('BP05',result,errors,qualification_profile=q.LOCAL_PROFILE,payload_profile=args.payload_profile,local_admission=q.local_admission(),
        source='Actual installed operator subprocesses; synthetic owned FILE/SQLite fixtures; no model/client-use claim')
    q.write_report(args.output,report);return q.exit_code(report,'BP05')
if __name__=='__main__':raise SystemExit(main())
