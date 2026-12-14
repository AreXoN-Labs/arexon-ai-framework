"""Bounded local usage records, capacity reservations, and estimated prices.

The caller supplies task boundaries and counter provenance. This module does
not call a provider, enforce a provider limit, or authenticate billing data.
"""

from dataclasses import asdict, dataclass, field
import re
from threading import RLock

from arexon.contracts.validation import MAX_INT, ContractError, identity


TOKEN_FIELDS = (
    "input_tokens", "cached_input_tokens", "output_tokens", "reasoning_output_tokens",
)
USAGE_FIELDS = (*TOKEN_FIELDS, "tool_calls")
CAPACITY_FIELDS = ("requests", "context_tokens", "input_tokens", "output_tokens")
_MAX_SCOPES = 256
_MAX_SAMPLES = 1024
_MAX_RESERVATIONS = 512
MAX_CAPACITY = MAX_INT // _MAX_RESERVATIONS
_OUTCOMES = ("SUCCEEDED", "FAILED", "CANCELLED")


def _need(condition, code="INVALID_INPUT"):
    if not condition:
        raise ContractError(code)


def _identifier(value):
    _need(type(value) is str and re.fullmatch(r"[A-Za-z0-9._:/-]{1,128}", value))


def _digest(value):
    _need(type(value) is str and re.fullmatch(r"sha256:[0-9a-f]{64}", value))


def _integer(value, *, minimum=0, maximum=MAX_INT):
    _need(type(value) is int and minimum <= value <= maximum)


def _quantities(value, fields, *, default=None, maximum=MAX_INT):
    _need(type(value) is dict and len(value) <= len(fields))
    _need(all(type(key) is str and key in fields for key in value))
    result = {key: value.get(key, default) for key in fields}
    for number in result.values():
        if number is not None:
            _integer(number, maximum=maximum)
    return result


def _partition_totals(counts):
    pairs = (
        ("uncached_input_tokens", "input_tokens", "cached_input_tokens"),
        ("non_reasoning_output_tokens", "output_tokens", "reasoning_output_tokens"),
    )
    partitions = {}
    for key, total, subset in pairs:
        if counts[total] is not None and counts[subset] is not None:
            _need(counts[subset] <= counts[total])
            partitions[key] = counts[total] - counts[subset]
    return partitions


def _sum_counts(rows):
    result = {}
    for key in USAGE_FIELDS:
        values = [row[key] for row in rows]
        total = None if None in values else sum(values)
        result[key] = total if total is None or total <= MAX_INT else None
    return result


def _with_total(counts):
    input_tokens, output_tokens = counts["input_tokens"], counts["output_tokens"]
    total = None if input_tokens is None or output_tokens is None else input_tokens + output_tokens
    return dict(counts, total_tokens=total if total is None or total <= MAX_INT else None)


@dataclass
class _Epoch:
    last_sequence: int = -1
    last_event: str | None = None
    source_digest: str | None = None
    counts: dict = field(default_factory=dict)
    known: dict = field(default_factory=dict)


@dataclass
class _Scope:
    provider: str
    model: str
    attempt_id: str
    parent_id: str | None
    parent_includes_children: bool | None
    expected_children: int
    source_kind: str
    children: list = field(default_factory=list)
    epochs: list = field(default_factory=list)
    outcome: str | None = None


class UsageLedger:
    """One task's single rooted tree, with a caller-declared child count per scope.

    Each epoch's cumulative feed starts at zero at that scope boundary. A caller
    with a session-wide baseline must first derive a scoped observation. Epoch 0
    is implicit, and its successor must be declared with reset=True. A scope
    outcome applies to its observations across all epochs. Use separate scopes
    and attempt IDs for independently attributed outcomes.

    A False inclusion flag declares that a parent's own counts and its immediate
    child subtrees are disjoint. A True flag declares that parent counts cover
    the child subtrees in full. An unknown relationship blocks aggregation once
    children are expected. OBSERVED labels a host observation with a supplied
    source digest, and carries no transport authentication.
    """

    def __init__(self, task_id, *, scope_limit=64, sample_limit=512):
        _identifier(task_id)
        _integer(scope_limit, minimum=1, maximum=_MAX_SCOPES)
        _integer(sample_limit, minimum=1, maximum=_MAX_SAMPLES)
        self._task_id = task_id
        self._scope_limit = scope_limit
        self._sample_limit = sample_limit
        self._scopes = {}
        self._events = {}
        self._lock = RLock()

    def add_scope(self, scope_id, *, provider, model, attempt_id, parent_id=None,
                  parent_includes_children=None, expected_children=0, source_kind="CALLER_SUPPLIED"):
        """Register a scope before recording events. Zero expected children declares a leaf."""
        for value in (scope_id, provider, model, attempt_id):
            _identifier(value)
        if parent_id is not None:
            _identifier(parent_id)
        _integer(expected_children, maximum=self._scope_limit - 1)
        _need(parent_includes_children is None or type(parent_includes_children) is bool)
        _need(type(source_kind) is str and source_kind in ("CALLER_SUPPLIED", "OBSERVED"))
        with self._lock:
            _need(scope_id not in self._scopes, "CONFLICT")
            _need(len(self._scopes) < self._scope_limit, "INCOMPLETE")
            parent = self._scopes.get(parent_id)
            if parent_id is None:
                _need(not self._scopes, "CONFLICT")
            else:
                _need(parent is not None, "DRIFT")
                _need(len(parent.children) < parent.expected_children, "CONFLICT")
                parent.children.append(scope_id)
            self._scopes[scope_id] = _Scope(
                provider, model, attempt_id, parent_id, parent_includes_children,
                expected_children, source_kind,
            )

    def observe(self, scope_id, event_id, *, epoch, sequence, counters, reset=False, source_digest=None):
        """Return True for a new event and False for an exact replay, even after closure."""
        _identifier(scope_id)
        _identifier(event_id)
        _integer(epoch, maximum=self._sample_limit - 1)
        _integer(sequence)
        _need(type(reset) is bool)
        if source_digest is not None:
            _digest(source_digest)
        counts = _quantities(counters, USAGE_FIELDS)
        known = {key: value for key, value in counts.items() if value is not None}
        known.update(_partition_totals(counts))
        event_key = (scope_id, epoch, event_id)
        supplied_counts = {key: counts[key] for key in counters}
        event_digest = identity(dict(sequence=sequence, counters=supplied_counts, reset=reset,
                                     source_digest=source_digest))
        with self._lock:
            scope = self._scopes.get(scope_id)
            _need(scope is not None, "DRIFT")
            _need(scope.source_kind != "OBSERVED" or source_digest is not None)
            if event_key in self._events:
                _need(self._events[event_key] == event_digest, "CONFLICT")
                return False
            _need(scope.outcome is None, "CONFLICT")
            _need(len(self._events) < self._sample_limit, "INCOMPLETE")

            current = len(scope.epochs) - 1
            if epoch == current:
                _need(not reset, "CONFLICT")
                sample = scope.epochs[-1]
            else:
                _need(epoch == current + 1 and reset == (epoch > 0), "CONFLICT")
                sample = _Epoch()

            _need(sequence > sample.last_sequence, "CONFLICT")
            _need(all(value >= sample.known.get(key, 0) for key, value in known.items()), "CONFLICT")
            for total, subset, remainder in (
                ("input_tokens", "cached_input_tokens", "uncached_input_tokens"),
                ("output_tokens", "reasoning_output_tokens", "non_reasoning_output_tokens"),
            ):
                subset_floor = known.get(subset, sample.known.get(subset, 0))
                remainder_floor = known.get(remainder, sample.known.get(remainder, 0))
                _need(known.get(total, MAX_INT) >= subset_floor + remainder_floor, "CONFLICT")
            sample.known.update(known)
            sample.last_sequence = sequence
            sample.last_event = event_id
            sample.source_digest = source_digest
            sample.counts = counts
            if epoch != current:
                scope.epochs.append(sample)
            self._events[event_key] = event_digest
            return True

    def finish(self, scope_id, outcome):
        """Record a terminal outcome; matching repeats are idempotent."""
        _identifier(scope_id)
        _need(type(outcome) is str and outcome in _OUTCOMES)
        with self._lock:
            scope = self._scopes.get(scope_id)
            _need(scope is not None, "DRIFT")
            _need(scope.outcome in (None, outcome), "CONFLICT")
            scope.outcome = outcome

    def report(self):
        """Return detached direct counters, plus aggregate and success coverage.

        Tool calls are optional alongside token observations. A complete token
        aggregate can still have unknown tool calls, which blocks pricing.
        """
        with self._lock:
            direct, totals, successes, reasons = {}, {}, {}, {}
            # Children are always registered after their parent.
            for scope_id, scope in reversed(self._scopes.items()):
                samples = scope.epochs
                own = (_sum_counts([sample.counts for sample in samples]) if samples
                       else dict.fromkeys(USAGE_FIELDS))
                direct[scope_id] = dict(
                    scope_id=scope_id, task_id=self._task_id, provider=scope.provider,
                    model=scope.model, attempt_id=scope.attempt_id, parent_id=scope.parent_id,
                    expected_children=scope.expected_children,
                    parent_includes_children=scope.parent_includes_children,
                    outcome=scope.outcome, source_kind=scope.source_kind, counters=_with_total(own),
                    epochs=[
                        dict(epoch=index, last_sequence=sample.last_sequence,
                             last_event_id=sample.last_event, source_digest=sample.source_digest,
                             counters=_with_total(sample.counts))
                        for index, sample in enumerate(samples)
                    ],
                )
                issues = []
                if scope.outcome is None:
                    issues.append("UNFINISHED_SCOPE")
                if len(scope.children) != scope.expected_children:
                    issues.append("MISSING_CHILD_SCOPE")
                if scope.expected_children and scope.parent_includes_children is None:
                    issues.append("UNKNOWN_CHILD_OVERLAP")
                if any(own[key] is None for key in TOKEN_FIELDS) or _with_total(own)["total_tokens"] is None:
                    issues.append("MISSING_OR_OUT_OF_RANGE_COUNTERS")

                children = [totals[child] for child in scope.children]
                if any(child is None for child in children):
                    issues.append("PARTIAL_CHILD_USAGE")
                if not issues:
                    inclusive = scope.parent_includes_children is True
                    if inclusive and _inconsistent_coverage(own, children):
                        issues.append("INCONSISTENT_CHILD_COVERAGE")
                    else:
                        aggregate = own if inclusive else _sum_counts([own, *children])
                        if _with_total(aggregate)["total_tokens"] is None:
                            issues.append("OUT_OF_RANGE_AGGREGATE")
                        else:
                            totals[scope_id] = aggregate
                            successes[scope_id] = _successful_counts(
                                scope, own, aggregate, [successes[child] for child in scope.children]
                            )
                if issues:
                    totals[scope_id] = successes[scope_id] = None
                    reasons[scope_id] = issues

            root = next(iter(self._scopes), None)
            aggregate, successful = totals.get(root), successes.get(root)
            bindings = {(row.provider, row.model) for row in self._scopes.values()}
            attribution = None
            if aggregate is not None and len(bindings) == 1:
                provider, model = next(iter(bindings))
                attribution = dict(provider=provider, model=model)
            return dict(
                status="COMPLETE" if aggregate is not None else "PARTIAL", task_id=self._task_id,
                root_scope_id=root, sample_count=len(self._events), attribution=attribution,
                source_authenticity="UNVERIFIED", invoice_reconciliation=None,
                scopes=[direct[scope_id] for scope_id in self._scopes],
                all_attempts=None if aggregate is None else _with_total(aggregate),
                successful_attempts=None if successful is None else _with_total(successful.counters),
                successful_attempts_status="PARTIAL" if successful is None else "COMPLETE",
                successful_attempts_reason=(
                    "UNRESOLVED_SCOPE_COVERAGE" if aggregate is None else
                    "INCLUSIVE_MIXED_OUTCOMES" if successful is None else None
                ),
                coverage_reasons=reasons if root is not None else {"ledger": ["NO_ROOT_SCOPE"]},
            )


def _inconsistent_coverage(parent, children):
    child_totals = {key: sum(child[key] for child in children) for key in TOKEN_FIELDS}
    child_parts = _partition_totals(child_totals)
    parent_limits = dict(parent, **_partition_totals(parent))
    child_minimums = dict(child_totals, **child_parts)
    child_minimums["tool_calls"] = sum(child["tool_calls"] or 0 for child in children)
    return any(parent_limits[key] is not None and minimum > parent_limits[key]
               for key, minimum in child_minimums.items())


@dataclass(frozen=True)
class _Success:
    counters: dict
    all_succeeded: bool
    none_succeeded: bool


def _successful_counts(scope, own, aggregate, children):
    if any(child is None for child in children):
        return None
    zero = dict.fromkeys(USAGE_FIELDS, 0)
    succeeded = scope.outcome == "SUCCEEDED"
    all_succeeded = succeeded and all(child.all_succeeded for child in children)
    none_succeeded = not succeeded and all(child.none_succeeded for child in children)
    if scope.parent_includes_children is True:
        # Removing failed usage from an inclusive observation requires its own mapping.
        if not all_succeeded and not none_succeeded:
            return None
        return _Success(aggregate if all_succeeded else zero, all_succeeded, none_succeeded)
    counts = _sum_counts([own if succeeded else zero, *(child.counters for child in children)])
    return _Success(counts, all_succeeded, none_succeeded)


@dataclass
class _Reservation:
    owner: str
    parent_id: str | None
    required: bool
    limits: dict
    children: list = field(default_factory=list)
    outcome: str | None = None
    used: dict | None = None


class BudgetPool:
    """An in-memory, owner-tagged pool for declared additive work capacity.

    Each capacity field is bounded by MAX_CAPACITY; omitted pool fields are
    unknown. Reservations may cover only known dimensions. Child envelopes
    partition their parent's reservation and share its owner and priority.
    Context tokens are an additive local allowance across the work in this
    pool. Admission is local and does not check a provider context window.

    Reconcile a reservation's own exclusive usage, after all children have
    reported terminal outcomes. Missing usage keeps that dimension's remaining
    envelope committed until a later reconciliation supplies a value. Even
    failed/cancelled usage and reported overruns continue to consume capacity.
    Callers must partition envelopes before executing work and keep any own work
    within the remainder. Owner labels are logical IDs supplied by the host.
    """

    def __init__(self, capacities, *, required_capacity=None, reservation_limit=128):
        capacities = _quantities(capacities, CAPACITY_FIELDS, maximum=MAX_CAPACITY)
        required = _quantities({} if required_capacity is None else required_capacity,
                               CAPACITY_FIELDS, default=0, maximum=MAX_CAPACITY)
        for key in CAPACITY_FIELDS:
            _need(required[key] is not None and required[key] <= (capacities[key] or 0))
        _integer(reservation_limit, minimum=1, maximum=_MAX_RESERVATIONS)
        self._capacities = capacities
        self._required = required
        self._limit = reservation_limit
        self._reservations = {}
        self._lock = RLock()

    def _exposures(self):
        exposures = {}
        for reservation_id, reservation in reversed(self._reservations.items()):
            child_total = {
                key: sum(exposures[child][key] for child in reservation.children)
                for key in CAPACITY_FIELDS
            }
            exposures[reservation_id] = {
                key: max(reservation.limits[key], child_total[key])
                if reservation.used is None or reservation.used[key] is None
                else reservation.used[key] + child_total[key]
                for key in CAPACITY_FIELDS
            }
        return exposures

    def _root_exposures(self, exposures):
        required = dict.fromkeys(CAPACITY_FIELDS, 0)
        optional = required.copy()
        for reservation_id, reservation in self._reservations.items():
            if reservation.parent_id is None:
                target = required if reservation.required else optional
                for key in CAPACITY_FIELDS:
                    target[key] += exposures[reservation_id][key]
        return required, optional

    def _available(self, key, required, required_used, optional_used):
        capacity = self._capacities[key]
        if capacity is None:
            return None
        protected = required_used if required else max(required_used, self._required[key])
        return max(0, capacity - protected - optional_used)

    def reserve(self, reservation_id, *, owner, limits, required=False, parent_id=None):
        """Admit an owned ID once; a child must match its parent's work priority."""
        _identifier(reservation_id)
        _identifier(owner)
        _need(type(required) is bool)
        if parent_id is not None:
            _identifier(parent_id)
        limits = _quantities(limits, CAPACITY_FIELDS, default=0, maximum=MAX_CAPACITY)
        _need(None not in limits.values() and any(limits.values()))
        with self._lock:
            _need(reservation_id not in self._reservations, "CONFLICT")
            _need(len(self._reservations) < self._limit, "INCOMPLETE")
            exposures = self._exposures()
            if parent_id is None:
                required_used, optional_used = self._root_exposures(exposures)
                available = {key: self._available(key, required, required_used[key], optional_used[key])
                             for key in CAPACITY_FIELDS}
            else:
                parent = self._reservations.get(parent_id)
                _need(parent is not None and parent.owner == owner and parent.required == required, "DENIED")
                _need(parent.outcome is None, "CONFLICT")
                available = {
                    key: parent.limits[key] - sum(exposures[child][key] for child in parent.children)
                    for key in CAPACITY_FIELDS
                }
            for key, number in limits.items():
                if number:
                    _need(self._capacities[key] is not None, "UNAVAILABLE")
                    _need(number <= available[key], "INCOMPLETE")
            self._reservations[reservation_id] = _Reservation(owner, parent_id, required, limits)
            if parent_id is not None:
                parent.children.append(reservation_id)

    def reconcile(self, reservation_id, *, owner, outcome, used=None):
        """Close with exclusive usage or fill unknown values for the same outcome."""
        _identifier(reservation_id)
        _identifier(owner)
        _need(type(outcome) is str and outcome in _OUTCOMES)
        provided = {} if used is None else used
        values = _quantities(provided, CAPACITY_FIELDS, maximum=MAX_CAPACITY)
        provided_keys = set(provided)
        with self._lock:
            entry = self._reservations.get(reservation_id)
            _need(entry is not None and entry.owner == owner, "DENIED")
            _need(entry.outcome in (None, outcome), "CONFLICT")
            _need(all(self._reservations[child].outcome is not None for child in entry.children),
                  "INCOMPLETE")
            if entry.used is not None:
                for key, previous in entry.used.items():
                    if previous is not None:
                        _need(key not in provided_keys or values[key] == previous, "CONFLICT")
                        values[key] = previous
            entry.used, entry.outcome = values, outcome

    def cancel(self, reservation_id, *, owner, used=None):
        """Close as cancelled. Supply explicit zero usage to release an unused allowance."""
        self.reconcile(reservation_id, owner=owner, outcome="CANCELLED", used=used)

    def report(self):
        """Return detached capacity, per-reservation usage, and enforcement status."""
        with self._lock:
            exposures = self._exposures()
            required, optional = self._root_exposures(exposures)
            dimensions = {
                key: dict(
                    capacity=capacity, required_protected=self._required[key],
                    required_committed=required[key], optional_committed=optional[key],
                    available_required=self._available(key, True, required[key], optional[key]),
                    available_optional=self._available(key, False, required[key], optional[key]),
                    overrun=None if capacity is None else max(0, required[key] + optional[key] - capacity),
                    admission="DECLARED_CAPACITY" if capacity is not None else "UNAVAILABLE",
                )
                for key, capacity in self._capacities.items()
            }
            reservations = [
                dict(reservation_id=reservation_id, owner=entry.owner, parent_id=entry.parent_id,
                     required=entry.required, limits=dict(entry.limits), outcome=entry.outcome,
                     exclusive_usage=None if entry.used is None else dict(entry.used),
                     committed=dict(exposures[reservation_id]),
                     unknown_reserved_usage=[] if entry.used is None else [
                         key for key in CAPACITY_FIELDS if entry.limits[key] and entry.used[key] is None
                     ],
                     overrun={key: max(0, exposures[reservation_id][key] - entry.limits[key])
                              for key in CAPACITY_FIELDS})
                for reservation_id, entry in self._reservations.items()
            ]
            return dict(dimensions=dimensions, reservations=reservations,
                        provider_enforcement="UNAVAILABLE", monetary_enforcement="UNAVAILABLE")


@dataclass(frozen=True)
class PriceSchedule:
    """Integer micro-currency rates per stated unit, in a single pricing version.

    The time window is half-open. A tool rate applies only to a caller-confirmed
    homogeneous billable tool count under this same schedule.
    """

    provider: str
    model: str
    currency: str
    version: str
    source_digest: str
    effective_at_epoch_us: int
    tokens_per_unit: int
    uncached_input_micros: int | None = None
    cached_input_micros: int | None = None
    output_micros: int | None = None
    tool_micros: int | None = None
    tool_calls_per_unit: int = 1
    expires_at_epoch_us: int | None = None

    def __post_init__(self):
        for value in (self.provider, self.model, self.version):
            _identifier(value)
        _need(type(self.currency) is str and re.fullmatch(r"[A-Z]{3}", self.currency))
        _digest(self.source_digest)
        _integer(self.effective_at_epoch_us)
        if self.expires_at_epoch_us is not None:
            _integer(self.expires_at_epoch_us, minimum=self.effective_at_epoch_us + 1)
        _integer(self.tokens_per_unit, minimum=1)
        _integer(self.tool_calls_per_unit, minimum=1)
        for rate in (self.uncached_input_micros, self.cached_input_micros,
                     self.output_micros, self.tool_micros):
            if rate is not None:
                _integer(rate)


def quote_usage(pricing, *, task_id, provider, model, observed_at_epoch_us,
                counters, coverage_complete):
    """Estimate a homogeneous usage slice with one final upward rounding.

    The caller must attest complete coverage of the specific pricing mapping,
    including tools. A reported zero tool count needs no tool rate. Unknown
    counts and omitted token rates are never interpreted as zero.
    """
    _need(type(pricing) is PriceSchedule)
    for value in (task_id, provider, model):
        _identifier(value)
    _integer(observed_at_epoch_us)
    _need(type(coverage_complete) is bool)
    # Accept the derived total exported by UsageLedger, and check if present.
    counters = {} if counters is None else counters
    _need(type(counters) is dict and len(counters) <= len(USAGE_FIELDS) + 1)
    _need(all(type(key) is str for key in counters))
    counts = _quantities({key: value for key, value in counters.items() if key != "total_tokens"},
                         USAGE_FIELDS)
    if counters.get("total_tokens") is not None:
        _integer(counters["total_tokens"])
        _need(counters["total_tokens"] == _with_total(counts)["total_tokens"])
    partitions = _partition_totals(counts)
    reasons = []
    if not coverage_complete:
        reasons.append("INCOMPLETE_USAGE_COVERAGE")
    if (provider, model) != (pricing.provider, pricing.model):
        reasons.append("PROVIDER_MODEL_MISMATCH")
    if (observed_at_epoch_us < pricing.effective_at_epoch_us
            or pricing.expires_at_epoch_us is not None
            and observed_at_epoch_us >= pricing.expires_at_epoch_us):
        reasons.append("OUTSIDE_PRICING_WINDOW")
    for key in USAGE_FIELDS:
        if counts[key] is None:
            reasons.append("MISSING_COUNT:" + key)
    for key in ("uncached_input_micros", "cached_input_micros", "output_micros"):
        if getattr(pricing, key) is None:
            reasons.append("MISSING_RATE:" + key)
    if counts["tool_calls"] != 0 and pricing.tool_micros is None:
        reasons.append("MISSING_RATE:tool_micros")

    amount = None
    if not reasons:
        token_numerator = (
            partitions["uncached_input_tokens"] * pricing.uncached_input_micros
            + counts["cached_input_tokens"] * pricing.cached_input_micros
            + counts["output_tokens"] * pricing.output_micros
        )
        tool_numerator = counts["tool_calls"] * pricing.tool_micros if counts["tool_calls"] else 0
        denominator = pricing.tokens_per_unit * pricing.tool_calls_per_unit
        numerator = token_numerator * pricing.tool_calls_per_unit + tool_numerator * pricing.tokens_per_unit
        estimated = (numerator + denominator - 1) // denominator
        if estimated <= MAX_INT:
            amount = estimated
        else:
            reasons.append("AMOUNT_OUT_OF_RANGE")
    return dict(kind="ESTIMATED_CHARGE", status="UNKNOWN" if reasons else "QUOTED",
                task_id=task_id, provider=provider, model=model, observed_at_epoch_us=observed_at_epoch_us,
                pricing=asdict(pricing), amount_micros=amount, reasons=reasons, invoice_reconciliation=None)
