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
import traceback

REPO = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location('owned_qualification', REPO / 'tools/qualification.py')
qualification = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(qualification)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--wheel',type=Path,required=True);parser.add_argument('--temp-root',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--payload-profile',choices=('bp04','bp05','mvp-next','intensive-02','intensive-03','intensive-core','native-library','intelligent-rules','local-assurance','automation-local','alpha-local','daily-local'),default='bp04')
    parser.add_argument('--qualification-profile',choices=qualification.PROFILES,default=qualification.PROFILE)
    args=parser.parse_args()
    result=None;errors=[]
    try:
        if not (sys.flags.isolated and sys.flags.no_site):raise ValueError('Use -I -S')
        qualification.admit_profile(args.qualification_profile,args.payload_profile)
        args.temp_root.mkdir(parents=True,exist_ok=True)
        os.environ['AREXON_TEST_PAYLOAD']=args.payload_profile
        os.environ['AREXON_TEST_WHEEL']=str(args.wheel.resolve(strict=True))
        os.environ['AREXON_TEST_TEMP']=str(args.temp_root.resolve(strict=True))
        spec=importlib.util.spec_from_file_location('test_bp01',REPO/'tests/test_bp01.py')
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        suite=unittest.defaultTestLoader.loadTestsFromModule(module)
        result=unittest.TextTestRunner(verbosity=2,resultclass=qualification.CaseResult).run(suite)
    except Exception:
        errors.append(traceback.format_exc())
    report=qualification.make_report('BP01',result,errors,python=sys.version.split()[0],
        qualification_profile=args.qualification_profile,payload_profile=args.payload_profile,
        local_admission=qualification.local_admission() if args.qualification_profile==qualification.LOCAL_PROFILE else None,
        source='Actual wheel lifecycle and installed CLI subprocesses; original specification oracle used only to assert output shape')
    qualification.write_report(args.output,report)
    return qualification.exit_code(report,'BP01')


if __name__=='__main__':raise SystemExit(main())
