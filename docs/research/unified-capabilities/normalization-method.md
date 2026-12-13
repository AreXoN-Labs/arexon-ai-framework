# Normalization method and entity boundaries

## Frozen inputs and units

[Input manifest](input-manifest.json) fixes every accepted file's Git blob, SHA-256,
size and repository revision. The base is the merged accepted Stage 02 tree; it
contains the retained Stage 00/01 reports, full ECC ledgers, all Stage 02 profiles,
analysis, source/evidence/license/dependency registers, original research tools
and public governance/requirements. Historical pending-stage statements and the
old five-category plan are source history, superseded in authorization only by
the owner's explicit current acceptance/instruction. Research, technical and
license limitations are not superseded.

| Unit | Records |
| --- | ---: |
| Logical CSV records | 9982 |
| Markdown sections | 655 |
| JSON object members | 43 |
| JSON array records | 88 |
| Individual planned-table rows | 79 |
| Supporting files | 18 |
| Total | 10865 |

CSV records are parsed logically, including quoted multiline fields: record/N is
not a physical line number. JSON pointers identify complete top-level members or
array records, retaining nested declarations through the immutable value/digest.
Markdown sections have line spans; selected planning tables additionally preserve
individual rows. These intentionally overlapping evidence layers are **source
accounting units**, not unique works or feature counts. Binary/support file identity
is not semantic qualification. Source IDs include input namespace plus locator;
ECC CAP-* and Stage 02 CAP-* never share an implicit namespace.

`source_inputs.py` independently reconstructs this universe from immutable Git
objects. It does not import/run source code, activate instructions or inspect an
installed/private adaptation. Changes to current README/reports do not change the
frozen base; their later acceptance annotations are new Stage 03 output.

## Separate the entities

[Normalization ontology](normalization-ontology.json) distinguishes proposed product
requirements, implementation components, skills, agents, hooks, commands, workflows,
integrations, adapters, configuration, aliases, dependencies, internal mechanisms,
research concepts and supporting documentation/evidence/assets. A Python helper,
a command verb or an agent persona is not automatically a separate product behavior.

The 1644-entry ECC ledger mixes artifacts, dispatch/selectors, configurations and
gaps. The new requirements are deliberately broader behavior contracts with
specific acceptance boundaries. Original names/paths/versions/decisions remain
traceable; no arbitrary subtraction of ledger totals is called deduplication.

## Many-to-many, typed relations

Each source record is mapped to zero or more target requirements or has a specific
nonproduct/exclusion rationale. [Mapping edges](mapping-edges.csv) distinguish:
source-component partial overlap, documented/procedural behavior, normative/config
support, task subjects awaiting evaluation, rights/dependency constraints,
dispatch entry points, aliases, identity, test/evidence support, proposed gaps and
challenged mechanisms. One record can serve several roles through different edges.

Only selectively admitted implementation-component observations can enter
`available_implementations`; D, S and T sources have separate fields. A package
subject to UCF-050 quality evaluation does not implement that evaluator. A deletion
script does not implement reversible artifact transactions. A dry-run snapshot
wrapper does not establish OS confinement. Source components listed for overlap
still do not implement or qualify the complete stronger target contract.

The [implementation admission register](implementation-source-admission.csv)
records the exact approved research associations. It is not permission to reuse
code and not a universal semantic validator. Authoring used explicit path/dispatch
crosswalks, accepted purpose fields and disclosed family/topic suggestions, then
independent semantic review. These associations remain PARTIAL; later design must
challenge them rather than treating complete row accounting as complete semantics.

## Deduplication and retained task meaning

[Byte-copy register](duplicate-content-register.csv): 268 extra byte-identical ECC
paths in 261 digest groups. [Alias register](alias-register.csv): 12 declared legacy
command shims. Their paths/source scopes remain visible; no file is deleted.
Identical content does not prove equal host activation or permission behavior.
Do not add these two numbers as if their scopes were necessarily disjoint, or
claim every semantic duplicate in the ecosystem was found.

The [577 specialist task topics](specialist-use-cases.csv) retain all canonical
293 skills, 68 agents, 94 commands and 122 rule-source artifacts, including guides.
Their declared purposes, resources/tools, rights and behavioral associations are
preserved. They do not become 577 core product functions or 577 approved prompts.
Proposed package routing uses task names and accepted purposes, permits multiple
domains and does not infer a domain from the carrier prefix `agents/`.

## Decisions and uncertainty

KEEP preserves useful behavior; IMPROVE strengthens its contract; REPLACE changes
the challenged mechanism; REMOVE excludes scope with attribution intact; ADD adds
an AreXoN requirement without claiming absolute upstream absence; INTEGRATE proposes
an optional qualified adapter; DEFER delays admission; RESEARCH requires more evidence.
None selects a final module, language, dependency, provider or copied code.

Availability, D/I/S/T, execution, host/OS scope, qualification, rights and decision
are separate axes. There is no best-status aggregation. No missing mapping becomes
ABSENT. Source-observed coding CLI or verification prose can only partially overlap
a universal task interface or enforced completion gate; the target delta is explicit.
