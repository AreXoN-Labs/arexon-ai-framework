#!/usr/bin/env python3
"""Repository ledger accounting only; Stable admission requires future BP08 evidence."""
import argparse
import csv
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--release',action='store_true');p.add_argument('--progress',type=Path,default=ROOT/'docs/reports/ecc-parity-progress.csv');args=p.parse_args()
    source=list(csv.DictReader((ROOT/'docs/research/unified-capabilities/ecc-functional-parity.csv').open(encoding='utf-8')))
    progress=list(csv.DictReader(args.progress.open(encoding='utf-8')))
    expected={r['ecc_record_id']:r for r in source};actual={r['ecc_record_id']:r for r in progress}
    errors=[]
    if len(source)!=1644 or len(expected)!=1644 or len(progress)!=1644 or len(actual)!=1644 or set(actual)!=set(expected):errors.append('SOURCE_COVERAGE_MISMATCH')
    for key,row in actual.items():
        if key not in expected:continue
        original=expected[key]
        if any(row[k]!=original[k] for k in ('trace_record_id','source_revision','arexon_capability_ids')):errors.append('PROVENANCE_DRIFT')
        if row['parity_status'] not in ('NOT_RUN','PARTIAL','FAIL','BLOCKED'):errors.append('NO_CURRENT_RUNTIME_PARITY_ADMISSION')
        if row.get('implementation_scope') not in ('PLANNED','PARTIAL_PACKAGE_SLICE') or row.get('package_test_scope') not in ('NOT_RUN','PARTIAL_NOT_ECC_PARITY') or row.get('exclusion_status')!='NOT_ACCEPTED':errors.append('UNQUALIFIED_PROGRESS_PROMOTION')
        for path in filter(None,row['candidate_evidence'].split(';')):
            if path not in ('docs/reports/bp01.md','docs/reports/bp02.md','docs/reports/bp03.md','docs/reports/bp04.md') or not (ROOT/path).is_file():errors.append('MISSING_PACKAGE_ASSOCIATION')
    result=dict(status='FAIL' if errors else 'PASS',scope='Source ledger structural accounting only, not functional parity',source_records=len(source),accounted_records=len(progress),qualified_parity_records=0,release_gate='BLOCKED',benchmark='NOT_RUN',reason='BP08 independently admitted runtime parity and comparative benchmark do not exist; strings in a CSV cannot grant release qualification',errors=sorted(set(errors)))
    print(json.dumps(result,indent=2))
    return 1 if errors else 6 if args.release else 0


if __name__=='__main__':raise SystemExit(main())
