#!/usr/bin/env python3
"""Run the current offline SM-01 regression against explicit admitted fixtures."""

import argparse
import hashlib
from importlib.util import module_from_spec, spec_from_file_location
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
TESTS = ROOT / 'tests'
PROFILE = 'daily-local'
HISTORICAL = 'test_native_installed.py'
UPDATE = 'test_candidate_update.py'
OPERATORS = ('test_bp02.py', 'test_bp03.py', 'test_bp04.py')
DIRECT = ('test_bp01.py', 'test_bp05_installed.py', 'test_automation_installed.py', 'test_context_installed.py', 'test_daily.py',
          'test_daily_catalog.py', 'test_intensive_installed.py', 'test_merged_installed.py',
          'test_rules_installed.py')
UNRELATED_INPUTS = ('AREXON_GATE_ARCHIVE', 'AREXON_GATE_EVIDENCE',
                    'AREXON_NATIVE_WHEEL', 'AREXON_PINNED_PYTHON_SOURCE')


def load_bootstrap():
    spec = spec_from_file_location('regression_bootstrap', ROOT/'src/arexon_bootstrap.py')
    bootstrap = module_from_spec(spec)
    spec.loader.exec_module(bootstrap)
    return bootstrap


def run_admitted_operators():
    app = Path(os.environ['AREXON_BASELINE_APP'])
    bootstrap = load_bootstrap()
    if (app/'arexon_bootstrap.py').read_bytes() != (ROOT/'src/arexon_bootstrap.py').read_bytes():
        raise ValueError('Bootstrap identity drift')
    bootstrap.admitted_load(app)
    suite = unittest.defaultTestLoader.discover(str(TESTS), pattern='test_bp0[234].py')
    return 0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--app', type=Path, required=True, help='Current isolated daily-local installation')
    parser.add_argument('--wheel', type=Path, required=True, help='Exact wheel admitted in the current installation')
    parser.add_argument('--previous-app', type=Path, required=True, help='Isolated previous daily-local installation')
    parser.add_argument('--workflow-fixture', type=Path, required=True, help='Inert BP05 source folder and request.json')
    parser.add_argument('--python-source', type=Path, help='Pinned CPython archive for the optional rebuild boundary test')
    parser.add_argument('--temp-root', type=Path, required=True, help='Existing writable scratch parent')
    args = parser.parse_args()
    if not (sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode) or sys.flags.optimize:
        parser.error('Use the retained Python with -I -S -B and without -O')
    try:
        app, previous, wheel, fixture, scratch = (
            path.resolve(strict=True) for path in
            (args.app, args.previous_app, args.wheel, args.workflow_fixture, args.temp_root))
        if app == previous or not scratch.is_dir() or not (fixture/'source').is_dir():
            raise ValueError('Expected distinct installations and existing workflow and scratch directories')
        if not (fixture/'request.json').is_file():
            raise ValueError('The workflow fixture needs request.json')
        if not wheel.is_file() or wheel.stat().st_size > 8 * 1024 * 1024:
            raise ValueError('Expected a bounded candidate wheel')
        pin = 'sha256:' + hashlib.sha256(wheel.read_bytes()).hexdigest()
        bootstrap = load_bootstrap()
        current = bootstrap.read_control(app/'.arexon-admission.json')
        baseline = bootstrap.read_control(previous/'.arexon-admission.json')
        if current['wheel_digest'] != pin or baseline['wheel_digest'] == pin:
            raise ValueError('The wheel must match the admitted current installation and differ from the previous one')
        python_source = args.python_source.resolve(strict=True) if args.python_source else None
        if python_source is not None and not python_source.is_file():
            raise ValueError('The pinned CPython archive must be a file')
    except (OSError, ValueError, RuntimeError, KeyError) as error:
        parser.error(str(error))

    for name in UNRELATED_INPUTS:
        os.environ.pop(name, None)
    print(f'Current wheel: {pin}', flush=True)
    print(f'NOT_RUN {HISTORICAL}: requires its historical 654-entry source and artifact', flush=True)
    with tempfile.TemporaryDirectory(prefix='arexon-local-regression-', dir=scratch) as work:
        os.environ.update(
            AREXON_BASELINE_APP=str(app), AREXON_TEST_TEMP=work,
            AREXON_TEST_BOOTSTRAP=str(app/'arexon_bootstrap.py'),
            AREXON_TEST_WHEEL=str(wheel), AREXON_TEST_PAYLOAD=PROFILE,
            AREXON_BP05_APP=str(app), AREXON_BP05_FIXTURE=str(fixture),
        )
        if python_source is not None:
            os.environ['AREXON_PINNED_PYTHON_SOURCE'] = str(python_source)
        clean_env = os.environ.copy()
        print('Admitted BP02–BP04 operators:', flush=True)
        argv = [sys.executable, '-I', '-S', '-B', str(Path(__file__).resolve()), '--admitted-operators']
        operators = subprocess.run(argv, env=clean_env, check=False)

        # Source tests and installed tests have distinct import roots.
        print('Reviewed source and maintainer boundaries:', flush=True)
        # Source-only cases import reusable adapter code under tools as well.
        # Keep both roots out of the separate admitted interpreter processes.
        sys.path[:0] = [str(ROOT/'src'), str(ROOT)]
        suite = unittest.TestSuite()
        excluded = (HISTORICAL, UPDATE, *OPERATORS, *DIRECT)
        for path in sorted(TESTS.glob('test_*.py')):
            if path.name not in excluded:
                suite.addTests(unittest.defaultTestLoader.discover(str(TESTS), pattern=path.name))
        current_result = unittest.TextTestRunner(verbosity=2).run(suite)

        # Re-enter C09 only in a clean runtime.
        child_codes = [operators.returncode]
        for name in DIRECT:
            print(f'Isolated current installation: {name}', flush=True)
            result = subprocess.run([sys.executable, '-I', '-S', '-B', str(TESTS/name), '-v'],
                                    env=clean_env, check=False)
            child_codes.append(result.returncode)

        # The lifecycle suite needs the previous app and the current wheel.
        update_env = clean_env | dict(AREXON_BASELINE_APP=str(previous), AREXON_UPDATE_WHEEL=str(wheel),
                                      AREXON_UPDATE_PROFILE=PROFILE)
        print(f'Isolated previous-to-current lifecycle: {UPDATE}', flush=True)
        update = subprocess.run([sys.executable, '-I', '-S', '-B', str(TESTS/UPDATE)],
                                env=update_env, check=False)
        child_codes.append(update.returncode)
    return 0 if current_result.wasSuccessful() and not any(child_codes) else 1


if __name__ == '__main__':
    raise SystemExit(run_admitted_operators() if sys.argv[1:] == ['--admitted-operators'] else main())
