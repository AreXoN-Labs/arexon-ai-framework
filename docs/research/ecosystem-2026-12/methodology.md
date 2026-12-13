# Research methodology

Status: **PARTIAL** for comprehensive ecosystem qualification; **PASS** for the
integrity of the explicitly selected static corpus.

## Question and sampling frame

Identify design patterns and capabilities useful to a free, independent,
general-purpose open-source framework, across coding hosts, orchestration SDKs,
knowledge/memory tools, standards, security primitives and evaluation systems.
These are complementary layers, not a homogeneous list of direct ECC competitors.
Trading, one programming language and one AI host do not define the scope.

Start with the owner's named candidates. Resolve canonical public repositories
with authenticated GitHub metadata, inspect current README/license/manifests, then
follow current-source links where the canonical tree is now a landing page or UI.
Add narrowly justified gaps: local serving (Ollama), workflow skills (Superpowers),
OS isolation (Bubblewrap), native Codex and client/agent protocols ACP/A2A. The
independent method review identified native Codex and protocol asymmetry. Their
inclusion is recorded in the review, not hidden as an original exhaustive search.
OpenAI Plugins, more RAG/agent platforms and other protocol SDKs remain deferred;
absence from this sample is not a negative assessment.

## Depth tiers

| Tier | Projects | Selection/depth | What it does not prove |
| --- | --- | --- | --- |
| A | 9 | Major coding hosts/platforms and orchestration SDKs: selected architecture, permission, context, session/recovery and test-source cross-sections | Exhaustive file audit, OS behavior, all providers or production safety |
| B | 29 | Specialist tools, standards, current/historical named candidates and license/security boundary examples | Equal depth to A, complete SDK/plugin ecosystem or runtime support |
| C | 3 | Smolagents, Deep Agents and Phoenix: supplemental source screening | Experimental status, inferiority or complete implementation qualification |

Tier C expresses research priority/depth, not a claim that those projects are
experimental or abandoned. Metadata-only discovery never counts as source analysis.
Daytona's current public landing source and Claude Code's restricted ecosystem
are documented-source assessments; their shipped engines are not source-audited.
Standards are analyzed as normative contracts, not as executing frameworks.

## Revision and evidence policy

Each physical repository has exactly one default-branch HEAD snapshot with full
40-character SHA, tree ID, read time, canonical URL and branch in
[source provenance](source-provenance.json). Latest GitHub release metadata is a
separate observation, not the version of that HEAD. Manifest versions may be
nightly, dynamic, per-package or development placeholders. For example Gemini's
selected nightly manifest differs from latest-release metadata. A companion gets
its own pin; no facts are transplanted across the two sources. Live official docs
in profiles are navigation entries; unversioned page content is not implementation
proof. README license badges/API classification do not override license files.

Evidence levels: **D** documented/procedural; **I** selected implementation;
**S** normative schema/specification; **T** unexecuted test source. These levels
are not a hierarchy that automatically ends in runtime PASS. All mapped runtime
qualification is PARTIAL and all external test execution is NOT_RUN. No numerical
ranking is assigned without comparable executed evidence.

## Acquisition and analysis

Public Git tree/blob APIs were used for selective, read-only acquisition instead
of 43 full clones: some monorepos have tens of thousands of paths, while only a
bounded source slice is needed for this layer. No GitHub contents-endpoint mirror,
package installation or source execution was used. Full tree responses were
checked for truncation (none). Every selected file was verified using the Git
blob object hash and byte size and additionally recorded with SHA-256.

Source selection began with root documentation, manifests and licenses. Regex
family searches initially capped matches at three; exact named implementation,
security, license, test and adapter paths were then added where that sampling
missed a relevant entry point. This is deliberate sampling, not full family
coverage. Semantic review focused on cited symbols/sections and selected call
boundaries. Files acquired/hashed are not files exhaustively audited. Full tree
path enumeration is only structural accounting. Test files and CI YAML indicate
test availability/configuration, not passing execution or measured coverage.

Original research tooling parsed metadata and generated registers without
importing external code. Retrieved AGENTS/SKILL documents were research data,
never task instructions. All corpus material stayed outside the framework tree;
only original prose, metadata and source locators are published.

## Capability deduplication and assessment

A capability ID describes an observable behavior or contract, not a command alias,
package, provider or implementation variant. The catalog defines boundaries;
115 mappings instantiate 50 concepts across projects. Related concepts remain
separate where acceptance tests differ: permission policy versus OS confinement,
conversation history versus semantic memory, checkpoint versus durable-engine
replay, tool input schema versus structured model output, and MCP versus ACP/A2A.
A procedural or normative capability is marked D/S and is never presented as a
machine-enforced runtime feature. Counts are research taxonomy counts, not
implemented AreXoN features or claimed ECC parity.

Each project profile addresses architecture/languages, maintenance, extensions,
permissions/security, context, memory, agents, installation/updates/requirements,
dependencies, testing/benchmarks, license/use boundaries, limits and possible
usefulness. Missing verification is stated, not filled from marketing. Quality is
assessed through concrete design implications rather than unsupported numeric scores.

## Completion and gates

Independent review checks selection, pins, claim locators, license scope,
implementation/documentation separation, and publication privacy. Repository CI
and outgoing content/history scans qualify publication only. Runtime security,
installation/platform tests, full transitive license review and comparable
benchmarks require a later isolated qualification plan. Stage 02 remains PARTIAL
with a concrete backlog even when publication checks pass.
