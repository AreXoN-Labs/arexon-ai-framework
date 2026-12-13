#!/usr/bin/env python3
"""Run actual BP01 product tests against an explicit built artifact; no dependency install."""
import sys
sys.dont_write_bytecode = True
import argparse
import importlib.util
import json
import os
from pathlib import Path
import unittest

REPO = Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--wheel',type=Path,required=True);parser.add_argument('--temp-root',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if not (sys.flags.isolated and sys.flags.no_site):raise SystemExit('Use -I -S')
    args.temp_root.mkdir(parents=True,exist_ok=True)
    os.environ['AREXON_TEST_WHEEL']=str(args.wheel.resolve(strict=True))
    os.environ['AREXON_TEST_TEMP']=str(args.temp_root.resolve(strict=True))
    spec=importlib.util.spec_from_file_location('test_bp01',REPO/'tests/test_bp01.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    suite=unittest.defaultTestLoader.loadTestsFromModule(module)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    skipped=[reason for _,reason in result.skipped]
    not_applicable=[reason for reason in skipped if reason.startswith('N/A:')]
    unexecuted=[reason for reason in skipped if not reason.startswith('N/A:')]
    report={'tests':result.testsRun,'passed':result.testsRun-len(result.failures)-len(result.errors)-len(skipped),
            'failures':len(result.failures),'errors':len(result.errors),'not_applicable':not_applicable,'skipped':unexecuted,
            'status':'PASS' if result.wasSuccessful() and not unexecuted else 'PARTIAL' if result.wasSuccessful() else 'FAIL',
            'python':sys.version.split()[0],'source':'Actual wheel lifecycle and installed CLI subprocesses; original specification oracle used only to assert output shape'}
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(report,indent=2)+'\n')
    return 0 if result.wasSuccessful() else 1


if __name__=='__main__':raise SystemExit(main())
