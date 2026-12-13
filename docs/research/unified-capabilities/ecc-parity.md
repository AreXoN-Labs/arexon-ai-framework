# ECC functional parity matrix

Planned parity: **PARTIAL**. Executed parity: **NOT_RUN**.

[ecc-functional-parity.csv](ecc-functional-parity.csv) reconciles every **1644** ECC
ledger record to target IDs or explicit exclusion. It retains original category,
source pin/path/locator, implementation/execution uncertainty, upstream provisional
decision, new target decisions, role, rationale and proposed parity criteria.
The file/component/rights/dependency/evidence records outside that ledger remain
in the full source traceability register rather than being silently dropped.

| ECC behavior family | Candidate AreXoN counterparts | Planned parity boundary |
| --- | --- | --- |
| Skills/agents/rules/commands and curated packs | UCF-011/012/013/014/050/082/083/088 plus specialist topics | On-demand original/cleared content; task quality, conflicts, rights and actual host activation tested separately |
| Node/Rust/Python dispatch and adapters | UCF-001/004/006/023/025/038/065/069/070/081/084 | Preserve useful observable operations without copying each alias or assuming backend/platform parity |
| Hooks and nested actions | UCF-019/037/043/061 | Explicit opt-in/events/order/timeouts; replace mixed critical error behavior with qualified fail-closed contracts |
| Context profiles, selection and estimates | UCF-009/010/028/030/048/052/054/055/056/088 | Preserve selection/provenance; replace unlabelled token heuristics with measured/estimated/unknown distinctions |
| Memory, CK, sessions and learning | UCF-025/026/027/054/058/075/076/077 | Preserve persistent project context, scoped recall/forget/resume and derived provenance; capture and learning remain opt-in |
| Install/state/recovery/update lifecycle | UCF-024/038/044/057/058/063/064/065/066/084 | Ownership guards and immutable generations are useful; full crash/update/native lifecycle and effect safety still need tests |
| MCP and external services | UCF-015/016/017/018/067/078 | Distinguish external definitions from bundled memory server; no service, payment or executable is enabled by a catalog entry |
| Provider interfaces, local tools and control planes | UCF-003/004/005/006/019/039/070 | Neutral optional adapters; independent rights and host/process authority; source presence is not a shipped artifact |
| Verification/evidence/testing/benchmarks | UCF-033/034/043/050/053/059/060/085/086 | Integrity is not truth; preserve source tests/gate refusal and qualify isolated execution independently |
| Upstream-exclusive commercial identity | UCF-087 REMOVE | No brand adoption; factual source attribution remains |

GAP-* entries are proposed research requirements, not implemented ECC features.
Configuration/dispatch/test/support rows remain typed. An ECC source routine can
partially inspire a stronger target contract without satisfying it. Existing 17
selected ECC PASS checks/151 cases and historical upstream CI do not qualify all
families; the separate SLSA failure, disabled candidate execution and unresolved
rights/native/semantic scope remain unchanged. No full ECC compatibility, parity
or advantage is claimed before implementation and acceptance tests.
