# Independent Stage 04 architecture review

**PASS for bounded publication; overall architecture PARTIAL / PROPOSED.** A
separate AI reviewer worked read-only, independently of the author. This is not a
human GitHub approval, owner design acceptance, production qualification or legal
clearance. No external runtime, native client, malicious fixture, installation,
model call, hook or observer was executed by the review.

## Reviewed scope and identity

The reviewer read the full architecture draft, 18 ADRs, component/port/data/security/
context/evidence/recovery/lifecycle/compatibility/MVP/testing/benchmark documents,
public reports and root documentation changes. Independently verified all 179 frozen
public inputs, 88 preserved target contracts, 334 prerequisite allocations, additional
innovation/package/compatibility/owner-area scope and the 9 Foundation / 8 MVP order.
The architecture validator and **21 tests independently PASS**, with original tool
hashes matching validation-results.json. These check research data, not a working
runtime or security boundary.

Pre-closure-note artifact identity relative to accepted base
`d895ffa49f9241dfe69c4b35665703df87e4f204`:

- **70 changed/new public paths / 736,926 bytes**.
- Fingerprint `516a1909b3afc85f6aab35f937d1a7660c2afe9e42ca4ff0fa5b137a2042113a`.
- Algorithm: sort relative paths; concatenate each UTF-8 path, NUL and binary
  SHA-256 of raw content; SHA-256 the resulting concatenation.
- This scope precedes replacement of this pending review note with the faithful
  closure record. The enclosing commit and external PR verification snapshot
  identify the final artifact; a committed note cannot include its own commit SHA.
- Finite content/privacy and whitespace checks found no stated-pattern problem;
  final outgoing content/history review and exact-head CI remain separate evidence.

## Findings and design-level resolutions

All **two P2 and one P3** findings closed; no open bounded-publication blocker found.

| Finding | Resolution independently checked |
| --- | --- |
| P2: native client may start ambient executables outside its usual sandbox | C08/C02/C05 must inventory/fingerprint effective MCP/hook/plugin/skill executable and config identities, deny unknown paths, avoid automatic trust import and broad inherited environment, and require qualified outer containment of the entire local process tree. Native sandbox flags alone do not qualify launch. Synthetic ambient-child escape/trust/drift cases remain future NOT_RUN tests |
| P2: Python ambient imports/site hooks may run before application policy | C09 establishes admitted interpreter/stdlib/application roots before C02. Proposed isolated/no-site or equivalent bootstrap excludes cwd/Python-path/user-site/unadmitted .pth/sitecustomize behavior. Venv, ordinary console script and isolated mode alone are not blanket qualification. Unsafe developer invocations remain unsupported; future shadow-module/site-hook fixtures and exact runtime/loader checks required |
| P3: prerequisite owner column overstated runtime collaboration | Renamed to prerequisite_owner_components; it preserves only accepted prerequisite owners. Actual runtime collaborations are separate port owners/consumers and diagrams. A negative validator case now rejects a false prerequisite-owner allocation |

The native-launch issue is supported by [Codex non-interactive documentation](https://learn.chatgpt.com/docs/non-interactive-mode),
which is distinct from a native qualification result. Startup mechanics are grounded
in [CPython options](https://docs.python.org/3.14/using/cmdline.html) and
[site hooks](https://docs.python.org/3.14/library/site.html). No attack or launcher
implementation was executed to close these **design** findings.

Method review also challenged: logical components versus isolation; handoff versus
model delivery/effective host authority; SQLite versus file/service atomicity;
concurrent CLI writers and stale ownership; exact approved bytes after drift;
untrusted read-only config; privacy/deletion versus immutable evidence; wheel versus
beginner bundle; profiles preserving mandatory gates; comparable technology
alternatives; and accepted prerequisite graphs distinct from code imports.
Those boundaries are explicit in the final design and its qualification limits.

## Verdict and residual gates

The proposal is suitable for the owner's architecture acceptance decision and
subsequent separately authorized technical specification. Nine shared logical owners
avoid a module per named engine; initial offline scope does not quietly include
untrusted execution, full memory, automatic upgrades, GUI or complete package library.
No architecture or code reuse is owner-approved by this review alone.

Runtime/startup/isolation/durability/native support and benchmarks remain **NOT_RUN**.
Rights, semantic/feasibility/resource qualification remain **PARTIAL**. ECC isolation
BLOCKED and the separate observed upstream SLSA failure remain unchanged. Actual
native bootstrap/worker tests, exact artifacts, detailed normative schemas and
resource thresholds remain future gates. Structural/method review and finite scans
cannot guarantee security, complete semantic correctness or token savings.

Any substantive later change requires renewed review. Leave the Stage 04 PR unmerged
for owner acceptance; stop before Stage 05 and production implementation.
