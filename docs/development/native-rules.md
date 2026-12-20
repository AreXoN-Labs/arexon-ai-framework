# Native task rules

The trusted local macOS profile uses the current host model for specialist choice
and deterministic policy for rule completeness. There is no ECC installation,
background service, extra model API or change to Codex/macOS permissions.
The original library contains150 rules and40 each of procedures, templates and
workflow guides, alongside360 skills,90 role guides and120 task commands.
These are content resources, not840 independently qualified product capabilities.

```bash
./arexon rules "Fix the SQL filter" --source src/queries.sql
./arexon prepare "Fix the SQL filter" --instruction guidance/task.md \
  --source src/queries.sql --guidance-license MIT --output .local/arexon/sql-job
```

`rules` returns a plan without importing guidance. `prepare` applies the admitted
policy automatically, preserves existing project mandatory guidance and explicit
host choices, preflights conflicts/source pins/dependencies/import/delivery limits,
then uses the existing non-overwriting import and FILE/page/context path. The
output directory must be new. Read every original instruction frame before work;
a prepared packet is not proof of client receipt, compliance or task success.
Historical candidates without the new profile retain their previous behavior;
requesting `rules` from them reports unavailable rather than importing host code.

Detection reads only known root markers (pyproject, package, Cargo, Go, Maven and
Docker manifests), approved dependency metadata and supplied `--source` path
names. `--technology` adds an explicit technology fact. No source project code or
package scripts execute. Lexical task cues are reproducible hints, not complete
semantic understanding. Unknown language/technology retains conditional mandatory
rules conservatively. SQL, HTML and shell input-boundary rules depend on language,
not whether a user says implement, fix, refactor, test or inspect.

- **MANDATORY:** every applicable rule, existing project mandatory entry and their
  complete transitive dependency closure survives model choice and context limits.
  An overflow returns INCOMPLETE instead of dropping a requirement.
- **RECOMMENDED:** `rules` proposes up to12 applicable roots for host-model review.
  `prepare` does not automatically promote these broad recommendations: it retains
  the current task model's actual explicit choices and their dependencies.
  The existing host model chooses through the lightweight native/project catalog;
  no extra model API is required.
- **OPTIONAL:** explicitly chosen guidance only. The API supports this level even
  though the initial150-rule policy has8 mandatory and142 recommended entries.

Conditions are AND across language, technology and intent dimensions; values
within one dimension are OR. Empty dimensions impose no condition. Unknown
language/technology is conservative only for mandatory selection. Intents use the
documented detector vocabulary, with bugfix/refactor implying code. Unsupported
intent tags are rejected; they cannot silently disable a mandatory rule.
The initial broad rule preview is not a semantic relevance verdict. In the actual
repository pilot, promoting it directly loaded unrelated Python guidance; final
preparation therefore uses model-selected recommendations plus mandatory closure.
Priorities order compatible guidance and never resolve declared contradictions by
silently dropping one side. The current native policy declares no fabricated
conflict edges; custom policy and tests exercise actual opposing pairs. An
already validated catalog keeps its dependency graph when policy adds no
edges. The new project binding still has to fit the encoded payload ceiling.
Any new edge retains the complete graph validation. Selected source bytes
are freshly checked in both cases.

Exact byte-identical skill/rule guidance is delivered once, with alias provenance,
mandatory status and the union of dependencies retained. Agent identities are not
merged. A contradictory dependency order after alias folding is reported as a
conflict. Semantic similarity alone never removes an instruction.

The64-entry process RAM decision cache binds policy/selector version, whole
catalog/source pins, exact task, detected facts and supplied manifest hashes,
choices and budgets. Every hit reads and validates selected source bytes again.
It is not a persistent cross-CLI cache. Existing context caching remains separate.
Source/policy edits require a fresh manager; drift against an existing pin rejects
the request. Modified imported native files are preserved and rejected for explicit
reconciliation, never silently overwritten or relabeled as original native text.

## Own user and project rules

Supply up to one USER and one PROJECT file explicitly with `--custom-rules`.
No global AGENTS, configuration, permissions or integrations are edited. Use a
unique ID and an original MIT instruction file under the project's guidance root:

```json
{
  "format_version": "1.0",
  "license_expression": "MIT",
  "source": "PROJECT",
  "rules": [{
    "id": "rule-project-error-contract",
    "path": "guidance/project-error-contract.md",
    "description": "Retain the project's documented error response contract.",
    "level": "MANDATORY",
    "priority": 800,
    "languages": ["python"],
    "technologies": [],
    "intents": ["api", "bugfix"],
    "requires": [],
    "conflicts": []
  }]
}
```

The user supplies the actual instruction body. A source/license label is a
self-declaration, not authentication or legal verification. Custom rules cannot
replace bundled IDs, remove an existing catalog dependency, grant permissions or
override higher-priority instructions. Their rule dependencies and conflicts must
resolve within the composed rule policy. The existing project catalog may retain
additional non-rule guidance dependencies.

The current local adapter bounds custom files to64 rules each/64 KiB, instruction
bodies to existing FILE ceilings, the composed context to64 entries/4 MiB and
native import/materialization to their existing32-change/262 KiB ceilings. These
are separate limits; a valid selection can be too large for a single owned import
and is then rejected before initialization/import. It is not silently truncated.

Performance observations distinguish selected/unique instruction bytes, cache
hits/misses, rejected operations and operation wall/CPU time. The existing monitor
can measure Python traced allocations when explicitly enabled; this is not RSS.
Actual token use remains unavailable until supplied through an admitted observed
client counter mapping. Context bytes and estimated token counts are never
reported as real token savings. A long-lived host must respect the existing
bounded monitor sample capacity; the local CLI creates a fresh manager per plan.

[Current package evidence](../reports/intelligent-rules.md) ·
[Previous654-resource candidate](../reports/native-library.md) ·
[Functional comparison](../reports/functional-comparison.html).
