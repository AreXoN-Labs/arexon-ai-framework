# Skill, agent and extension architecture

C04 handles a metadata-first package system, not a mandatory monolithic library.
All [21 accepted families](package-allocation.csv) keep their source status,
identity and admission requirements. Their 577 topics remain source inspirations,
not approved copied prompts or 577 new core capabilities. The same package contract
supports software, languages, web/mobile, data, AI/ML, security, operations/cloud,
databases, research/docs, UI/UX, testing/review, projects/business and optional
creative/regulated domains (ADRs 003/011/016/018).

## Manifest and compatibility

A future manifest identifies namespace/name/version, description/task metadata,
content/resources/digests, license/provenance/notices, compatible core/adapter
contracts, dependencies/conflicts and required action/resource capabilities. It
explicitly distinguishes guidance, role, recipe, configuration, executable hook,
model/tool adapter and data. A skill name, persona, alias or syntax-valid manifest
is not task quality, authorization or a product capability.

Version resolution produces a minimal pinned plan with conflicts, platform/tool
prerequisites, grant differences and rights uncertainty. Unsupported versions,
path escapes, cycles, unknown mandatory fields and undeclared executable resources
fail intake. No dependency is fetched/installed/activated merely because metadata
mentions it. Exact artifact identity and provenance are separate from publisher
claims. Public/private registries are optional indexes, never trust authorities.

## Lifecycle and isolation

Discover → inspect → plan → rights/trust review → owned install → explicit activation
→ task qualification → planned update/remove. These are separate transitions.
C09 supplies generic owned-file receipts and rollback; C02 supplies admission;
C03 controls context loading and conflicts; C05 executes later qualified resources;
C07 evaluates metadata versus actual package task quality. A downloaded script is
not imported or evaluated during discovery/installation. Untrusted executable
extensions always require a separate qualified worker/OS backend; unavailable
containment blocks execution. A private/user-created extension receives the same
technical boundary as public content, not automatic trust.

Installation and uninstall preserve unrelated user files, track exact owned paths,
reject symlink/reparse/archive escapes, and do not change global client settings or
start hooks/observers. Updates bind approval to immutable old/new manifests and
grant differences; changed dependencies invalidate previous trust and task evidence.
Uninstall disables owned activation and removes only owned content after drift
checks; retention/data deletion is a separately scoped decision, not a silent purge.

## Demand-driven context

Index small descriptions and compatibility first. Select a task-sized shortlist,
resolve exact byte duplication versus semantic conflict, retain source hierarchy
and only then acquire selected bodies/resources. Agent role loading and agent
process creation are distinct. All 21 families can extend the contract without
requiring the initial user to load/install them. Original safe MVP recipes can
exercise metadata/selection without delivering an automatic installer or copying
any ECC prompt. Specialized task fixtures and independent quality/rights checks
remain prerequisites before claiming a useful package.
