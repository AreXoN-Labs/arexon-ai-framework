#!/usr/bin/env python3
"""Reviewed external BP04 local-operator entry; not an untrusted extension runner.

Operator must admit the actual runtime/app, local filesystem and owned0700 state
parent/ancestors outside untrusted sources. This tool cannot provide OS isolation
or prevent same-user/root compromise. Never run it against an unadmitted DB.
"""
import sys
sys.dont_write_bytecode=True
import argparse
import importlib.util
from pathlib import Path


def main():
    if not (sys.flags.isolated and sys.flags.no_site):raise SystemExit('Use -I -S')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--app',type=Path,required=True);p.add_argument('--root',type=Path,required=True);p.add_argument('--state-dir',type=Path,required=True)
    p.add_argument('--admit-owned-namespace',action='store_true',required=True)
    p.add_argument('command',nargs=argparse.REMAINDER);a=p.parse_args()
    spec=importlib.util.spec_from_file_location('admitted_bootstrap',a.app/'arexon_bootstrap.py');bootstrap=importlib.util.module_from_spec(spec);spec.loader.exec_module(bootstrap)
    try:
        entry=bootstrap.admitted_load(a.app)
    except (ValueError,OSError,ImportError):return bootstrap.startup_error()
    from arexon.cli.project import ProjectHost
    from arexon.state import SQLiteBuild
    try:
        import sqlite3
        with sqlite3.connect(':memory:',autocommit=True) as con:
            build=SQLiteBuild(con.execute('SELECT sqlite_source_id()').fetchone()[0],[r[0] for r in con.execute('PRAGMA compile_options')])
    except Exception:
        build=None  # Typed UNAVAILABLE emitted by the admitted CLI, no traceback.
    return entry(a.command[1:] if a.command[:1]==['--'] else a.command,project_host=ProjectHost(a.root,a.state_dir,build))


if __name__=='__main__':raise SystemExit(main())
