#!/usr/bin/env python3
"""Run the BP06–BP08 source scenarios against an exact C09 installation."""

import argparse
from importlib import import_module, util
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
ASSURANCE_MODULES = (
    "arexon.cli.verification", "arexon.context.profiles",
    "arexon.policies.publication", "arexon.verification",
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--app", type=Path, required=True)
    if not (sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        parser.error("Use retained Python with -I -S -B")
    app = parser.parse_args().app.absolute()
    spec = util.spec_from_file_location(
        "assurance_bootstrap", ROOT / "src/arexon_bootstrap.py"
    )
    bootstrap = util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap)
    bootstrap.admitted_load(app)

    for name in ASSURANCE_MODULES:
        module = import_module(name)
        if not Path(module.__file__).resolve().is_relative_to(app):
            raise RuntimeError("Module is outside the admitted installation")

    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"), pattern="test_bp0[678]_*.py")
    if not suite.countTestCases():
        raise RuntimeError("No assurance verification scenarios were discovered")
    return 0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
