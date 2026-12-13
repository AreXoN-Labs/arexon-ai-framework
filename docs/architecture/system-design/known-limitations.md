# Known limitations and unresolved decisions

Overall architecture qualification: **PARTIAL**. The design is proposed; owner
approval, production implementation and runtime/platform/benchmark qualification
are **NOT_RUN**. No prior qualification is promoted without new actual evidence.

| Limit / open work | Consequence and next gate |
| --- | --- |
| Exact software artifacts | CPython 3.14 family and SQLite/packaging choice are proposals, not verified pins. Select patch/build/options/notices and lock dependencies during later admitted specification/implementation work |
| Trusted startup | Proposed isolated/no-site launcher/import roots must be qualified before project reads; wheel, venv and ordinary dev invocation do not establish this boundary |
| Beginner distribution | Wheel does not remove a Python prerequisite. Bundled runtime, signatures/bootstrap, OS trust prompts and lifecycle need separate clean-machine/rights tests; Go remains a fallback |
| Native OS confinement | No general untrusted execution backend is selected/qualified. MVP deliberately excludes that surface; future native backends cannot fall back to unrestricted execution |
| Native clients | Codex handoff is not model delivery/effective-session/control attestation. All 69 native cells remain NOT_RUN; unknown fields block their respective claims |
| Source semantics and ecosystem depth | Accepted ECC/41-project PARTIAL sampling/semantic/closed-successor limits remain; full ledger allocation does not prove complete semantic parity |
| Effective instruction discovery | Current default-scope source acquisition does not attest every native override or model understanding/application; those axes stay separate |
| Durable state | SQLite/file publication and crash/fence/reconciliation model is untested. Power-loss/filesystem/network/cloud-sync behavior cannot be inferred from code/API names |
| Concurrency and scale | Per-project local single-writer transactions and bounded work are initial choices; no distributed tenancy, multi-device guarantees or measured throughput |
| Token/resource efficiency | All profile/cache/reader savings, RSS/startup/latency and cost effects are hypotheses; unknown provider counters/prices prevent hard measured/cost claims |
| Security and privacy | Logical boundaries are not a sandbox; finite detection, same-user/root/OS compromise, external host actions, retained backups and external copies limit guarantees |
| Rights and supply chain | Exact dependencies/artifacts/notices/weights/data/services and contribution consent remain unresolved. No competitor code/prompt/test copying; reuse NOT_APPROVED and unresolved redistribution BLOCKED |
| Historical ECC evidence | Candidate isolation admission remains BLOCKED; the separate observed upstream SLSA FAIL is retained, not repaired or reclassified by this design |
| Detailed contracts | Stage05 must specify normative schemas/CLI/errors/canonicalization/resource ceilings, migration wire behavior, grading fixtures and version policies after owner design acceptance |
| Later release scope | Alpha/Beta/Future inventories require sequencing/reduction and actual qualification; one Stable-localization row does not replace cumulative release gates |

These open items are explicit specification/qualification inputs. A future execution
backend, richer client integration or additional dependency needs new source/rights/
security admission. Design acceptance does not authorize installation, production
execution, benchmark billing or Stage05 without the owner's next instruction.
