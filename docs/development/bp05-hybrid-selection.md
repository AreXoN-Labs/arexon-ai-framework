# Cooperative model selection prototype

Status: supplied-source prototype. Native/installed client integration remains
NOT_RUN; semantic quality requires a separate actual-model benchmark. The existing
rule selector is retained unchanged as a comparator.

## Choice of mechanism

| Variant | Useful properties | Limits and cost |
| --- | --- | --- |
| Deterministic rules | Repeatable, offline, cheap metadata matching; existing code and cache | Finite English taxonomy missed required roots in unseen authoring07 tests; graph integrity cannot fix an omitted semantic root |
| AI only | Existing task model can interpret compound intent and choose explicit IDs from descriptions | Model output can omit requirements, dependencies or mandatory guidance; it cannot grant permissions or authenticate its own execution; catalog/proposal reasoning still consumes context |
| Hybrid — recommended prototype | Existing model proposes requirements/candidates; deterministic code preserves host requirements, resolves declared dependencies, bounds actions and prepares exact original pages | Semantic completeness remains fallible; live rights, native delivery/application and provider accounting require separate qualified adapters |

Use the model already handling the task through a cooperative data exchange. No
SDK, API key, embedding index, second model, server, hook or mandatory external
provider is added. A host exposes discovery metadata, receives structured model
choices, and invokes the source facade. The current conversation can exercise this
exchange without launching another native client. This is not qualification of an
automatic installed Codex integration, a clean inference context or free inference.
Framework provider requests are zero; actual host inference calls/tokens/cost stay
UNAVAILABLE unless independently observed. A JSON assertion of model execution or
zero usage is not evidence.

## Existing mechanisms reused

- [Codex skill discovery](https://learn.chatgpt.com/docs/customization/overview#skills)
  and the [Agent Skills format](https://agentskills.io/home) use metadata discovery
  before full instructions. Reuse that interaction pattern without modifying the
  host's global skills/configuration. Description quality still affects selection.
- [Pinned ECC context compiler](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/context-profiles.js#L73)
  has digest-bound read-only proposals and discovery accounting. Its own limits say
  automatic task routing is unimplemented and native/whole-scope tokens are unknown.
  Its bytes/4 estimate is not adopted as real usage.
- [Pinned Superpowers discovery procedure](https://github.com/obra/superpowers/blob/2ce8aa15d05bd57213e6f746f953aafb7ded7a8b/skills/using-superpowers/SKILL.md)
  asks the host model to identify relevant procedures, prioritizing process guidance.
  That is procedural routing, not a deterministic completeness or permission gate.
- [Aider's repository map](https://aider.chat/docs/repomap.html) supplies compact
  structural metadata and allows requesting more detail. Reuse staged disclosure,
  without adding its parser/model dependencies or claiming measured upstream parity.
- Compose existing AreXoN C04 validated bundle closure, C05 task validation and C03
  original-page manifests/transcript checks through the C08 source facade. C01 record
  schemas and the C09 installed allowlist are unchanged. No upstream code or prompt
  is copied into the implementation; existing benchmark text/notices retain their
  independent licensing and quarantined-file exclusions.

## Staged flow and trust boundary

1. Construct `arexon.cli.semantic.SelectionSession` from the existing explicit2.0
   task packet and declared stages. Its owned snapshot pins task/catalog/policy,
   optional digest-bound descriptions and actual selector implementation identity.
2. Read every `catalog_page`, following `next_offset` with `expected_snapshot`.
   Entries contain IDs, names, descriptions, declared prerequisites/actions. No
   instruction body is loaded; a digest alone does not prove the model read it.
3. The task model supplies a closed proposal: snapshot, revision, prior proposal
   digest and every stage. Each declared requirement has an ID, exact task excerpt,
   candidate skill/agent IDs, reason, state and uncalibrated confidence. These are
   fallible declarations, not a complete independently established requirements set.
4. `propose()` preserves explicit host skill/agent/action requirements, validates
   all IDs and declared action coverage, and computes full transitive dependencies.
   Unknown, disabled, cyclic, stale, malformed or disallowed inputs reject. Matching
   actions to a host allowlist is not a live permission grant: authority remains
   `NOT_ADMITTED`; nothing is launched or executed.
5. `prepare()` uses existing C08 `context plan`/metadata pagination and the immutable
   supplied byte pool. Selected and mandatory instruction bodies remain complete;
   original manifests/pages and typed references remain available for validation.
   No FILE, SQLite, installed CLI or real client qualification follows from this.
6. During work, a new revision may add requirements/candidates with a correct parent
   digest. Up to eight additive rounds preserve prior requirement identities,
   excerpts and selections. Removing/replacing a selection needs a new explicitly
   scoped session rather than pretending already emitted context was erased.
7. LOW confidence or UNRESOLVED requirements return `REVIEW_REQUIRED` and block task
   preparation. Refine using discovery metadata, obtain task clarification, or stop.
   No silent paid-provider fallback or truncation of required instructions occurs.

Current access invalidates after rejected proposals, changed implementation or
failed preparation. Same-snapshot preparation may reuse the existing source host's
cache; source changes still use its drift/invalidation checks. Retained old previews
are historical immutable objects, not current eligibility. No native model cache
or active instruction retention is inferred.

## Optional agents and decision reuse

Set `agent_policy='NEED_BASED'` for the current prototype. The default `LEGACY`
profile preserves the previous comparator. Every optional proposed actor needs a
stage-local `agent_needs` assessment: USE, OMIT or UNRESOLVED. USE must identify
SPECIALIST, INDEPENDENT_REVIEW or COORDINATION need, an exact task excerpt, an exact
specialty excerpt from its discovery description, an expected output and why that
output adds value beyond the selected skills. OMIT needs an explicit reason;
UNRESOLVED or LOW confidence blocks preparation. These are model assertions,
checked structurally but not proved semantically. No actor is started.

Choose skills completely before deciding whether a separate actor is useful.
Preparing assignments does not by itself require executing every specialist role;
a procedure or document type alone does not establish a specialist contribution.
Host-mandatory agents survive OMIT. The complete transitive skill closure of every
proposed actor survives withholding, so removing its optional body cannot suppress
skills to improve agent metrics. A USE actor cannot be withdrawn in an additive
revision; replacement needs a new scoped session.

`catalog_page(view='INDEX')` exposes IDs, names, prerequisites/actions and at most
160 characters of description with explicit `description_complete`. Request full
descriptions using snapshot-bound `catalog_details(record_ids, expected_snapshot=...)`
(at most32 per call), or use FULL pages. A shortened index is not evidence that the
model saw the whole description. The independent quality cohort uses FULL input;
INDEX quality is not thereby qualified. Small catalogs can be larger in INDEX
because completeness flags add overhead.

`arexon.cli.decisions.DecisionCache` holds at most32 decisions/1MiB of serialized
decision data by default (not a1MiB bound on Python resident memory),
with bounded configurable limits. Set a nonempty `decision_scope` identifying the
host's client/model/reasoning/context epoch before caching. This label is not an
authenticated provider identity; change it when host context changes. Only ready
first-round proposals are stored, with owned copies and integrity checks. Replay
into a fresh matching session; an already-proposed session uses its preparation
cache instead of replaying revision1. Reuse
requires identical task, stages, catalog/source digests, host policy, mandatory
requirements, scope and implementation identity, and calls `propose()` again.
Changed snapshots miss; corruption rejects and evicts. Revisions and uncertainty
are not cached. Hits contain no prepared host, permission or delivery assertion.

Decision reuse avoids repeating the host's decision exchange on an identical
snapshot; C08 preparation caching remains separate. It does not avoid validation
or prove a reduction in provider tokens. No additional model/API call is required.
Run the explicitly synthetic `examples/bp05_agent_selection.py` for both caches.
The separate [real-client comparison](client-comparison.md) remains PREPARED/NOT_RUN.

## Acceptance is separate from closure

The current opt-in `SCOPE_BASED` profile separates instruction coverage from
engagement candidates. Keep the existing `agent_needs` assessments, and add two
closed stage lists:

- `required_guidance`: `{agent_id, evidence, specialty, expected_output, reason}`.
  Evidence is an exact stage-query excerpt and specialty an exact full Agent
  description excerpt. The agent must be a declared candidate with a nonempty
  instruction-Source binding. Its role metadata/body remains selected even when
  engagement is OMIT. Preparing a future review contract can require reviewer
  guidance without starting a reviewer. `guidance_only_agent_ids` and
  `engagement_candidate_agent_ids` expose this distinction; neither grants or
  executes anything. Required guidance cannot disappear in additive revisions.
- `skill_needs`: `{skill_id, decision, evidence, specialty, reason, confidence}`
  for every optional proposed Skill. USE requires an exact description excerpt
  supporting the actual task operation/domain. OMIT needs a scope or redundancy
  reason; UNRESOLVED/LOW stops preparation. A prose-shaped result alone does not
  require a long-form writing procedure. This applies to every Skill/category,
  without task-specific rules or blacklists.

Host requirements and dependencies override optional omissions. Every proposed
actor's Skill closure is preserved, including an actor with engagement OMIT.
Already USE-selected direct Skills cannot be withdrawn additively. Model claims
remain fallible; the graph/manifest boundary does not prove semantic completeness.
LEGACY and NEED_BASED remain comparison profiles. Profile/code identity changes
invalidate previous decision-cache snapshots; replay uses a fresh matching session.

`tools/check_selection_acceptance.py` reads bounded count JSON on stdin and emits
complete diagnostics: exit0 PASS,1 FAIL,2 BLOCKED for invalid/incomplete input.
The supplied-count hybrid profile requires at least95% exact stages, all required
Skill/Agent/Source groups, host-mandatory/selected dependency retention, identity
and both cache checks. A host-mandatory success cannot replace all semantically
required bodies. The independently reviewed reference and raw reconciliation are
external prerequisites; the tool cannot authenticate supplied counts or qualify
native/performance/provider behavior. Missing or string N/A counters cannot pass.
Zero required Agent groups is explicitly allowed only when the supplied reference
requires none; this profile requires a nonempty Skill/instruction cohort.

## Run and measure

Run the existing qualified Python with `-I -S -B examples/bp05_semantic.py`.
This runnable example uses an explicitly labeled **synthetic proposal, model
selection NOT_RUN**. It demonstrates closure, selective bodies, typed source CLI
composition and full transcripts. It cannot certify semantic selection quality.

The independent actual-session benchmark must freeze new tasks/gold, code,
catalog and protocol before exposing only tasks/catalog to the model. Freeze the
first choices before outcomes; retain complete proposed/resolved IDs, reference
records and original-body/page hashes. Compare unchanged rules, raw actual model
choices without silently added dependencies, and those same choices with hybrid
closure. All planned cases remain in quality denominators, including rejections.

Require100% required-skill group recall, at least95% exact stages with the shared
task-union Source guard, and no lost mandatory guidance. Size is secondary. Report
catalog + complete request + proposal + delivery overhead, all observed attempts,
model decision wall interval, preparation/cache timing and Python allocations with
their scope. Host system prompt, inference calls, actual tokens and money remain
UNAVAILABLE when no provider counters exist. Byte reduction is not token saving.
