"""Bounded offline evaluation of host-supplied evidence, with opt-in JSONL.

The trusted host owns requirement pins, fresh observations and durable writes.
No filesystem acquisition, proof of origin, process isolation or exporter I/O.
"""
import re
from copy import deepcopy

from arexon.contracts import canonical, digest
from arexon.contracts.validation import ContractError, EXIT_CODES, MAX_BYTES, MAX_INT

_MISSING = object()


def _need(condition):
    if not condition:
        raise ContractError()


def _label(value):
    return type(value) is str and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9:_.-]{0,95}', value)


def _mapping(value, limit):
    return type(value) is dict and len(value) <= limit and all(_label(k) for k in value)


def _opaque(label):
    return digest(label.encode('ascii'))


class OfflineFixtures:
    """Only indexed, inert str model replies and bytes tool replies exist here.

    Identifiers have the form fixture-1 through fixture-9999. Unknown requests
    are denied even when the other namespace has a fixture with the same ID.
    """
    def __init__(self, *, models, tools):
        for table, kind in ((models, str), (tools, bytes)):
            _need(_mapping(table, 64))
            for key, value in table.items():
                _need(re.fullmatch(r'fixture-[1-9][0-9]{0,3}', key))
                _need(type(value) is kind and len(value) <= 65536)
                if kind is str:
                    _need(not re.search(r'[\ud800-\udfff]', value) and len(value.encode()) <= 65536)
        self._models = models.copy()
        self._tools = tools.copy()

    @staticmethod
    def _lookup(table, key):
        if not _label(key) or key not in table:
            raise ContractError('DENIED')
        return table[key]

    def model(self, key: str) -> str:
        return self._lookup(self._models, key)

    def tool(self, key: str) -> bytes:
        return self._lookup(self._tools, key)


_PATTERNS = {
    'PATH': re.compile(rb'/(?:home|users|private|tmp)/|[a-z]:[\\/]|~/', re.I),
    'CREDENTIAL': re.compile(rb'bearer\s+\S|(?:password|api[_-]?key|secret|token)["\x27]?\s*[:=]'
                             rb'|-----BEGIN [A-Z ]*PRIVATE KEY|(?:gh[pousr]_|sk-)[a-z0-9_-]{10}', re.I),
}


def privacy_scan(raw: bytes, *, canaries=()):
    """Check one exact byte sequence. Finite patterns require manual review.

    The caller inventories outgoing content and history. No matches are echoed.
    """
    _need(type(raw) is bytes and len(raw) <= MAX_BYTES)
    _need(type(canaries) in (tuple, list) and len(canaries) <= 32)
    _need(all(type(c) is bytes and 0 < len(c) <= 256 for c in canaries))
    findings = [key for key, pattern in _PATTERNS.items() if pattern.search(raw)]
    if any(c in raw for c in canaries):
        findings.append('CANARY')
    return dict(digest=digest(raw), byte_length=len(raw), findings=findings,
                scope='FINITE_PATTERNS_MANUAL_REVIEW_REQUIRED')


def _jsonl(summary, rows, max_bytes, canaries):
    """Only internal, closed projections enter here. A missing footer is incomplete."""
    _need(type(max_bytes) is int and 0 < max_bytes <= MAX_BYTES)
    body = bytearray()
    ends = [0]
    for row in rows:
        line = canonical(row) + b'\n'
        if len(body) + len(line) > max_bytes:
            break
        body.extend(line)
        ends.append(len(body))
    # Reserve room for the final summary, trimming only entire trailing records.
    while ends:
        omitted = len(rows) - len(ends) + 1
        status = summary['status']
        if omitted and status != 'CANCELLED':
            status = 'INCOMPLETE'
        footer = canonical({**summary, 'type': 'summary', 'status': status,
                            'omitted_records': omitted}) + b'\n'
        if ends[-1] + len(footer) <= max_bytes:
            raw = bytes(body[:ends[-1]]) + footer
            if privacy_scan(raw, canaries=canaries)['findings']:
                raise ContractError('DENIED')
            return raw
        ends.pop()
    raise ContractError('INCOMPLETE')


def _compare(required, actual):
    """Independent byte comparisons. A supplied receipt or digest is not a reading."""
    _need(_mapping(actual, 16) and actual.keys() <= required.keys())
    results = {}
    for key, expected in required.items():
        raw = actual.get(key)
        observed = None
        if key not in actual:
            status = 'INCOMPLETE'
        elif type(raw) is not bytes or len(raw) > MAX_BYTES:
            status = 'MALFORMED'
        else:
            observed = digest(raw)
            status = 'PASS' if observed == expected else 'FAIL'
        results[key] = dict(expected=expected, observed=observed, status=status)
    return results


class CaseEvaluator:
    """Freeze a nonempty case plan and independently grade fresh host observations.

    Each required case maps version, artifacts and checks to a version label and
    two nonempty maps of named sha256: pins. Supply the case_pin and corresponding
    *bytes* maps as pin, artifacts and checks. Checks are independent observations
    of effects, never result booleans. A pin binds scope, not freshness or identity
    of the observer. Use a new version for each new observation scope.
    """
    def __init__(self, required, *, source_version, environment_version):
        _need(_mapping(required, 64) and required)
        _need(_label(source_version) and _label(environment_version))
        self._versions = dict(format_version='1.0', source_version=source_version,
                              environment_version=environment_version)
        self._plan = {}
        for key, case in sorted(required.items()):
            _need(_mapping(case, 3) and set(case) == {'version', 'artifacts', 'checks'})
            _need(_label(case['version']))
            for pins in (case['artifacts'], case['checks']):
                _need(_mapping(pins, 16) and pins)
                _need(all(type(p) is str and re.fullmatch(r'sha256:[a-f0-9]{64}', p)
                          for p in pins.values()))
            pin = digest(canonical(dict(self._versions, case_id=key, required=case)))
            self._plan[key] = dict(deepcopy(case), pin=pin)

    def case_pin(self, key):
        _need(_label(key) and key in self._plan)
        return self._plan[key]['pin']

    @staticmethod
    def _grade(case, row):
        result = dict(version=case['version'], pin=case['pin'], status='MALFORMED')
        if row is _MISSING:
            return dict(result, status='MISSING')
        if issubclass(type(row), Exception):
            return dict(result, status='EXCEPTION')
        if not _mapping(row, 4) or not row.keys() <= {'status', 'pin', 'artifacts', 'checks'}:
            return result
        state = row.get('status', 'PASS')
        if type(state) is not str or state not in ('PASS', 'FAIL', 'CANCELLED', 'INCOMPLETE', 'EXCEPTION'):
            return result
        if 'pin' not in row and state in ('CANCELLED', 'INCOMPLETE', 'EXCEPTION'):
            return dict(result, status=state)
        if type(row.get('pin')) is not str or not re.fullmatch(r'sha256:[a-f0-9]{64}', row['pin']):
            return result
        if row['pin'] != case['pin']:
            return dict(result, status='STALE')
        outcomes = {state}
        for group in ('artifacts', 'checks'):
            try:
                results = _compare(case[group], row.get(group, {}))
            except ContractError:
                outcomes.add('MALFORMED')
            else:
                result[group] = results
                outcomes.update(r['status'] for r in results.values())
        priority = ('CANCELLED', 'EXCEPTION', 'MALFORMED', 'FAIL', 'INCOMPLETE', 'PASS')
        result['status'] = next(s for s in priority if s in outcomes)
        return result

    def evaluate(self, observations, *, state='COMPLETE'):
        _need(type(state) is str and state in ('COMPLETE', 'INCOMPLETE', 'CANCELLED'))
        _need(_mapping(observations, 64) and observations.keys() <= self._plan.keys())
        cases = {}
        for key, case in self._plan.items():
            result = self._grade(case, observations.get(key, _MISSING))
            # Retain requirements even when a row was absent or unusable.
            for group in ('artifacts', 'checks'):
                if group not in result:
                    result[group] = _compare(case[group], {})
            cases[key] = result
        outcomes = {row['status'] for row in cases.values()} | {state}
        if 'CANCELLED' in outcomes:
            status = 'CANCELLED'
        elif outcomes & {'MISSING', 'INCOMPLETE'}:
            status = 'INCOMPLETE'
        else:
            status = 'PASS' if outcomes == {'COMPLETE', 'PASS'} else 'FAIL'
        return dict(self._versions, status=status, cases=cases, scope='HOST_BYTES_ORIGIN_UNVERIFIED')

    def export_jsonl(self, observations, *, state='COMPLETE', max_bytes=MAX_BYTES, canaries=()):
        """Recompute, omit free text and pseudonymize every caller-defined label."""
        report = self.evaluate(observations, state=state)
        rows = []
        for key, case in report.pop('cases').items():
            row = dict(type='case', case_id=_opaque(key), version=_opaque(case['version']),
                       pin=case['pin'], status=case['status'])
            for group in ('artifacts', 'checks'):
                row[group] = {_opaque(k): v for k, v in case.get(group, {}).items()}
            rows.append(row)
        for key in ('source_version', 'environment_version'):
            report[key] = _opaque(report[key])
        return _jsonl(report, rows, max_bytes, canaries)


class LocalTrace:
    """Single-writer, in-memory first-N retention. No automatic export.

    A unique host run label plus insertion order binds IDs. Supplied wall_ns
    measures the operation only. Collection adds per-span hashing and storage,
    export adds a linear pass. Token counts are host supplied, null if absent.
    """
    def __init__(self, trace_id, *, limit=256):
        _need(_label(trace_id) and type(limit) is int and 1 <= limit <= 1000)
        self._id = _opaque(trace_id)
        self._limit = limit
        self._spans = {}
        self._dropped = 0
        self._cancelled = False

    def record(self, operation, *, wall_ns, parent_id=None, status='OK',
               observed_tokens=None, estimated_tokens=None):
        _need(_label(operation) and type(status) is str and status in EXIT_CODES)
        _need(parent_id is None or (type(parent_id) is str and parent_id in self._spans))
        _need(type(wall_ns) is int and 0 <= wall_ns <= MAX_INT)
        for count in (observed_tokens, estimated_tokens):
            _need(count is None or (type(count) is int and 0 <= count <= MAX_INT))
        if status == 'CANCELLED':
            self._cancelled = True
        if len(self._spans) == self._limit:
            self._dropped += 1
            return None
        span_id = _opaque(f'{self._id}:{len(self._spans)}')
        self._spans[span_id] = dict(type='span', trace_id=self._id, span_id=span_id,
                                    parent_id=parent_id, operation=_opaque(operation),
                                    wall_ns=wall_ns, status=status, observed_tokens=observed_tokens,
                                    estimated_tokens=estimated_tokens)
        return span_id

    def report(self, *, state='COMPLETE'):
        _need(type(state) is str and state in ('COMPLETE', 'INCOMPLETE', 'CANCELLED'))
        if self._cancelled or state == 'CANCELLED':
            state = 'CANCELLED'
        elif self._dropped or not self._spans or any(s['status'] == 'INCOMPLETE' for s in self._spans.values()):
            state = 'INCOMPLETE'
        return dict(format_version='1.0', trace_id=self._id, status=state, limit=self._limit,
                    dropped_spans=self._dropped, spans=[s.copy() for s in self._spans.values()],
                    scope='LOCAL_COVERAGE_ONLY_HOST_COUNTERS_UNVERIFIED')

    def export_jsonl(self, *, state='COMPLETE', max_bytes=MAX_BYTES, canaries=()):
        report = self.report(state=state)
        spans = report.pop('spans')
        return _jsonl(report, spans, max_bytes, canaries)
