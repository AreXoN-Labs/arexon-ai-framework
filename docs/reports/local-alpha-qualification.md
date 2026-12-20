# Local Alpha candidate qualification

The owner accepted AreXoN Lite as the default execution architecture for the
first Alpha and closed PERFORMANCE RECOVERY. See the [retained benchmark
report](execution-efficiency.md) and [local product scope](../planning/local-alpha.md).

The `alpha-local` artifact uses version `0.1.0a5` and the existing retained
CPython 3.14.11 on macOS arm64. Its closed wheel is 809,455 bytes with no external
runtime dependencies. Use this exact SHA-256 pin for the wheel:

```text
sha256:dbf53849d0213637b765055c3355c3d7fb93d411966a5f35de26142dc00d503f
```

The original MIT payload retains all 840 resources. The operator supplies the
already admitted runtime. See the [license](../../LICENSE), the
[native library evidence](native-library.md) and the [operating guide](../user/quickstart.md).

## Observed scope

- Exact installed BP06–BP08 suite passed 21 scenarios. It covered current and stale
  review, durable task state, outgoing Git history and the offline gate. The host
  interface requires real admitted observations and review from its caller.
- Five installed automation checks passed, including a real stdio client/server
  exchange, cold-start and stale-fact behavior, and installed CLI operator transitions.
- A native Codex CLI read-only task returned `42` using one Lite text handoff
  and the expected fixture. This functional smoke used the first a5 build,
  before review hardening of the local verification and Git preview. Those
  changes do not alter the Lite text handoff.
  Optional native Codex MCP negotiation and automatic registration remain unqualified.

The local candidate scope is separate from original capability completeness,
public runtime redistribution, and qualification of other platforms. The
operator CLI exposes task metadata and ordinary transitions. Trusted native
observer/reviewer composition for the stand-alone CLI remains open, while the
explicit host interface is available to an approved integration.

## Regression and lifecycle

| Check | Observed on macOS arm64 |
| --- | --- |
| Installation and exact native app bootstrap | `0.1.0a5` with the retained interpreter |
| Manual update and rollback | `0.1.0a4` to `0.1.0a5`, fresh version check, exact configuration restored |
| Ownership-aware uninstall | 92 owned files removed from the staged copy; the active candidate and unrelated sentinel retained |
| Installed BP01 | 29 passed |
| Installed BP02 | 29 passed |
| Installed BP03 | 22 passed, 2 Windows-only cases N/A |
| Installed BP04 | 51 passed, 1 Windows-only case N/A |
| Installed BP05 | 5 passed |
| Installed BP06–BP08 and automation follow-up | 21 and 5 passed |
| Source suites before the Git deadline adjustment | 647 passed and 28 skipped in each of normal and optimized modes |
| Preceding exact a5 update suite | 20 passed; the candidate's final byte change is confined to the Git preview deadline |

Source skips carry their own reasons. Installed checks use the declared macOS
profile and exercise actual candidate code. Historical benchmarks and comparison
cohorts were preserved; no new comparative benchmark was run for this candidate.

## Independent review

Independent reviewers examined the task state and review authorization, the Git
publication boundary and the a4-to-a5 lifecycle. Fixes tied the live review and
observer to exact local scope, repaired the structured outcome, required the
explicit checkout root, and proved candidate startup in a fresh process before
changing the selected application. The preview has one aggregate deadline.
