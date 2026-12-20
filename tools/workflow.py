#!/usr/bin/env python3
"""Trusted local BP05 operator, current platform permissions unchanged.

No alias/hook/server installed. Pass explicit app/root/private state and exact
source paths. stdin is inert project/packet/stages/proposal data, never grants.
"""
import sys
sys.dont_write_bytecode=True
import argparse
import importlib.util
import json
from pathlib import Path


def main():
    if not (sys.flags.isolated and sys.flags.no_site):raise SystemExit('Use -I -S')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--app',type=Path,required=True);p.add_argument('--root',type=Path,required=True)
    p.add_argument('--state-dir',type=Path,required=True);p.add_argument('--source',action='append',default=[])
    p.add_argument('--admit-trusted-local',action='store_true',required=True)
    p.add_argument('--persist-metadata',action='store_true');p.add_argument('--decision-scope',required=True)
    p.add_argument('command',nargs=argparse.REMAINDER);a=p.parse_args()
    spec=importlib.util.spec_from_file_location('admitted_bootstrap',a.app/'arexon_bootstrap.py')
    bootstrap=importlib.util.module_from_spec(spec);spec.loader.exec_module(bootstrap)
    try:bootstrap.admitted_load(a.app)
    except (ValueError,OSError,ImportError):return bootstrap.startup_error()
    from arexon.contracts.validation import canonical,strict_json,ContractError,EXIT_CODES
    from arexon.contracts.supplied import SuppliedContracts,PINS
    from arexon.cli.local import LocalWorkflow
    import io,platform
    try:
        if sys.platform!='darwin' or platform.machine()!='arm64':raise ContractError('UNSUPPORTED')
        data=strict_json(sys.stdin.buffer.read(1048577))
        if type(data) is not dict or set(data)!={'project','packet','stages','proposal'}:raise ContractError('INVALID_INPUT')
        contracts=SuppliedContracts({k:(a.app/'arexon/contracts'/k).read_bytes() for k in PINS})
        host=LocalWorkflow(a.root,a.state_dir,data['project'],contracts,data['packet'],data['stages'],source_paths=a.source,decision_scope=a.decision_scope)
        command=a.command[1:] if a.command[:1]==['--'] else a.command
        if command==['catalog']:
            if a.persist_metadata:raise ContractError('INVALID_INPUT')
            pages=[];offset=0;pin=host.session.snapshot_digest
            while True:
                page=host.catalog(offset=offset,expected_snapshot=pin);pages.append(page)
                offset=page['next_offset']
                if offset is None:break
            result={'catalog_pages':pages,'outcome':'OK','exit_code':0}
        else:
            host.prepare(data['proposal'])
            result,_=host.run(command,io.BytesIO(canonical(data['packet'])))
            state=host.persist_task() if a.persist_metadata and result['exit_code']==0 else None
            result=dict(response=result,observations=host.observations(),state=state,performance=host.performance_report(),exit_code=result['exit_code'])
        sys.stdout.buffer.write(canonical(result)+b'\n');return result['exit_code']
    except ContractError as error:
        print(json.dumps({'outcome':error.code,'exit_code':EXIT_CODES[error.code],'scope':'trusted local request; inspect owned state after write failure'}));return EXIT_CODES[error.code]
    except OSError:
        print(json.dumps({'outcome':'UNAVAILABLE','exit_code':6}));return 6


if __name__=='__main__':raise SystemExit(main())
