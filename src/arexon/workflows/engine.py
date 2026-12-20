"""Bounded, sequential workflow coordination for trusted in-process callbacks.

This is not a sandbox or callback authentication mechanism. The host registers
trusted code separately from task data and retains all platform permissions.
Resource units and cancellation are cooperative; callbacks cannot be preempted.
Checkpoints describe RAM state only: they grant no durable replay or native-effect
recovery. Acceptance and reviewer identities are host-supplied evidence, not proof
of a real independent review or successful external tests.
"""
from collections.abc import Mapping
from dataclasses import asdict, dataclass
from hashlib import sha256
from heapq import heappop, heappush
import json
import re
from types import MappingProxyType


class WorkflowError(ValueError):
    """Closed validation or execution failure code, without callback secrets."""


def _need(condition, code='INVALID_INPUT'):
    if not condition:
        raise WorkflowError(code)


def _name(value):
    _need(type(value) is str and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}', value) is not None)


def _positive(value, ceiling):
    _need(type(value) is int and 1 <= value <= ceiling)


def _digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()


@dataclass(frozen=True)
class WorkItem:
    item_id: str
    owner: str
    callback_key: str
    dependencies: tuple[str, ...] = ()
    acceptance: tuple[str, ...] = ()
    requires_review: bool = False
    max_attempts: int = 1
    idempotent: bool = False
    resource_units: int = 100

    def __post_init__(self):
        for value in (self.item_id, self.owner, self.callback_key):
            _name(value)
        for values in (self.dependencies, self.acceptance):
            _need(type(values) is tuple and len(values) <= 1000)
            for value in values:
                _name(value)
            _need(len(values) == len(set(values)))
        _need(bool(self.acceptance) and self.item_id not in self.dependencies)
        _need(type(self.requires_review) is bool and type(self.idempotent) is bool)
        _positive(self.max_attempts, 3)
        _positive(self.resource_units, 1_000_000)


@dataclass(frozen=True)
class WorkResult:
    artifact: bytes
    checks: Mapping

    def __post_init__(self):
        _need(type(self.artifact) is bytes)
        _need(type(self.checks) is dict and len(self.checks) <= 1000)
        for key in self.checks:
            _name(key)
        object.__setattr__(self, 'checks', MappingProxyType(dict(self.checks)))


class RetryableFailure(Exception):
    """Host callback explicitly reports a retryable failure and evidence identity."""

    def __init__(self, evidence):
        _need(type(evidence) is str and 0 < len(evidence) <= 1024)
        self.evidence_digest = sha256(evidence.encode()).hexdigest()
        super().__init__('RETRYABLE_FAILURE')


class Cancellation:
    """Cooperative signal; no process termination or platform permission changes."""

    def __init__(self):
        self._cancelled = False

    @property
    def cancelled(self):
        return self._cancelled

    def cancel(self):
        self._cancelled = True

    def check(self):
        if self._cancelled:
            raise WorkflowError('CANCELLED')


@dataclass(frozen=True)
class ExecutionContext:
    item_id: str
    owner: str
    attempt: int
    dependency_digests: Mapping
    dependency_artifacts: Mapping
    consume: object
    check_cancelled: object


class _Allocation:
    def __init__(self, engine, item):
        self.engine, self.item = engine, item
        self.used, self.active, self.violation = 0, True, False

    def consume(self, units=1):
        _need(self.active, 'CONTEXT_CLOSED')
        self.engine._cancellation.check()
        try:
            _positive(units, 1_000_000)
            _need(self.used + units <= self.item.resource_units and
                  self.engine._units + units <= self.engine._max_units, 'RESOURCE_LIMIT')
        except WorkflowError:
            self.violation = True
            raise
        self.used += units
        self.engine._units += units


class WorkflowEngine:
    """Deterministic DAG execution; no JSON loading, code discovery or implicit IO.

    Callbacks return WorkResult. Every declared acceptance check must be exactly
    True, with no missing/extra checks. Review-gated work unblocks descendants only
    after an accepted review bound to the exact artifact and acceptance digest.
    max_dispatches and max_resource_units are lifetime budgets, also across run().
    """

    def __init__(self, items, callbacks, *, cancellation=None, max_items=1000,
                 max_dispatches=3000, max_resource_units=1_000_000,
                 max_artifact_bytes=1_048_576, max_total_artifact_bytes=8_388_608,
                 max_events=10_000):
        _positive(max_items, 1000)
        _positive(max_dispatches, 3000)
        _positive(max_resource_units, 1_000_000)
        _positive(max_artifact_bytes, 16_777_216)
        _positive(max_total_artifact_bytes, 67_108_864)
        _positive(max_events, 10_000)
        _need(type(items) in (list, tuple) and 0 < len(items) <= max_items)
        _need(type(callbacks) is dict and len(callbacks) <= max_items)
        _need(all(type(item) is WorkItem for item in items))
        _need(all(type(key) is str and callable(fn) for key, fn in callbacks.items()))
        self._items = {item.item_id: item for item in items}
        _need(len(self._items) == len(items), 'DUPLICATE_TASK')
        _need(all(item.callback_key in callbacks for item in items), 'UNKNOWN_CALLBACK')
        _need(all(set(item.dependencies) <= self._items.keys() for item in items), 'MISSING_DEPENDENCY')
        self._callbacks = dict(callbacks)
        self._children = {key: [] for key in self._items}
        remaining = {item.item_id: len(item.dependencies) for item in items}
        ready = []
        for item in items:
            for key in item.dependencies:
                self._children[key].append(item.item_id)
            if not item.dependencies:
                heappush(ready, item.item_id)
        plan = []
        while ready:
            key = heappop(ready)
            plan.append(key)
            for child in self._children[key]:
                remaining[child] -= 1
                if not remaining[child]:
                    heappush(ready, child)
        _need(len(plan) == len(items), 'DEPENDENCY_CYCLE')
        self.plan = tuple(plan)
        _need(cancellation is None or type(cancellation) is Cancellation)
        self._cancellation = cancellation if cancellation is not None else Cancellation()
        self._max_dispatches = max_dispatches
        self._max_units = max_resource_units
        self._max_artifact = max_artifact_bytes
        self._max_total_artifact = max_total_artifact_bytes
        self._artifacts = {}
        self._max_events = max_events
        self._attempts = 0
        self._units = 0
        self._running = False
        self._records = {key: dict(state='PENDING', attempts=0, generation_attempts=0, error=None,
                                  artifact_digest=None, evidence_digest=None,
                                  checks={}, review=None) for key in self.plan}
        self._history = []

    def _item(self, key):
        _name(key)
        _need(key in self._items, 'UNKNOWN_TASK')
        return self._items[key]

    def _accept(self, key, output):
        item = self._items[key]
        _need(type(output) is WorkResult, 'INVALID_RESULT')
        _need(len(output.artifact) <= self._max_artifact, 'ARTIFACT_LIMIT')
        _need(sum(len(body) for name, body in self._artifacts.items() if name != key) +
              len(output.artifact) <= self._max_total_artifact, 'ARTIFACT_LIMIT')
        checks = dict(output.checks)
        _need(set(checks) == set(item.acceptance) and all(type(value) is bool for value in checks.values()), 'INCOMPLETE_ACCEPTANCE')
        artifact_digest = sha256(output.artifact).hexdigest()
        evidence_digest = _digest(dict(task=asdict(item), artifact_digest=artifact_digest, checks=checks,
                                      dependencies={dep: self._records[dep]['evidence_digest'] for dep in item.dependencies}))
        record = self._records[key]
        self._artifacts[key] = output.artifact
        record.update(artifact_digest=artifact_digest, evidence_digest=evidence_digest,
                      checks=checks, review=None, error=None)
        if not all(checks.values()):
            record.update(state='FAILED', error='ACCEPTANCE_FAILED')
        else:
            record['state'] = 'AWAITING_REVIEW' if item.requires_review else 'PASS'

    def run(self):
        """Run ready items. Blocked/review items stay diagnosable and resumable in RAM."""
        _need(not self._running, 'REENTRANT_RUN')
        self._running = True
        try:
            for key in self.plan:
                item, record = self._items[key], self._records[key]
                if record['state'] not in ('PENDING', 'BLOCKED'):
                    continue
                if self._cancellation.cancelled:
                    record.update(state='CANCELLED', error='CANCELLED')
                    continue
                if any(self._records[dep]['state'] != 'PASS' for dep in item.dependencies):
                    record.update(state='BLOCKED', error='DEPENDENCY_NOT_COMPLETE')
                    continue
                failures = []
                while record['generation_attempts'] < item.max_attempts:
                    if self._attempts >= self._max_dispatches:
                        record.update(state='BLOCKED', error='DISPATCH_LIMIT')
                        break
                    allocation = _Allocation(self, item)
                    record['attempts'] += 1
                    record['generation_attempts'] += 1
                    self._attempts += 1
                    record.update(state='RUNNING', error=None)
                    ctx = ExecutionContext(key, item.owner, record['generation_attempts'], MappingProxyType({
                        dep: self._records[dep]['evidence_digest'] for dep in item.dependencies}),
                        MappingProxyType({dep: self._artifacts[dep] for dep in item.dependencies}),
                        allocation.consume, self._cancellation.check)
                    try:
                        allocation.consume()
                        output = self._callbacks[item.callback_key](ctx)
                        self._cancellation.check()
                        _need(not allocation.violation, 'RESOURCE_LIMIT')
                        self._accept(key, output)
                        break
                    except RetryableFailure as error:
                        if allocation.violation:
                            record.update(state='FAILED', error='RESOURCE_LIMIT')
                            break
                        failures.append(error.evidence_digest)
                        repeated = len(failures) >= 2 and failures[-1] == failures[-2]
                        code = 'REPEATED_FAILURE' if repeated else 'RETRY_EXHAUSTED'
                        record.update(state='FAILED', error=code)
                        if not item.idempotent or repeated or record['generation_attempts'] >= item.max_attempts:
                            break
                    except WorkflowError as error:
                        code = str(error)
                        # Export only engine-defined codes, never arbitrary callback messages.
                        known = {'CANCELLED', 'RESOURCE_LIMIT', 'INVALID_INPUT', 'INVALID_RESULT',
                                 'ARTIFACT_LIMIT', 'INCOMPLETE_ACCEPTANCE'}
                        code = code if code in known else 'CALLBACK_FAILED'
                        record.update(state='CANCELLED' if code == 'CANCELLED' else 'FAILED', error=code)
                        break
                    except Exception:
                        record.update(state='FAILED', error='CALLBACK_FAILED')
                        break
                    except BaseException as error:
                        # Preserve host interruption/exit semantics, but never leave
                        # a dispatch eligible for an implicit replay after unwinding.
                        interrupted = isinstance(error, KeyboardInterrupt)
                        record.update(state='CANCELLED' if interrupted else 'FAILED',
                                      error='CALLBACK_INTERRUPTED' if interrupted else 'CALLBACK_ABORTED')
                        if interrupted:
                            self._cancellation.cancel()
                        raise
                    finally:
                        allocation.active = False
        finally:
            self._running = False
        return self.report()

    def review(self, key, *, reviewer, evidence_digest, accepted, assurance):
        """Record stated reviewer assurance, not authenticated identity or test proof."""
        _need(not self._running, 'RUNNING')
        item = self._item(key)
        _name(reviewer)
        _need(reviewer != item.owner, 'SELF_REVIEW')
        _need(type(accepted) is bool and assurance in ('SELF_DECLARED', 'HOST_ATTESTED'))
        record = self._records[key]
        _need(item.requires_review and record['state'] in ('AWAITING_REVIEW', 'PASS', 'FAILED') and record['evidence_digest'] is not None, 'NOT_REVIEWABLE')
        _need(type(evidence_digest) is str and evidence_digest == record['evidence_digest'], 'STALE_REVIEW')
        _need(all(record['checks'].values()), 'ACCEPTANCE_FAILED')
        self._reserve_events(1 + (len(self._descendants(key)) if not accepted else 0))
        review = dict(author=item.owner, reviewer=reviewer, assurance=assurance,
                      evidence_digest=evidence_digest, accepted=accepted)
        record.update(review=review, state='PASS' if accepted else 'FAILED', error=None if accepted else 'REVIEW_REJECTED')
        self._history.append(dict(item_id=key, event='REVIEW', **review))
        if not accepted:
            self._invalidate_descendants(key)

    def _reserve_events(self, count):
        _need(len(self._history) + count <= self._max_events, 'HISTORY_LIMIT')

    def _descendants(self, key):
        pending = list(self._children[key])
        seen = set()
        while pending:
            child = pending.pop()
            if child in seen:
                continue
            seen.add(child)
            pending.extend(self._children[child])
        return [child for child in self.plan if child in seen]

    def _invalidate_descendants(self, key):
        for child in self._descendants(key):
            record = self._records[child]
            self._artifacts.pop(child, None)
            self._history.append(dict(item_id=child, event='INVALIDATED', evidence_digest=record['evidence_digest']))
            record.update(state='PENDING', generation_attempts=0, artifact_digest=None,
                          evidence_digest=None, checks={}, review=None, error=None)

    def revise_result(self, key, output):
        """Host replaces in-memory evidence; invalidate all dependent work and review.

        Lifetime dispatch/resource budgets and attempt history are never reset.
        This does not write or roll back any artifact or external side effect.
        """
        _need(not self._running, 'RUNNING')
        item = self._item(key)
        record = self._records[key]
        _need(record['evidence_digest'] is not None, 'NO_RESULT')
        _need(all(self._records[dep]['state'] == 'PASS' for dep in item.dependencies), 'DEPENDENCY_NOT_COMPLETE')
        previous = record['evidence_digest']
        self._reserve_events(1 + len(self._descendants(key)))
        self._accept(key, output)
        self._history.append(dict(item_id=key, event='REVISED', previous_digest=previous,
                                  evidence_digest=record['evidence_digest']))
        self._invalidate_descendants(key)

    def report(self):
        records = {key: dict(value, checks=dict(value['checks']),
                             definition=asdict(self._items[key]),
                             review=dict(value['review']) if value['review'] else None)
                   for key, value in self._records.items()}
        states = {value['state'] for value in records.values()}
        status = ('PASS' if states == {'PASS'} else 'FAIL' if 'FAILED' in states
                  else 'CANCELLED' if 'CANCELLED' in states else 'PARTIAL')
        return dict(status=status, scope='TRUSTED_IN_PROCESS_ONLY', attempts=self._attempts,
                    resource_units=self._units, items=records)

    def artifact(self, key):
        """Return immutable in-memory bytes, including evidence awaiting review."""
        self._item(key)
        _need(key in self._artifacts, 'NO_RESULT')
        return self._artifacts[key]

    def checkpoint(self):
        """Detached diagnostic snapshot. No restore method or durable/native claim."""
        content = dict(schema_version='1', durable=False, replay_authority=False,
                       report=self.report(), history=[dict(event) for event in self._history])
        return dict(content, snapshot_digest=_digest(content))
