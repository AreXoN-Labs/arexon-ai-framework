# SQ-COMPAT-01 research qualification

**PARTIAL — research authorized; every candidate remains NOT_ADMITTED.**
The production minimum remains SQLite3.51.3. No system libraries, global client
configuration or framework installations are changed. BP05 and merge remain stopped.

## Exact candidates and evidence boundary

[candidate-builds.json](candidate-builds.json) pins version, source identifier,
compile options, Python version/architecture and extension digest from the earlier
actual hosted artifacts. Native provider digest and default VFS are discovered,
then pinned and checked in subsequent runs. No version wildcard, silent fallback
or assumed vendor backport grants product access. A Python extension digest is not
necessarily the digest of its dynamically loaded SQLite dependency.

`tools/qualify_sqlite.py` installs the actual owned wheel with the existing lifecycle
and admits its bootstrap before importing C06. Research calls private `_connect`
and static SQL only on disposable owned data. It does not construct an alternative
SQLiteBuild/ProjectStore, patch a floor/version/type check, or expose a product
qualification flag. An explicit negative verifies public SQLiteBuild still refuses
all below-floor candidates. Required public product cases remain BLOCKED.

Local `--diagnostic` is an above-floor harness control, never a candidate grant.
Its path-bearing trace is private; CI does not enable that flag. Children are
bounded, owned synthetic processes. A denied forced termination stays PARTIAL/
BLOCKED; bounded self-exit is not credited as SIGKILL or TerminateProcess.

## Executed scopes

- Reuse the six existing exact9-table SQL/JSON/STRICT/FK/CAS/history/backup probes.
- Observe actual already-loaded C API version/source, default VFS and provider
  digest without searching/loading an alternative SQLite. Observation is not
  vendor authentication or certification of the underlying filesystem.
- Exercise the installed C06 journal authorizer, FULL readback and managed close;
  verify writer exclusion in a separate process before/after a second managed close.
- Hold read/write transactions while an independent native connection attempts
  DELETE→WAL; record actual BUSY. At idle, record a successful foreign switch and
  the C06 helper refusal. This negative prevents a blanket WAL-exclusion claim.
- Race two real processes against the normative CAS at the same generation: one
  winner and one conflict, with exact history/generation checks.
- Observe abrupt uncommitted exit, forced process termination and post-COMMIT exit;
  verify full row payloads and native recovery/integrity. These are process-failure
  tests, not physical power-loss qualification or product hot-journal repair.
- Backup and restore full synthetic payloads with the native API and verify
  integrity/mode, including attempted destination switch during copy. Cancellation
  proves exception/source preservation; it does not qualify every partial target.
- Verify exact install/uninstall and absence of retained managed registrations.

## Qualification gates

Green experiment jobs do not admit a platform or old build. The report separately
records experiment execution, exact identity match, public denial, native-provider
provenance, patch review, WAL exclusion, product flow and Windows safe-backend scope.
Failure of native experiments fails CI. Successful negative controls (for example
an idle foreign WAL switch) are reported as observed risks, not product successes.

Complete public C06 flows below the floor remain unexecuted. Unmanaged writers can
change journal mode before open or outside held locks. Source backup snapshots and
mode checks reduce exposure but do not technically exclude all WAL use across the
host. Unknown relevant patches, missing enforcement or required tests block admission.
See [the decision analysis](../../development/sqlite-compatibility.md) and the durable
[limitation register](../../reports/foundation-limitations.json).
