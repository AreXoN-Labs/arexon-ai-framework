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
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--wheel',type=Path,required=True);p.add_argument('--temp-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
    if not (sys.flags.isolated and sys.flags.no_site):raise SystemExit('Use -I -S')
    args.temp_root.mkdir(parents=True,exist_ok=True);target=args.temp_root/'installed-bp02';os.environ['AREXON_TEST_TEMP']=str(args.temp_root.resolve())
    lifecycle=load('trusted_lifecycle',REPO/'tools/lifecycle.py')
    lifecycle.install(args.wheel,target,'sha256:'+hashlib.sha256(args.wheel.read_bytes()).hexdigest())
    try:
        bootstrap=load('installed_bootstrap',target/'arexon_bootstrap.py');bootstrap.admitted_load(target)
        module=load('test_bp02',REPO/'tests/test_bp02.py')
        suite=unittest.defaultTestLoader.loadTestsFromModule(module);r=unittest.TextTestRunner(verbosity=2).run(suite)
        skipped=[reason for _,reason in r.skipped]
        result=dict(tests=r.testsRun,passed=r.testsRun-len(r.failures)-len(r.errors)-len(skipped),failures=len(r.failures),errors=len(r.errors),skipped=skipped,status='FAIL' if not r.wasSuccessful() else 'PARTIAL' if skipped else 'PASS',source='Actual installed and bootstrap-admitted BP02 package; synthetic owned source fixtures')
        args.output.write_text(json.dumps(result,indent=2)+'\n')
    finally:
        removed=lifecycle.uninstall(target)
        if removed['state']!='REMOVED' or target.exists():raise ValueError('BP02 uninstall failed')
    return 0 if r.wasSuccessful() else 1


if __name__=='__main__':raise SystemExit(main())
