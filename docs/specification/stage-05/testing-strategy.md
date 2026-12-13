# Executable implementation test plan

[The 19-suite plan](test-plan.csv) defines future module names, acceptance, package,
evidence and gate. It covers Unit, Integration, Contract, Security, Negative,
Recovery, Regression, Installation, Compatibility, Performance and End-to-end,
plus a separately admitted Benchmark suite. All product suites are **NOT_RUN**.
The current original specification tests are described in [verification](verification.md).

## Runner and fixture contract

Each implementation package creates only its listed original tests in an owned
sandbox. A reviewed `tests/qualified_runner.py` is installed as an owned test-only
bootstrap beside the app; execute the absolute admitted Python with `-I -S` and
that absolute runner path. It must load only the exact admitted app and test
namespaces via explicit importlib file/package specs; never add a whole untrusted
checkout/site-packages to sys.path or invoke a command taken from fixture data.
The runner accepts only enumerated module IDs from test-plan.csv and emits a
versioned OperationEnvelope with TestResult/Evidence records. An unknown suite
is UNSUPPORTED. Stdlib unittest is the default; no pytest/plugin dependency is
required. Stage 05 does not ship this product runner.

The initial execution argv template is:
`[admitted_python, '-I', '-S', owned_test_runner, '--suite', admitted_suite_id,
'--format', 'json']`. Resolve exact paths/artifacts, source digest, runtime build,
OS/backend, scope and expected outputs into an immutable run manifest before
launch. A listed module path is a planned target, not an available executable.
No shell, model/provider, global configuration or external extension is implicit.

## Required observations

Use original deterministic documents/data/business/software fixtures. Test normal
and boundary cases, byte/page/version/identity drift, unknown effective discovery,
unauthorized callbacks, missing/forged evidence, stale epoch, duplicates, conflicts,
interruptions and rollback. Every denial test includes an effect canary proving
that the denied callback did not run. Preserve all original failed attempts.

C07 records monotonic duration_ns, user/system CPU_ns and peak RSS bytes with
collector identity/platform units, or null with reason. Peak RSS for a process
cannot be inferred by subtracting lifetime maxima; use a fresh supervised child or
an admitted per-run sampler. Child CPU/RSS and tool/provider waiting are separately
scoped. Model tokens/cost are null when no model was invoked or telemetry is absent,
with the reason distinguishing these conditions. Do not invent measured zeros.

## Gates

CORE_REQUIRED tests gate relevant package closure. RELEASE_PLATFORM tests gate
only each actual OS/runtime/artifact claim; untested cells remain NOT_RUN, failed
cells FAIL. Future native execution/extension/update/full recovery suites gate
those later features, not independent source development. BP08 must also run the
original Stage 03 requirement criteria and source prerequisites; passing a few
schema checks does not qualify 9 Foundation / 8 MVP requirements.

SQLite process-interruption experiments test process behavior only. Separate
power-loss/filesystem/race qualification is required for stronger durability claims.
Fuzz/property-based tooling can be added later with reviewed dependencies; table
mutations/stdlib deterministic fixtures are sufficient for the first narrow slice.
No external code or upstream tests are copied into this specification.
