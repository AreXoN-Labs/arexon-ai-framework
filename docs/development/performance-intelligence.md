# Performance Intelligence PI01 and PI02

The existing Performance Dashboard reads bounded local Codex rollout snapshots
on demand. A project may appear before any session has been observed. Current
registry availability and historically observed MCP results have separate
columns. The monitor sends no model requests and starts no background service.

Installer qualification, physical-platform test gates and publisher approval
remain in the [public verification record](../reports/public-status.md).

## Source and attribution

| Source | What it establishes | Boundary |
| --- | --- | --- |
| Canonical rollout header | Session ID, starting directory, declared origin and main or auxiliary role where present | Path attribution uses the nearest registered ancestor. An unregistered path, a moved directory or a capture outside the configured window may leave no match. Current registry status supplies no history. |
| Native origin | CLI, exec, VS Code or App Server when declared | Launcher, Project Manager and a direct CLI start can share the same origin. A resumed conversation may keep its original header. A conflicting origin remains unknown. |
| Turn settings | Recorded model and reasoning effort | Provider reroutes and settings outside retained events remain unobserved. Reasoning effort and reasoning output tokens are separate measures. |
| Native counters | Latest valid cumulative input, output, cached input, reasoning output and total | Cache is part of input, reasoning is part of output. Uncached input subtracts cached from input. Cumulative samples are never summed. A partial snapshot can expose its last observed counter in JSON and is excluded from completed-session totals. |
| Native window grouping | Main-session totals by registered project and UTC session-start day | Codex auto-review and subagent sessions appear separately. Unknown roles and possible parent-child overlap prevent combined totals. These are native usage observations, with no billing or whole-environment completeness claim. |
| Turn records | Completed or aborted identifiers, recorded duration, first-token latency and explicit terminal error presence | Dashboard retains up to 128 recent task records per session. A missing or conflicting terminal duration remains unknown. First-token latency includes setup. Per-task tokens and model-only wall time have no reliable attribution in this native history. |
| Native tool events | Model tool request IDs, native MCP completions and available call durations, subagent starts and selected review requests | Incomplete or unrecognized event channels cannot establish a zero. Native and AreXoN MCP totals sum individual measured durations, which may overlap. |
| AreXoN support and memory results | Outcome, support mode, recorded UTF-8 response text bytes and allowlisted memory operation names when present | Rejected, absent and unrecognized results can leave measurements unknown. The native result establishes recorded delivery at the client boundary. How much text the model received after client handling, or relied on, requires separate evidence. Memory text, queries, fact IDs and tool arguments are excluded from projections. |
| Optional AreXoN MCP result metadata | Callback duration and support preparation duration, bundled selected resource IDs and total selection count | Older records and clients that drop metadata cannot supply it retroactively. Preparation is contained in the handler, which is contained in the MCP call. Owner resource IDs and bodies stay out of measurement metadata. A selection does not establish a skill, agent, rule or procedure was followed. |
| Local monitor process | Scan CPU and wall time, process peak RSS on Darwin/Linux, free bytes on the log volume | These are measurements of the monitor and its volume. Historical Codex task CPU, RAM, disk activity and pure model time require separate instrumentation. |

Source shape follows the pinned [Codex protocol events](https://raw.githubusercontent.com/openai/codex/rust-v0.179.0/codex-rs/protocol/src/protocol.rs)
and [native item structures](https://raw.githubusercontent.com/openai/codex/rust-v0.179.0/codex-rs/protocol/src/items.rs).
The [native tool output path](https://raw.githubusercontent.com/openai/codex/rust-v0.179.0/codex-rs/tools/src/tool_output.rs)
treats result metadata as client data. AreXoN adds it to the optional local
Codex tools and preserves the original response and envelope when metadata
exceeds the wire limit. Changing client versions or output modes needs
separate checks.

## Missing values and recovery

- Missing header, role or directory binding can be recovered only from a valid
  native header or a separately verified project mapping. A current profile is
  insufficient to reconstruct past launch state.
- A session with no matched header may have work outside the captured dates, in
  a different Codex home, or in archived history. The log-root option accepts a
  separate directory of uncompressed native rollouts. Compressed native archives
  are reported outside the capture. They require a separate bounded,
  owner-controlled read before their contents can count toward coverage.
  Duplicate session IDs within a capture are excluded. Export totals from
  different captures stay separate.
- A recent-session, file-size, byte or event limit leaves incomplete coverage.
  Narrow the date range or select one project and rerun. Broken JSON, a counter
  reset or a conflicting observation is isolated to the affected evidence.
- Missing counters, durations, model or effort require the corresponding valid
  native records. Missing preparation and handler time require retained result
  metadata from a measured operation. The collector does not estimate them.
- No observed call, review, agent or memory operation is scoped to the retained
  stream. ACTIVE establishes present availability only. Unknown metrics retain
  reasons and are excluded from complete totals.

## Refresh, privacy and resource limits

A registered HTML refresh reuses a single private, disposable projection beside
the report. A caller may use the cache option explicitly. The cache is bounded
to 8 MiB and retains only current-scope registry path evidence and numeric or
categorical projections. Prompt text, tool payloads and memory entries stay in
their original source. Reuse requires the same scoped path and open regular-file
identity, size and timestamps. Changed files are revalidated and read within the
existing byte budget. An unchanged completed session can skip the log body.
Growing files are re-read as bounded snapshots. There is no tailing service.

The report and its cache include project paths and operational metadata. Keep
them local and private. Dashboard and cache writes respect the 30 GiB free-space
floor on their destination. The native client can continue running during an
unavailable monitor or refresh.

## Verification scope and next work

Synthetic regressions cover native counters, zero versus absent data,
conflicting observations, exact project matching, disclosure boundaries, cache
reuse, append and file replacement. Source and installed MCP tests use no model
calls. [Open the user guide](../user-guide/lite-start-here.md#review-the-performance-dashboard).

Task-linked usage, native platform drift validation and append-only cursors
still need separate evidence. Completed local improvements are below.

## PI03 and PI04 selection and local performance

The default Codex tool remains optional. LIGHT, SMART and DEEP keep their
existing task scope and explicit minimum. The routing classifier discounts a
standalone exclusion of a security audit or threat model. Risk terms in
constraints remain evidence for optional support. Rule applicability operates
on the complete original input. Mandatory rules, owner guidance, dependency
checks, case of scope uncertainty and explicit agent selection retain their
existing paths. The compact response shares its common precedence and
permissions preface. Verbatim delivery receipts still use their full format.

Each local Codex MCP connection reopens the bounded installed manifest for
every support request. Exact current bytes may reuse the already verified
catalog. A new selection independently acquires and verifies its selected
packs. Repeated accesses to an asset within the same selection reuse that
verified copy. Owner files and current rule policy remain separately acquired.
The process keeps no reusable prepared answers and makes no additional MCP
or model calls. Clients can request support again when the task scope changes.

Read-only memory retains exact source and current and previous generation
checks. Each of the two handles used to read the state must match the pinned
storage root. This removes a redundant storage root acquisition. The project
decision file backend and SQLite schema are unchanged. Existing ranking and
provenance checks still determine which matching facts remain current.

Native rollout token events and App Server notifications are distinct
sources. The [rollout protocol](https://raw.githubusercontent.com/openai/codex/rust-v0.179.0/codex-rs/protocol/src/protocol.rs)
contains cumulative and last-usage counters. The
[App Server thread schema](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/app-server-protocol/src/protocol/v2/thread.rs)
also defines a turn identifier for the usage notification. A labelled
notification alone does not establish an entire task's usage. Session totals
may include other turns, and a last-usage sample may be only one request.
The local Dashboard keeps per-task tokens unknown without verified attribution.

The JSON field interpretation stays shared across platforms. The tested
transport and local monitoring evidence applies to macOS arm64. Windows and
Linux native capture, deployment and different client builds need their own
verification. Historical local logs cannot retroactively attest newly emitted
MCP timing metadata. Offline paired checks compare selection, instruction
content and transport time. They provide no evidence of model effectiveness
or token savings. A future tail reader would need replay equivalence and
evidence that it detects earlier edits, replacement and truncation.

## PI05 startup and refresh costs

The local pre-launch check can verify effective configuration with the native
App Server and confirm that the exact owned MCP endpoint publishes its
support tool. The catalog depends on the admitted runtime. Runtime and
payload verification, native trust and MCP transport checks remain in place.
A version-only native process is a lower-cost command with a different scope.
Neither path measures the model or the time to an interactive response.

Packed-catalog validation uses one compiled predicate for the same C0
characters, length limit and string type. Manifest, asset and instruction
identity validation still applies. This changes neither the resulting
guidance nor its token accounting. The lightweight availability check and
support packet preparation do not open a project SQLite database. Other
operations keep the existing connection and transaction guards.

The private Dashboard projection also keeps the UTC date for a native header
known to match none of the registered roots. Its key is bound to the exact
descriptor identity and registered-root set. The unregistered directory name
and its transcript stay out of the cache. Adding or removing a root causes
fresh attribution. Unmatched headers still participate in duplicate-session
detection. Storage remains subject to the existing 8 MiB projection limit and
the free-space guard. Changed source files are revalidated before reporting.

PI05 compares equivalent local refresh outputs and cold support responses.
Retained native rollout coverage still cannot assign token counts to tasks
without a reliable source of task identity and complete accounting. Native
MCP retention must be assessed from an observed ordinary session, separately
from tool listing or isolated transport metadata.

## Reading MCP adoption evidence

Native project trust and the effective Codex configuration govern eligibility.
A read-only startup check can establish that Codex accepted the exact scoped
configuration and that the endpoint listed `arexon_support`. This is a startup
sample. A deferred namespace may show only a preview before discovery. The
startup check does not establish what a particular model inference received,
whether it requested a tool, or whether the result changed its solution.

`arexon_support` describes scoped help for project-specific or specialist work
and asks for the task and relevant source paths. Support selection runs inside
that request. The server advises native execution for routine work, and can
direct callers to obtain project guidance when configured. An enabled memory
route advertises cited decisions and handoff facts before the routine guidance.
The project must allow that route. Tool visibility is also subject to native
trust, tool discovery and permissions. This preserves voluntary use at the
task boundary and avoids injecting a guidance packet at startup.

A bounded rollout review can distinguish an observed tool request, start,
completion and result. The inventory includes all kinds of native events.
The absence of requests in a sampled window supplies neither model-wide
adoption evidence nor an explanation of individual tool choices. Files that
exceed a read bound stay outside the capture, and historical tool visibility
at inference requires separate native evidence.

Historical [interactive support and cited-memory checks](../reports/lite-three-arm-pilot.md)
demonstrate model delivery or use only for their pinned candidate and
workload. An ordinary trace with no recorded call cannot establish server
metadata retention or a resource-selection effect. Consult the
[minimal comparison screen](../planning/lite-pre-release-benchmark.md#minimal-screen-for-the-installed-pi01pi05-line)
for the proposed quality-reviewed and matched measurement across all three arms.

## Dashboard totals and refresh

The Dashboard shows available measurements for the chosen project and dates.
A value marked **≥** is an observed minimum for an incomplete selection. Its
coverage is the number of captured sessions with that measurement divided by
the number of captured sessions in that selection. File and byte limits may
leave further sessions outside the denominator. The displayed cache share is
calculated from sessions with both cached and uncached input counts. The
percentage describes that observed sample. A genuine zero remains visible.
An unavailable measurement has an explicit reason.

Token trends and main-session totals use the native main-session counter once.
Each plotted stack shows the sum of uncached input, cached input and output for
sessions with all three components. Auto-reviews, subagents and unknown roles
remain separate. Their counts and per-session measurements are visible. The
report does not calculate an auxiliary token sum without evidence that separate
native counters are disjoint.

Capture limits, incomplete sessions and validation errors have separate
indicators. Fixed diagnostics describe the validation category without exposing
exception or log text. The dashboard distinguishes project registration and
owned MCP configuration from observed tool requests, starts and completions.
A success records a client-side result. It cannot certify which resources the
model consumed. Where the source supplies resource IDs, mode, handler time or
memory operation, the call details display them. Unknown outcomes are
counted independently from confirmed failures.

Use the installed management entry to refresh the single report. A
MacBook deployment can expose the same operation as a Finder launcher which
resolves the selected release, refreshes the last seven UTC dates and opens
the existing report. Filters work inside the captured interval. The projection
cache is reused by refreshes and invalidated by source identity, registry
scope or schema changes. An initial capture or schema upgrade may be cold.
Unchanged canonical headers and complete session projections can be reused.
Monitor CPU, RSS and collection time describe the local monitor process.
They do not measure model inference.

## Indexed history

The existing local observer can persist a compact session projection in a
private SQLite index. The index inventories regular native JSONL and Zstandard
rollouts, including the native archive directory when present. It authenticates
canonical headers before recording registered-project data. The same observer
used for the recent Dashboard reads the underlying events. The index stores
project attribution, counters and bounded tool metadata. It stores no prompts,
log bodies, tool arguments, memory facts or packet text.

A requested update indexes a bounded batch of new or changed files. Each
successful record commits independently and the next invocation resumes at
the remaining files. The index compares file identities and the project
registry scope. It withholds competing files with the same native session
identity and replaces the projection of a resumed session whose file changed.
A read-only refresh does not start historical ingestion. This preserves the
work already done by the recent Dashboard projection and keeps cold indexing
separate. Files beyond bounds, undecodable archives, competing identities
and unavailable event channels remain visible as limits. Zstandard decoding
uses the optional standard Python module with bounded source reads, expansion
and window size. The index requires an owned private directory and preserves
the existing 30 GiB disk reserve. A previous Framework version can ignore
the separate history index when rolled back. It can rebuild a compatible
recent projection according to its own cache rules.

The native client records cumulative token totals. The observer keeps the
latest validated session counter and computes calendar intervals by subtraction.
Reasoning and cached input are subsets. The observer attributes an interval
only when both recorded endpoints share one UTC date and their timestamps
belong to the valid chronological sequence. The first cumulative sample,
cross-midnight intervals and intervals adjacent to invalid timestamps remain
unassigned. Calendar rows report a count of observed session-days. The
complete daily denominator is unknown. The all-history total and project,
model and reasoning cohorts use full measured root counters separately.
Model and effort cohorts use only a single observed setting per session.
Mixed and missing settings form a separate cohort. Auxiliary child and review
counters remain separate because inherited activity may overlap with their
parents or siblings. This scope cannot establish disjointness for a fork
whose native records do not identify its lineage. [Codex CLI token protocol](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/protocol/src/protocol.rs)

Catalog inventory is derived from the admitted packed catalog. Selected
resource IDs and mode come from a recorded support result. The indexed table
reports successful client results that recorded a selection. An unobserved
selection does not establish that the resource was unused. Packet bytes are
measured at the client boundary with no per-resource cost attribution.
Memory results can carry operation, count-only matches or invalidations and
timing, subject to client recording. Missing prior metadata stays unknown.
Presence, a tool description, a request, a result and demonstrated model use
are separate evidence. Natural timing and quality effects require the
[separately approved matched comparison](../planning/lite-pre-release-benchmark.md#minimal-screen-for-the-installed-pi01pi05-line).
