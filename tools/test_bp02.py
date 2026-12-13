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

REPO=Path(__file__).resolve().parents[1]


def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--suite',choices=('BP02','BP03','BP04'),default='BP02');p.add_argument('--wheel',type=Path,required=True);p.add_argument('--temp-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
    if not (sys.flags.isolated and sys.flags.no_site):raise SystemExit('Use -I -S')
    args.temp_root.mkdir(parents=True,exist_ok=True);target=args.temp_root/('installed-'+args.suite.lower());os.environ['AREXON_TEST_TEMP']=str(args.temp_root.resolve())
    lifecycle=load('trusted_lifecycle',REPO/'tools/lifecycle.py')
    lifecycle.install(args.wheel,target,'sha256:'+hashlib.sha256(args.wheel.read_bytes()).hexdigest())
    try:
        bootstrap=load('installed_bootstrap',target/'arexon_bootstrap.py');bootstrap.admitted_load(target)
        os.environ['AREXON_TEST_BOOTSTRAP']=str(target/'arexon_bootstrap.py')
        module=load('test_'+args.suite.lower(),REPO/'tests'/('test_'+args.suite.lower()+'.py'))
        suite=unittest.defaultTestLoader.loadTestsFromModule(module);r=unittest.TextTestRunner(verbosity=2).run(suite)
        skipped=[reason for _,reason in r.skipped if not reason.startswith('N/A:')]
        not_applicable=[reason for _,reason in r.skipped if reason.startswith('N/A:')]
        result=dict(tests=r.testsRun,passed=r.testsRun-len(r.failures)-len(r.errors)-len(skipped)-len(not_applicable),failures=len(r.failures),errors=len(r.errors),not_applicable=not_applicable,skipped=skipped,status='FAIL' if not r.wasSuccessful() else 'PARTIAL' if skipped else 'PASS',source='Actual installed and bootstrap-admitted '+args.suite+' package; synthetic owned fixtures')
        args.output.write_text(json.dumps(result,indent=2)+'\n')
    finally:
        removed=lifecycle.uninstall(target)
        if removed['state']!='REMOVED' or target.exists():raise ValueError('BP02 uninstall failed')
    return 0 if r.wasSuccessful() else 1


if __name__=='__main__':raise SystemExit(main())
