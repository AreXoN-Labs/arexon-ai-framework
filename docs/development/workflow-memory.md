# Project memory and workflow APIs

The installed `mvp-next` candidate exposes two Python APIs:
`arexon.context.memory.ProjectMemory` for bounded supplied facts, and
`arexon.workflows.engine.WorkflowEngine` for sequential execution of trusted
callbacks. They are separate from task/context preparation in
[`WorkflowHost`](bp05-mvp.md) and the [assisted operator](macos-pilot.md).
Neither API adds a `memory` or `workflow` command to `./arexon`.

These are local candidate capabilities, not a public release or qualification of
other platforms. Memory never performs file, network or database I/O. The engine
does execute host-registered Python callbacks with the process's existing
permissions; callback names in work items do not load code. The host remains
responsible for live authorization, trusted inputs, external effects and actual
test/reviewer evidence.

## ProjectMemory

Construct `ProjectMemory(project_id, permission_scope, *, max_entries=256,
max_sources=256, max_text_bytes=262144, max_cache_entries=32)`. The scope is a
`sha256:` digest with 64 lowercase hexadecimal digits. Identifiers use
`[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}`. Every instance method below requires keyword
arguments `project_id` and `current_scope` matching the constructor; this equality
check does not establish current permission to obtain or disclose the data.

A source pin is exactly `{"source_id": ID, "revision": INTEGER, "digest": DIGEST}`.
Revisions are integers from 1 through 9007199254740991. Pins are caller declarations;
the memory API does not acquire or authenticate source bytes.

| Method (access keywords omitted) | Behavior / return value |
| --- | --- |
| `set_source(source)` | Register a pin. Any changed pin invalidates linked facts and their transitive descendants. Return sorted removed entry IDs; an identical pin returns `[]`. |
| `withdraw_source(source_id)` | Remove a source and affected facts, including descendants; return sorted removed entry IDs. |
| `remember(entry_id, text, *, sources, transformation, confidence, parents=None)` | Store exact supplied text and provenance. All pins must be current; all parents must exist and their complete source provenance must be included. Return invalidated descendant IDs on replacement, excluding the replaced ID. Identical content is a no-op. |
| `get(entry_id)` | Return a detached entry dictionary, or `None`. |
| `forget(entry_id)` | Remove the fact and all derived descendants, clear query cache, return sorted removed IDs. An unknown ID returns `[]`. |
| `search(query, *, limit=None)` | Return detached `entries` plus retrieval/cache/authority observations. Default result limit is `min(10, max_entries)`. |
| `statistics()` | Return entry/source/text-byte counts and cache size/hit/miss counters. |
| `snapshot()` | Return canonical JSON **bytes**, containing source pins, facts, provenance and a checksum. No write occurs. |
| `ProjectMemory.from_snapshot(raw, *, project_id, current_scope, current_sources, **limits)` | Rebuild a new instance after validating the checksum, project, scope, complete current pin set and provenance graph. Constructor bounds can be supplied again. |

`transformation` is an identifier describing the caller's transformation, not an
executed function. `confidence` is a supplied integer from 0 to 100, not a
calibrated probability. Each entry has 1–128 distinct source pins, up to 128
distinct parents, and 1–65536 UTF-8 text bytes. Self-parenting and provenance cycles
are rejected. Returned entries include `text_digest`, which uses the contracts'
canonical JSON identity of the string rather than a raw-file digest.

Search normalizes NFKC Unicode and case, tokenizes with `\w+`, and ranks by the
number of distinct shared terms, breaking ties by entry ID. It is lexical retrieval,
not embeddings or semantic inference. Equivalent normalized term sets and limits
share a bounded LRU query cache. Mutations invalidate cached results. Search reports
`retrieval="DETERMINISTIC_LEXICAL"`, `current_authority="NOT_ADMITTED"`,
`client_delivery="UNKNOWN"` and `native_token_usage=None`.

Facts remain until explicit replacement, source change/withdrawal, forgetting or
instance disposal. Capacity exhaustion rejects writes instead of evicting facts.
Constructor maxima are 512 entries, 512 sources, 524288 total text bytes and 256
cache entries; all bounds must be positive integers. Serialized source/entry
metadata has an additional 983040-byte admission ceiling so accepted state remains
exportable under the shared 1 MiB JSON input limit. Query length is at most 4096
UTF-8 bytes and must contain a term; explicit limits range from 1 to `max_entries`.

Memory validation raises `arexon.contracts.validation.ContractError`; inspect its
`.code`. Important codes are `DENIED` for project/scope mismatch, `DRIFT` for stale
pins or checksum/freshness mismatch, `CONFLICT` for duplicate/cyclic provenance,
`INCOMPLETE` for missing provenance or exhausted write capacity, `INVALID_INPUT`
for malformed/bounded input and `UNSUPPORTED` for an unknown snapshot schema.

Snapshots use schema `arexon-project-memory-1` and
`durability="CALLER_MANAGED_BYTES"`. They omit permissions, query cache, delivery
state and external copies. The host must reacquire the current source pins through
an authorized adapter before restoring; echoing snapshot pins is no freshness
check. Checksums prove consistency, not authenticity. Forgetting cannot delete
earlier snapshots or copies already issued to another caller. Shared instances
require external synchronization.

## WorkflowEngine

Import `WorkItem`, `WorkResult`, `WorkflowEngine`, `WorkflowError`, `Cancellation`
and `RetryableFailure` from `arexon.workflows.engine`.

`WorkItem(item_id, owner, callback_key, dependencies=(), acceptance=(),
requires_review=False, max_attempts=1, idempotent=False, resource_units=100)` is
immutable. Dependencies and acceptance names must be distinct tuples of valid
identifiers, each containing at most 1000 names; acceptance must be nonempty.
`max_attempts` is 1–3 and `resource_units` is 1–1000000. Owners and callback keys
use the same identifier syntax as memory IDs.

`WorkflowEngine(items, callbacks, *, cancellation=None, max_items=1000,
max_dispatches=3000, max_resource_units=1000000, max_artifact_bytes=1048576,
max_total_artifact_bytes=8388608, max_events=10000)` accepts a nonempty list/tuple
of items and an explicit callback dictionary. Duplicate IDs, missing dependencies,
cycles and unregistered callback keys fail before execution. `plan` is a
deterministic topological tuple, with ready items ordered lexicographically.

Callbacks receive an immutable `ExecutionContext` with `item_id`, `owner`,
generation-local `attempt`, read-only direct `dependency_digests` and
`dependency_artifacts`, plus `consume(units=1)` and `check_cancelled()` callables.
Dependency digests are **evidence** digests, not artifact-only digests. Callbacks
return `WorkResult(artifact, checks)`: immutable bytes and a dictionary copied into
a read-only mapping. Check names must exactly equal the item's acceptance names,
with actual Boolean values; every value must be `True` to pass.

| API | Behavior |
| --- | --- |
| `run()` | Execute ready items sequentially; return `report()`. Completed/failed/cancelled items are not implicitly dispatched again. Blocked descendants can proceed after their prerequisites pass. |
| `report()` | Return detached item definitions/states, checks, digests, review metadata, lifetime attempts/resource use and aggregate status. Scope is `TRUSTED_IN_PROCESS_ONLY`. |
| `artifact(key)` | Return immutable in-memory bytes, including output awaiting review or with failed checks; availability is not acceptance. Missing output raises `NO_RESULT`. |
| `review(key, *, reviewer, evidence_digest, accepted, assurance)` | Record acceptance/rejection of the exact current evidence. Reviewer must differ from owner; assurance is `SELF_DECLARED` or `HOST_ATTESTED`. This records supplied identity, not authenticated independence. |
| `revise_result(key, output)` | Replace existing evidence, clear its review and invalidate all descendant results/reviews. Lifetime dispatch/resource budgets and attempt history remain. No external effect is undone. |
| `checkpoint()` | Return a detached diagnostic dictionary with history and `snapshot_digest`; `durable=False`, `replay_authority=False`. There is no restore API. |

An item normally moves from `PENDING` to `RUNNING`, then `PASS`,
`AWAITING_REVIEW`, `FAILED` or `CANCELLED`. Nonpassing dependencies produce
`BLOCKED`. Review-gated items unblock descendants only after an accepted review.
Evidence digests bind the work-item definition, artifact hash, checks and dependency
evidence. Revision invalidates previous review evidence even when only checks
change. Digests here are bare hexadecimal SHA256 strings, without `sha256:`.

Aggregate status is `PASS` only when every item passes; otherwise `FAIL` takes
precedence over `CANCELLED`, then `PARTIAL`. For example, an item awaiting review
and its blocked descendant produce `PARTIAL`, not a successful completed workflow.

Retries require both `idempotent=True` and `RetryableFailure(evidence)` from the
callback. Evidence is a nonempty string of at most 1024 characters; its hash is
retained for repeat detection. Consecutive identical failure evidence stops retries
with `REPEATED_FAILURE`. Other failures do not automatically retry. Ordinary
callback exceptions become `CALLBACK_FAILED` without exporting their messages;
`KeyboardInterrupt` and other process-control exceptions leave terminal item state
and are re-raised. `WorkflowError` is a `ValueError` whose message is the closed
error code. Review can reject with `SELF_REVIEW` or `STALE_REVIEW`; validation,
artifact, acceptance, resource and history limits also have explicit failure codes.

Each dispatch consumes one resource unit before the callback. Further consumption
and cancellation are cooperative; `Cancellation.cancel()` does not preempt code
or undo effects. A caught allocation violation still prevents success. Dispatch
and resource limits apply over the engine's lifetime, including later runs and
revisions. Constructor bounds are positive integers; maxima are 1000 items, 3000
dispatches, 1000000 units, 16777216 bytes per artifact, 67108864 total artifact
bytes and 10000 history events. Resource units are host accounting, not CPU/memory
or OS isolation. The engine supplies no parallel executor, durable replay,
external-effect recovery, agent launch or model invocation.

## Installed-candidate example

Set `QUALIFIED_PYTHON` to the absolute retained interpreter and `AREXON_APP` to
the existing **`mvp-next`** installation, using the [operator guide](macos-pilot.md)
with `--payload-profile mvp-next`. The retained `bp05` recipe does not contain
these modules. This package's exact wheel has58entries (53application files and
five metadata files), SHA-256
`5fc3ff978c931195dff6ff479c78424fa5ff0af526ddb322e751489f7e23b18e`.
See the [current candidate report](../reports/intensive-01.md).
Keep its admitted runtime and payload unchanged. The example runs the installed
bootstrap's admission before importing either API; it does not add repository
`src` to the import path or install anything. All facts, scope and callbacks below
are synthetic. The review entry is demonstration data, not an independent review.

```sh
"$QUALIFIED_PYTHON" -I -S -B - "$AREXON_APP" <<'PY'
import importlib.util
import sys
from hashlib import sha256
from pathlib import Path

app = Path(sys.argv[1]).absolute()
spec = importlib.util.spec_from_file_location("candidate_bootstrap", app / "arexon_bootstrap.py")
bootstrap = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bootstrap)
bootstrap.admitted_load(app)

from arexon.context.memory import ProjectMemory
from arexon.contracts.validation import ContractError, identity
from arexon.workflows.engine import WorkItem, WorkResult, WorkflowEngine, WorkflowError

# Supplied memory, lexical retrieval, snapshot and transitive invalidation.
scope = identity({"project": "demo", "policy": "synthetic-v1"})
access = dict(project_id="demo", current_scope=scope)
source = dict(source_id="guide", revision=1,
              digest="sha256:" + sha256(b"Synthetic recovery guide").hexdigest())
memory = ProjectMemory("demo", scope)
memory.set_source(source, **access)
memory.remember("base", "Recovery requires verified backups", sources=[source],
                transformation="supplied-v1", confidence=80, **access)
memory.remember("summary", "Recovery summary", sources=[source], parents=["base"],
                transformation="summary-v1", confidence=70, **access)
assert not memory.search("RECOVERY", **access)["cache_hit"]
assert memory.search("recovery", **access)["cache_hit"]
raw = memory.snapshot(**access)
# This synthetic fixture independently knows its pin; real hosts reacquire it.
restored = ProjectMemory.from_snapshot(raw, current_sources=[source], **access)
assert restored.snapshot(**access) == raw
assert restored.statistics(**access)["cache_entries"] == 0
try:
    memory.get("base", project_id="other", current_scope=scope)
except ContractError as error:
    assert error.code == "DENIED"
else:
    raise AssertionError("Cross-project access unexpectedly succeeded")
assert memory.forget("base", **access) == ["base", "summary"]
assert memory.search("recovery", **access)["entries"] == []
assert restored.get("base", **access) is not None  # Earlier copy still exists.
changed = dict(source, revision=2)
assert restored.set_source(changed, **access) == ["base", "summary"]
try:
    ProjectMemory.from_snapshot(raw, current_sources=[changed], **access)
except ContractError as error:
    assert error.code == "DRIFT"
else:
    raise AssertionError("Stale snapshot unexpectedly restored")

# Sequential dependencies, exact acceptance, review and revision.
def build(ctx):
    ctx.consume()  # In addition to the automatic dispatch unit.
    return WorkResult(b"artifact-v1", {"tests": True})

def package(ctx):
    ctx.check_cancelled()
    return WorkResult(ctx.dependency_artifacts["build"] + b"-package", {"tests": True})

items = [
    WorkItem("build", "author", "build", acceptance=("tests",), requires_review=True),
    WorkItem("package", "author", "package", dependencies=("build",), acceptance=("tests",)),
]
engine = WorkflowEngine(items, {"build": build, "package": package})
assert engine.plan == ("build", "package")
first = engine.run()
assert first["status"] == "PARTIAL"
assert first["items"]["package"]["state"] == "BLOCKED"
pin = first["items"]["build"]["evidence_digest"]
engine.review("build", reviewer="reviewer", evidence_digest=pin,
              accepted=True, assurance="SELF_DECLARED")
assert engine.run()["status"] == "PASS"
assert engine.artifact("package") == b"artifact-v1-package"
engine.revise_result("build", WorkResult(b"artifact-v2", {"tests": True}))
assert engine.report()["items"]["package"]["state"] == "PENDING"
try:
    engine.review("build", reviewer="reviewer", evidence_digest=pin,
                  accepted=True, assurance="SELF_DECLARED")
except WorkflowError as error:
    assert str(error) == "STALE_REVIEW"
else:
    raise AssertionError("Stale review unexpectedly accepted")
pin = engine.report()["items"]["build"]["evidence_digest"]
engine.review("build", reviewer="reviewer", evidence_digest=pin,
              accepted=True, assurance="SELF_DECLARED")
assert engine.run()["status"] == "PASS"
assert engine.artifact("package") == b"artifact-v2-package"
checkpoint = engine.checkpoint()
assert checkpoint["durable"] is False and checkpoint["replay_authority"] is False
print("PASS: installed memory and workflow examples")
PY
```

## Verification scope

The example and all 35 existing memory/workflow unit tests passed without skips
against the admitted installed candidate on 2026-12-14 UTC, with CPython 3.14.11
on macOS arm64. Imports were checked to resolve inside the installation rather
than repository `src`. Relative links, whitespace and the existing documentation
and basic tracked-file security workflow payloads also passed locally. These
checks do not replace GitHub CI. Candidate wheel identity:
`sha256:5fc3ff978c931195dff6ff479c78424fa5ff0af526ddb322e751489f7e23b18e`.
The checked payload pins were:

| Installed module | SHA256 |
| --- | --- |
| `arexon/context/memory.py` | `44cb8ac336f655934994afb27944af3af87d4d5224aeb9a8b357d7f58d403ea4` |
| `arexon/workflows/engine.py` | `e56de190d99d1820ef9631472493ff159891cc7a4361b054a506f738224ed589` |

Passing examples establish the demonstrated in-process behavior only. Durable
storage/restart replay, authenticated reviewer identity, external side-effect
rollback, real model/client delivery, native token accounting and other-platform
qualification were **NOT_RUN** here. See [evidence rules](evidence-and-continuity.md)
for the distinction between local checks and acceptance.
