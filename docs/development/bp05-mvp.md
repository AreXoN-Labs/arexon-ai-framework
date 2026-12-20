# Short path to a single-project macOS MVP

Current product-integration candidate: [controlled macOS pilot](macos-pilot.md).
The selector is frozen. An explicit BP05 C09 payload recipe, hybrid-to-C08 CLI
binding and bounded supplied client-counter adapter are implemented; actual build,
install, FILE/state/client pilot and27comparison trials remain NOT_RUN pending
admission. The historical source slices below retain their original scope; the
BP04 default recipe and retained qualified artifact remain unchanged.

Use the existing C01 contracts, C02 boundaries, C03 readers, C04 metadata, C05 task
preparation, C06 project state and C09 bootstrap. No new framework/runtime, dependency,
agent launcher or distribution infrastructure is needed for this slice.

| Step | Concrete behavior | Implementation / qualification |
| --- | --- | --- |
| 1 — current | Prepare a document/code Task; select declared skills/agents and dependency/resource-owner pins; build ContextPlan; verify full supplied instruction pages | Implemented as supplied-data functions and synthetic demo; installed/native qualification pending |
| 2 — current source | Existing C08 dispatch exposes supplied task prepare/show/status, context plan/show, instruction read page and inert handoff | Implemented with an explicit WorkflowHost. Default installed dispatch still refuses it; FILE/C02/C06/C09 integration requires admitted execution |
| 3 | One project: prepare/show task, inspect/plan skills and agents, ordered instruction transport and context inspection, metadata-only checkpoint/resume inspection | Keep agents inert; no task correctness/authority/delivery promotion from imported records. Required receipts/negative/recovery tests before acceptance |
| Measurements | Record wall/CPU/Python-memory measurements now; native input/output/cache tokens only from an admitted observed client mapping | Source timings measured; native counters remain unavailable. Client telemetry/budget accounting remains a separate authorized package |

The target user flow is: inspect project → prepare task → select portable metadata →
plan context → read all required pages → inspect task/project evidence. A selected
agent is a role/skill declaration, not a spawned process. Mandatory instructions
are never shortened for a token budget. No model/provider call is required for
preparation. Keep state limited to metadata and existing admitted actions.

The maintained source example is [bp05_supplied_context.py](../../examples/bp05_supplied_context.py).
It uses owned fixture/schema files during trusted setup and synthetic supplied
instruction bytes thereafter. It is not a new installed CLI or qualified FILE reader.
Run it only as reviewed maintainer source with the preserved qualified interpreter:

```sh
"$QUALIFIED_PYTHON" -I -S -B examples/bp05_supplied_context.py
```

`QUALIFIED_PYTHON` denotes the already admitted absolute interpreter; setting a
variable does not qualify a different interpreter. The example returns a metadata
summary and verifies an in-memory transcript; it does not deliver pages to a native
client. Source observation, current authority, persisted state and native tokens
remain explicitly unavailable/unexecuted.

The API is `select_bundle(...)` followed by `prepare_context(...)`. Context preparation
revalidates supplied Task/AcceptancePlan, selected resource identities and initial
Instruction/manifest/Artifact bindings. Every record ID has one canonical body
across all inputs. Required instruction order is caller-declared and retained;
optional unselected instructions receive an explicit exclusion reason. No native
hierarchy completeness is inferred. Plan identity changes with task metadata and
input/context pins; matching identity is not live source/access freshness.

Isolation is a separate technical work item. Its diagnostic stage is closed BLOCKED;
no repeat without new evidence. Profile/launcher alternatives must preserve all
existing boundaries and undergo exact-policy review before activation. Existing
FS-P03-B, platform/distribution limits and all11 removal criteria remain unchanged.
The current scope does not start BP06 or enable publication/PR11 merge.

## Source adapter demonstration

Run the complete scenario or repeat the measurements, using the same interpreter:

```sh
"$QUALIFIED_PYTHON" -I -S -B examples/bp05_mvp_cli.py --demo
"$QUALIFIED_PYTHON" -I -S -B examples/bp05_mvp_cli.py --measure
```

This is a maintainer source harness, not a global command or installed product.
It invokes the existing CLI parser/dispatcher with an explicit `WorkflowHost` and
an in-memory input stream; it does not call runtime discovery or the installed
entrypoint. Trusted setup reads owned synthetic fixtures/schema documents. Subsequent
preparation requires no FILE, network, SQLite, subprocess or registry access.

`WorkflowHost(contracts, sources, project_id=..., monitor=...)` takes pinned
`SuppliedContracts`, a host-owned source-ID to immutable-bytes map, and the project
identity. Each command consumes one bounded, closed JSON packet (maximum1MiB):
`format_version`, `task`, `acceptance`, `subjects`, `catalog`, `requirements`,
`instructions`, `context_seed`, `context_id`. Requirements contain explicit skill
roots, an agent ID / `AUTO` / null, and declared action names. Selection matches
those declarations, minimizes the skill dependency closure and breaks ties by
stable agent ID. It is not natural-language reasoning, competence or a permission
grant. Agents stay inert; no action is executed from imported metadata.

The supported source commands are:

| Command arguments | Result |
| --- | --- |
| `task prepare --input - --criteria -` | Task and acceptance Artifact; both supplied in the same packet |
| `task show --id TASK_ID --input -`, `status task --input -` | Supplied task metadata, no persisted state |
| `context plan --input -`, `context show --id CONTEXT_ID --input -` | ContextPlan, delivery-plan Artifact, required Instructions and manifest Artifacts |
| `read page --instruction INSTRUCTION_ID --ordinal N --expected-plan MANIFEST_DIGEST --input -` | Frozen typed page and Source record; human output escapes control characters |
| `task handoff --adapter codex --expected-plan DELIVERY_PLAN_DIGEST --input -` | Temporary owned Artifact of the in-memory packet, no client launch or file export |

A context response's `application/vnd.arexon.delivery-plan+json` Artifact supplies
the handoff pin. Its digest/byte length cover canonical packet metadata excluding
its own `plan_digest` field. Each Instruction supplies its manifest `plan_digest`
and `page_count`; these support the next page requests without out-of-band getters.
`context show` also accepts `--expected-plan` for stale packet refusal. The source
adapter uses the frozen1.0 envelope; existing runtime2.0 and project3.0 routes remain.

A host can separately retrieve detached `client_metadata()` and call
`client_packet(expected_plan=..., current_scope=...)`. The packet yields lazy exact
page frames and can be verified incrementally using the existing TranscriptVerifier.
The final packet pin binds selected metadata, source manifests, exclusions and request
requirements. The core context preparation pin is retained separately. Matching pins
prove supplied-snapshot consistency, not live FILE/current access freshness. One
bounded ephemeral cache reuses the exact request and immutable source pool. Changed
input or a failed/cancelled request invalidates cached preparation and its gauge.

The scenario chooses2 of3 skills (including a dependency) and1 of2 agents,
prepares1 required instruction and verifies6 pages. Unselected instruction bytes are
absent from the host pool and their metadata/body is absent from the delivery packet.
All catalog metadata is validated for selection; the entire library's content is
never loaded. All provided mandatory instructions remain required in declared order.

The monitor records wall and process CPU nanoseconds, serialized context metadata
bytes, selected skills/agents, instruction/page counts and optional Python traced
allocation peaks. It caps observations at1000 and refuses further measured work with
INCOMPLETE rather than silently dropping samples. External tracing is preserved;
unavailable/busy memory measurements remain explicit. Traced timings include tracing
overhead and are separated from untraced benchmark samples. Memory is not RSS/native
heap. Native input/output/cache token counters remain null/UNAVAILABLE because no
admitted client mapping exists; no estimated tokens or token savings are claimed.
These are the owner-authorized measurement foundations, not BP07 budget accounting.

Integrity, supplied transcript completeness, current permissions, actual native
client delivery and evidence of instruction use remain separate. The source demo
qualifies only the first two in its stated scope. All11 foundation limitations,
the separate blocked isolation/runtime intake tasks and the87 original capabilities
are preserved. No new module is added to the C09 installed allowlist by this slice.

## Selection, cache and scalability source slice

The supplied host now coalesces repeated instruction descriptors only when source ID,
instruction ID, manifest Artifact ID and page size agree. Mandatory flags combine
with OR; the first declaration keeps its position. Shared skill references to the
same Source load that source once. Conflicting aliases reject the request. Distinct
Source identities with equal verified content remain separate, with all manifests,
locators/revisions and scope records retained; `content_equivalence` makes equality
visible without erasing a higher-priority rule. No semantic-conflict inference or
native hierarchy completeness is claimed.

`replace_sources({...})` is an explicit trusted host API for refreshing supplied
immutable byte snapshots. Invalid replacements leave the old pool intact. A changed
pool invalidates current cached preparation; source metadata must then match new
bytes before rebuilding. Unchanged bytes can reuse the cache. Request identity covers
all supplied source/revision, task, policy/config/bundle/client/permission/session
inputs; a changed request invalidates it. Retained old packet objects remain historical
immutable snapshots, not current eligibility or revocable native grants.

Two more source adapter commands consume the same closed packet:
`skills validate --input -` validates complete catalog metadata; `agents plan
--input -` returns the declared selected agent, transitive skills and resource-owner
pins. Both validate task metadata but need no instruction bytes. Neither activates,
installs or launches anything. Provenance/rights/source observation remain unexecuted.
They extend BP05 UCF-001/012, not BP06 review/config workflows.

Context views, skill validation and agent planning support `--limit N` (1..128,
default100) and `--cursor TOKEN`. Read every `next_cursor` continuation to obtain the
complete record set. Cursor identity binds operation, complete request/plan, source
pool generation and page limit; changed inputs/limits/routes reject it. Stable
plan Artifact identities support continuation. Record and1MiB envelope limits remain;
a successful page validates that page only, not overall completeness. Instructions
and manifest Artifacts are never silently dropped to fit a page.

The shared monitor adds request outcomes (including pre-decode rejection), failed
instrumented measurements, cache hit/miss and invalidation reasons. Selection gauges
include available/selected skills and agents, request/unique instruction counts,
canonical input metadata size, output metadata size and verified selected content
size. Available content bytes are declarations (`DECLARED_NOT_OBSERVED`), not proof
that all library bodies were opened. Selected content includes delivered Task data;
do not divide it by an instruction-only population without checking scope. Python
traced current allocations and peak allocations are distinct; neither is native RSS.
Native token counters still remain null/UNAVAILABLE.

Run the deterministic scalability benchmark with the preserved interpreter:

```sh
"$QUALIFIED_PYTHON" -I -S -B examples/bp05_scalability.py > scalability.jsonl
```

It emits a header, one raw scenario for each of10/50/100/300/500 skills and a final
completion event. A missing completion event means the run is incomplete. Each mode
uses the same C08 preparation path: every skill selected, task-selected dependency
closure, or that same selective request on an already primed host. Every metadata
page is collected; Instruction/manifest Artifact references, digests and lengths
are checked before the independently specified selected-ID/source oracle and full
supplied transcript verification. Missing required content prevents PASS.

Three untraced trials per mode measure complete preparation, including all metadata
pages; schema/fixture setup and subsequent transcript verification are excluded.
Separate traced trials measure allocations. Cached timings exclude priming, which
has its own traced cost and observation of retained cache plus collected output. The synthetic source pool
is already in RAM in every mode; measurements exclude its pre-existing bytes.
Results qualify preparation/transport size and incremental algorithm allocations,
not avoided filesystem reads, total process memory, semantic task quality, native
integration or token savings. See [the results](../reports/bp05-authoring-05.md).

## Task-guided public-text selection (source only)

Packet version2.0 supports either explicit multiple inert agents or an English
task intent. The legacy1.0 packet remains supported. Explicit requirements are
`format_version`, `skill_ids`, `agent_ids`, `actions`, `agent_sources`; intent
requirements are `format_version`, `intent`, `agent_sources`, and optional
`applicability`. `agent_sources` binds each selected Agent to its guidance Source
IDs; every selected body needs an instruction descriptor and verified supplied
bytes. Bindings are host declarations, not upstream native dependency discovery.

An intent has version1.0 and1..16 stages, each with a unique `stage_id`, English
`text`, `skill_limit` (1..8) and `agent_limit` (0..4). Legacy applicability1.0 uses
lexical root ceilings before dependency closure. Applicability2.0 adds host-curated
`capabilities`: record ID, exact metadata digest, purpose `roles` and technology
`domains`. Positive clauses become separate purpose/domain obligations while the
caller stage ID remains. Local precedence cannot erase another clause's purpose.
Distinct framework stacks remain separate, including frameworks of one language;
a generic testing clause can inherit compatible positive framework scope.

In profile2, required purpose coverage precedes the optional skill-root budget.
Optional stage fields `required_skill_ids`, `required_agent_ids` and
`required_source_ids` take priority; known project scope, full dependency closure,
disabled prerequisites and body/descriptor validation still apply. Limits of32
roots/agents per stage and64 positive clauses fail with INCOMPLETE instead of
silently discarding requirements. These declarations never admit native access.
Distinct procedures are retained despite shared vocabulary; exact Source dedup
happens later. All selected/mandatory instruction bodies remain intact.

Ranking uses bounded English rules and metadata, not a general semantic model.
At most two near-ranked candidates per purpose/domain expand an uncertain context;
additional ambiguity remains visible. `selection_status`, `unresolved_facets` and
detailed recommendation coverage distinguish recognized purposes from uncertainty.
Evidence labels are uncalibrated; `calibrated_probability` is null. Explicit agents
and lexical agent recommendations remain inert, with no observed competence claim.

Optional applicability rules bind record IDs and exact metadata digests to groups
of query cues. Every group must match. These are explicit host-curated advisory
preferences, sometimes narrower than an upstream description, not new permissions
or assertions that an upstream skill is exclusively applicable there. Explicit
selection does not use this advisory filter. A changed catalog/profile rebuilds
the index. Changed intent can reuse the same validated index; the prepared-context
cache still requires the complete identical request and source generation.
Its identity also binds actual classifier/helper code and normalization policy,
independently of source paths/line numbers. Mechanism changes invalidate the current
prepared-context/index eligibility. Current host getters refuse stale snapshots;
separately retained immutable packet objects remain historical data.

`context recommend --input -` returns selected typed metadata without reading
instruction bodies. `context plan/show` prepares and verifies supplied bodies,
with per-stage selected roots, closure, agent and Source identities in
`selection.stage_selection`. `recommendation_metadata()` returns a detached
recommendation with catalog/profile/intent pins and scores. Neither route launches
agents, activates skills or admits native execution. The C09 installed allowlist
is unchanged; these routes require the explicit reviewed source host.
Client metadata contains a selected display projection, not a runnable request:
full original request/requirements/applicability digests, complete intent and
explicit requirements, selected Agent→Source bindings and stage traces. Unselected
library advisory entries need not travel with every context. Changing them still
changes request/plan/cache identity. This projection removes no instruction body,
required typed reference or selected resource-owner pin.

Profile2.1 additionally accepts bounded `index_text` (up to4096 characters) and
`primary_roles` in a capability entry. The optional benchmark adapter derives
index prose from each verified original front-matter description. Existing C01
Agent role256/Skill description1024 limits remain; full bodies remain instruction
pages. Profile2.0 rejects these newer keys instead of silently adopting them.
No model/tool/automatic-activation field becomes trusted authority.

With annotated Agents, clause/domain obligations use bounded greedy coverage.
One declared adviser may cover several compatible purposes; separate purposes
and stacks remain represented. Eligible primary specialists protect explicit
security, performance, architecture, planning and documentation purposes from
incidental broad-role coverage. This is host-curated advisory metadata, not proof
of competence. The optional agent budget may expand to preserve obligations;
agent_limit0 disables inferred advisers while explicit required IDs still apply.
Unknown/unmapped purposes use at most two near-ranked fallback candidates and
remain REVIEW_REQUIRED. Agent uncertainty appears in current recommendation and
context traces. Local source tests and an exact frozen code pin do not qualify
natural-language selection accuracy; use independently authored evaluations.

The monitor adds index hit/miss and bounded reference-comparison quality samples.
`record_quality(case_id, observed, gold, source_bytes=...)` compares typed IDs with
frozen required alternative groups and allowed IDs. It counts missing groups,
wrong skill/agent choices and unnecessary Source bytes. Gold is evaluation input,
never candidate routing input. A group can represent alternatives; missing Skill
and its Source are separate counted groups, not two distinct missed tasks. These
measurements do not prove downstream task correctness or actual token usage.
Before matching, projected required alternative clauses are deduplicated and
strict supersets of another clause are removed: satisfying the smaller clause
already satisfies the larger one. Bounded maximum one-to-one ID/group matching
then measures canonical required-group recall. Allowed-ID precision and its mixed
harmonic F1 are explicitly separate from strict required-only group scores; they
do not share a conventional binary confusion matrix. Empty cases retain zero
counts rather than adding artificial positives to micro totals. An unallowed
actual task-union Source disqualifies all stages of that request, including a
Source absent from stage traces. Complete measurement output is not quality PASS.

The [public corpus manifest](../../examples/selection-quality/corpus.json) pins
66 skills and17 agents from ECC and Superpowers; original bodies are not shipped
here. Obtain only ELIGIBLE text paths and the two LICENSE files at the exact
repository revisions using an authorized read-only client, preserving
`CORPUS_DIR/origin/path`. No clone, installer, hook or agent execution is needed.
The trusted benchmark setup verifies each SHA256, Git blob identity and byte
length. It extracts only inert front-matter fields; model/tools/hooks metadata
cannot grant authority. Index summaries obey the existing1024/256-character record
limits; the complete original bodies are preserved in supplied instruction pages.
Quarantined attributed files are excluded. [MIT notices](../legal/bp05-benchmark-notices.md)
are also included in the mandatory benchmark boundary Source.

```sh
"$QUALIFIED_PYTHON" -I -S -B examples/bp05_selection_quality.py --corpus "$CORPUS_DIR" --benchmark
```

The finite [18-case/24-stage oracle](../../examples/selection-quality/tasks.json)
was frozen before matcher execution. Both development and paraphrase texts were
visible to the author; scope hints were refined on diagnostics. This is an
in-sample benchmark, not blinded generalization. Independent graph traversal,
per-stage decisions and **all actual task-union delivered Sources** are checked.
Full loading has no omissions but loads irrelevant guidance. Cache must preserve
the exact selection, including any mistakes. Output completion is separate from
selection quality PASS. [Historical lexical results](../reports/bp05-authoring-06.md)
and [current implementation and independent results](../reports/bp05-authoring-07.md)
are retained separately. The current finite English intent/domain rules improve
the known regression but fail the unseen quality targets. `REVIEW_REQUIRED` and
confidence scores are advisory and uncalibrated; they do not prove that all
semantic requirements were recognized. Explicit required IDs and selected-root
closure protect declared requirements, not unknown omitted roots. Do not rely on
automatic selection alone as a completeness gate for production tasks.
