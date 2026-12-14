"""Read bounded count JSON on stdin; emit diagnostics even when acceptance fails."""
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from arexon.contracts.validation import ContractError,strict_json
from arexon.performance.acceptance import qualify_selection


def main():
    try:
        raw=sys.stdin.buffer.read(65537)
        if len(raw)>65536:raise ContractError('INVALID_INPUT')
        report=qualify_selection(strict_json(raw));code=0 if report['status']=='PASS' else 1
    except (ContractError,ValueError,TypeError,RecursionError) as error:
        report=dict(format_version='1.0',profile='source-selection-owner-1.0',status='BLOCKED',
            error=getattr(error,'code','INVALID_INPUT'),scope='Invalid or incomplete supplied count report; no acceptance')
        code=2
    print(json.dumps(report,sort_keys=True));return code


if __name__=='__main__':raise SystemExit(main())
