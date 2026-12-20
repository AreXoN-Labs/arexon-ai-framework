"""Fail-closed report policy for maintainer BP01-BP04 local-product runners.

Not a platform, native trust, distribution or product authorization mechanism.
The reviewed checkout and runner are trusted; JSON alone cannot prove execution.
"""
import hashlib
import json
from pathlib import Path
import re
import sys
import unittest

CATALOG = Path(__file__).with_name('qualification-cases.json')
PROFILE = 'local-product-v1'
LOCAL_PROFILE = 'trusted-local-macos-v1'
PROFILES = (PROFILE, LOCAL_PROFILE)
OUTCOMES = {'PASS', 'FAIL', 'ERROR', 'SKIP', 'BLOCKED', 'PARTIAL', 'NOT_RUN', 'N/A'}


def catalog():
    value = json.loads(CATALOG.read_bytes())
    if value['version'] != 1:
        raise ValueError('Unknown qualification catalog')
    return value['suites']


def allowed_na(suite, platform):
    """Fixed case + OS + exact reason, never an arbitrary N/A: prefix."""
    if platform in ('darwin', 'linux'):
        if suite == 'BP03':
            return {
                'DiscoveryTests.test_windows_returns_unavailable_without_path_fallback': 'N/A: Windows-specific backend denial',
                'BundleTests.test_windows_bundle_intake_is_unavailable': 'N/A: Windows-specific bundle backend denial',
            }
        if suite == 'BP04':
            return {'WindowsState.test_no_path_fallback': 'N/A: Windows-specific backend denial'}
    if platform == 'win32' and suite == 'BP01':
        return {'LifecycleTests.test_non_regular_payload_cannot_block_startup': 'N/A: named FIFO is a POSIX-specific case'}
    return {}


def case_id(test):
    return '.'.join(test.id().split('.')[-2:])


class CaseResult(unittest.TextTestResult):
    """Keep every started case, traceback, skip and failing subtest in the report."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.cases = []
        self.active = None

    def startTest(self, test):
        super().startTest(test)
        self.active = {'id': case_id(test), 'status': 'NOT_RUN', 'detail': ''}
        self.cases.append(self.active)

    def record(self, test, status, detail=''):
        identity = case_id(test)
        if self.active is None or self.active['id'] != identity:
            self.cases.append({'id': identity, 'status': status, 'detail': detail})
            return
        # A teardown error must not erase a preceding failure/diagnostic.
        if self.active['status'] not in ('ERROR', 'FAIL') or status == 'ERROR':
            self.active['status'] = status
        self.active['detail'] += ('\n' if self.active['detail'] else '') + detail

    def addSuccess(self, test):
        super().addSuccess(test)
        self.record(test, 'PASS')

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.record(test, 'FAIL', self._exc_info_to_string(err, test))

    def addError(self, test, err):
        super().addError(test, err)
        self.record(test, 'ERROR', self._exc_info_to_string(err, test))

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        status = next((s for s in ('BLOCKED', 'PARTIAL', 'NOT_RUN') if reason.startswith(s + ':')), 'SKIP')
        self.record(test, status, reason)

    def addExpectedFailure(self, test, err):
        super().addExpectedFailure(test, err)
        self.record(test, 'FAIL', self._exc_info_to_string(err, test))

    def addUnexpectedSuccess(self, test):
        super().addUnexpectedSuccess(test)
        self.record(test, 'FAIL', 'Unexpected success of an expected-failure case; review profile')

    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        if err is not None:
            self.record(test, 'FAIL', str(subtest) + '\n' + self._exc_info_to_string(err, test))


def counts(cases):
    return dict(passed=sum(c['status'] == 'PASS' for c in cases),
                failures=sum(c['status'] == 'FAIL' for c in cases),
                errors=sum(c['status'] == 'ERROR' for c in cases),
                not_applicable=[c['detail'] for c in cases if c['status'] == 'N/A'],
                skipped=[c['detail'] for c in cases if c['status'] not in ('PASS', 'FAIL', 'ERROR', 'N/A')])


def assess(report, suite, platform=None):
    """Return independently derived status/errors; never trust a PASS declaration."""
    platform = sys.platform if platform is None else platform
    errors = []
    def need(condition, reason):
        if not condition:
            errors.append(reason)
    if type(report) is not dict:
        return 'FAIL', ['Report must be an object']
    expected = catalog()[suite]
    na = allowed_na(suite, platform)
    need(platform in ('linux', 'darwin', 'win32'), 'Unsupported OS profile')
    need(report.get('profile') in PROFILES and report.get('suite') == suite, 'Wrong qualification profile/suite')
    if report.get('profile') == LOCAL_PROFILE:
        import platform as host_platform
        need(platform == 'darwin' and sys.platform == 'darwin', 'Local macOS profile requires macOS')
        need(report.get('payload_profile') in ('bp05','mvp-next','intensive-02','intensive-03','intensive-core','native-library','intelligent-rules','local-assurance','automation-local','alpha-local','daily-local'), 'Local profile requires an explicit approved product recipe')
        need(report.get('local_admission') == local_admission() and host_platform.machine() == 'arm64',
             'Missing trusted local admission or unsupported architecture')
    need(report.get('platform') == platform, 'Wrong report platform')
    need(report.get('catalog_sha256') == hashlib.sha256(CATALOG.read_bytes()).hexdigest(), 'Wrong case catalog')
    cases = report.get('cases')
    if type(cases) is not list or any(type(c) is not dict or set(c) != {'id', 'status', 'detail'} or
            any(type(c[k]) is not str for k in c) for c in cases):
        return 'FAIL', errors + ['Malformed case records']
    names = [c['id'] for c in cases]
    need(len(names) == len(set(names)), 'Duplicate test identity')
    need(not (set(names) - set(expected)), 'Unexpected test identity')
    missing = sorted(set(expected) - set(names))
    need(not missing, 'Missing mandatory test identities: ' + ','.join(missing))
    need(type(report.get('tests')) is int and report['tests'] == len(cases), 'Inconsistent testsRun')
    for c in cases:
        need(c['status'] in OUTCOMES, 'Unknown case outcome')
        if c['status'] == 'N/A':
            need(na.get(c['id']) == c['detail'], 'Unjustified N/A: ' + c['id'])
        elif c['id'] in na:
            need(False, 'Expected declared OS-specific N/A: ' + c['id'])
    for key, value in counts(cases).items():
        need(type(report.get(key)) is type(value) and report.get(key) == value, 'Inconsistent ' + key)
    execution = report.get('execution_errors')
    need(type(execution) is list and all(type(e) is str for e in execution), 'Missing execution diagnostics')
    if execution:
        errors.append('Runner execution/cleanup failed')
    if suite == 'BP04':
        provider = report.get('sqlite_observation', {})
        version = provider.get('version') if type(provider) is dict else None
        need(type(version) is str and re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', version) is not None and
             tuple(map(int, version.split('.'))) >= (3, 51, 3), 'SQLite required floor unavailable')
    failure = execution or any(c['status'] in ('FAIL', 'ERROR') for c in cases)
    incomplete = missing or any(c['status'] not in ('PASS', 'N/A') for c in cases)
    # Missing/skipped cases remain PARTIAL diagnostically, but never exit zero.
    structural = [e for e in errors if not e.startswith('Missing mandatory test identities:')]
    status = 'FAIL' if failure or structural else 'PARTIAL' if incomplete else 'PASS'
    return status, errors


def validate(report, suite, platform=None):
    status, errors = assess(report, suite, platform)
    if type(report) is not dict:
        return status, errors
    gate_errors = report.get('gate_errors')
    if type(gate_errors) is not list or any(type(e) is not str for e in gate_errors) or gate_errors != errors:
        errors.append('Missing or inconsistent gate diagnostics')
    expected_axes = {'local_product': status, 'native_profile': 'NOT_RUN',
                     'platform_qualification': 'NOT_RUN', 'distribution': 'NOT_RUN'}
    if report.get('status') != status:
        errors.append('False or inconsistent declared status')
    if report.get('qualification') != expected_axes:
        errors.append('Missing or inflated qualification axes')
    return ('FAIL' if errors and status == 'PASS' else status), errors


def admit_profile(profile, payload_profile):
    """Reject an inapplicable local execution request before product IO."""
    import platform
    if profile not in PROFILES or payload_profile not in ('bp04','bp05','mvp-next','intensive-02','intensive-03','intensive-core','native-library','intelligent-rules','local-assurance','automation-local','alpha-local','daily-local'):
        raise ValueError('Unknown qualification/payload profile')
    if profile == LOCAL_PROFILE and (sys.platform != 'darwin' or platform.machine() != 'arm64' or payload_profile not in ('bp05','mvp-next','intensive-02','intensive-03','intensive-core','native-library','intelligent-rules','local-assurance','automation-local','alpha-local','daily-local')):
        raise ValueError('Trusted local profile requires macOS arm64 BP05')


def local_admission():
    import platform
    return dict(trusted_code_only=True, platform_controls='UNCHANGED', architecture=platform.machine())


def make_report(suite, result=None, execution_errors=(), *, qualification_profile=PROFILE, **observations):
    cases = [dict(c) for c in result.cases] if result is not None else []
    na = allowed_na(suite, sys.platform)
    for c in cases:
        if c['status'] == 'SKIP' and na.get(c['id']) == c['detail']:
            c['status'] = 'N/A'
    report = dict(profile=qualification_profile, suite=suite, platform=sys.platform,
                  catalog_sha256=hashlib.sha256(CATALOG.read_bytes()).hexdigest(),
                  tests=result.testsRun if result is not None else 0, cases=cases,
                  execution_errors=list(execution_errors), **counts(cases), **observations)
    status, issues = assess(report, suite)
    report.update(status=status, gate_errors=issues,
                  qualification={'local_product': status, 'native_profile': 'NOT_RUN',
                                 'platform_qualification': 'NOT_RUN', 'distribution': 'NOT_RUN'})
    return report


def write_report(path, report):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2) + '\n')


def exit_code(report, suite):
    status, errors = validate(report, suite)
    return 0 if status == 'PASS' and not errors else 1
