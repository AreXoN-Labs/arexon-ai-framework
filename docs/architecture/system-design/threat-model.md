# Threat model and trust boundaries

Design assessment only: **PARTIAL**. No attacks or external runtimes were executed.
Assets are project/private content, instructions, task outputs, credentials, source
and package identities, approvals, operation/evidence history, money and host resources.
Actors include a normal local user, untrusted repository/package author, malicious
retrieved content, compromised connector, competing CLI writer and fallible model.
Trusted core defects, OS compromise and privileged/same-user tampering are residual
risks; the monolith is not a hostile-code or mutually distrusting tenant boundary.

| ID | Boundary / attack | Proposed control and future negative test | Residual limitation |
| --- | --- | --- | --- |
| TH-01 | Document/tool output tries to grant privileges | C03 source role/hierarchy plus C02 default-deny; malicious instruction cannot authorize execution | A model can still produce unsafe suggestions; host actions outside broker remain external |
| TH-02 | Path or archive symlink/reparse race escapes root | C02/C03/C09 use opened handles, safe extraction and exact-byte approval; race fixtures on each OS | Platform support blocked until real native tests |
| TH-03 | Configuration/package mutation after approval | C02 digest-scoped trust and C04 activation preflight; mutate content/config/dependency before apply | Trust anchor compromise remains outside simple digest proof |
| TH-04 | Executable package loads into trusted process | C04/C08 prohibit dynamic untrusted imports; C05 qualified worker admission only | A bug or malicious qualified core dependency can affect monolith |
| TH-05 | Prompt/memory poisoning becomes persistent authority | C03/C06 retain source role/confidence/revocation; cross-project and source-withdrawal fixtures | Grounding and semantic interpretation are incomplete/fallible |
| TH-06 | Fake or stale receipt claims successful work | C07 artifact/effect/requirement checks, exact review scope and independent verifier; intact fabricated receipt fails | No universal truth oracle; external observations may be unavailable |
| TH-07 | Crash or concurrent writers corrupt checkpoint | C06 generation/CAS publication, SQLite transaction, ownership fence and interruption suite | Power-loss/filesystem guarantees require actual backend qualification |
| TH-08 | Retry after unknown acknowledgment repeats external effect | C05/C06 stable operation IDs and reconciliation; crash before/after acknowledgment | External system may lack idempotency/query, then block manual reconciliation |
| TH-09 | Credential leaks through output/logs/child environment | C02 broker references, C03 filtered context and C07 canary redaction/opt-in export | Finite detection cannot certify zero disclosure |
| TH-10 | Context/cost denial of service | C03/C05/C07 bounded parsing/context/admission, reservations and retries; malformed huge stream and unknown-usage fixtures | Unknown provider usage cannot enforce a precise spend cap |
| TH-11 | Spoofed user/adapter gains resource access | C02 authentication separate from grants; adapter negotiation grants nothing; cross-project denial tests | Multi-tenant hosting remains deferred |
| TH-12 | Update substitutes unsigned/mutable artifact or downgrades data | C09 immutable plan/release identity, anti-rollback policy and owned receipts; interrupted/corrupt update fixtures | Signing/bootstrap identity and distribution chain not yet qualified |
| TH-13 | Delete leaves sensitive content in derived stores/backups | C06 lineage/retention inventory, tombstones and purge verification; source-delete cascade | Secure erasure and external copies cannot be promised |
| TH-14 | UI/model output injects commands or script | C08 escapes rendering, only typed operations through policy; future UI injection fixtures | No UI is implemented or qualified now |
| TH-15 | Missing hook/denial is treated as success | C05 critical hook fail-closed and explicit unavailable state; timeout/async/error fixtures | Host may independently execute actions outside this path |
| TH-16 | License ambiguity infects free public distribution | C02/C09 exact component/artifact intake and notice inventory, block unresolved reuse | Legal/consent/transitive/model/service gaps remain PARTIAL/BLOCKED |
| TH-17 | Native client starts ambient MCP/hook outside its usual sandbox | C08 inventories exact executable/config identities; C02/C05 deny unknown paths and require outer whole-process-tree containment; synthetic ambient-child escape/trust-import negatives | Native sandbox flags, binary pin and handoff do not qualify ambient execution; remote services need separate egress/admission |
| TH-18 | Caller-controlled Python paths/site hooks run before policy | C09 admits interpreter/bootstrap/import roots before any project read; isolate/no-site startup and hostile cwd/PYTHONPATH/.pth/sitecustomize negative fixtures | No startup implementation is qualified; OS/runtime compromise and unsafe developer invocations remain outside the supported path |

Each threat maps to owner ports and acceptance cases, not a security certification.
Trace the full check-before-use path across components; separate isolated worker
containment, client-native policies and local core authorization in every result.
All security tests proposed here remain NOT_RUN until implementation in admitted
synthetic environments. No production or private project is a test target.
