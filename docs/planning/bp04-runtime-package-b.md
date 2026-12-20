# FS-P03-B — ready-runtime implementation order

**OWNER APPROVED — B0 AND PRODUCT ISOLATION BLOCKED.** The PBS architecture direction is
accepted; no artifact is authenticated/admitted by that decision. A downloaded
archive is inert intake, never permission to execute its Python or extensions.
No runtime download, new verifier, installation or activation was performed in A.

## Exact inputs

Repository: `astral-sh/python-build-standalone`; release `20261211`; recipe commit
`8e4de408f39222dad5101bdc04cf8bab9e8e49b5`. CPython3.14.11, GIL-enabled,
`install_only_stripped`. Asset names and SHA256 are fixed:

| Target | Asset | SHA256 |
| --- | --- | --- |
| macOS arm64, first target | `cpython-3.14.11+20261211-aarch64-apple-darwin-install_only_stripped.tar.gz` | `fc033ff8bcac2d58601590d86883d681631f3482132c143672e7fc3179954c47` |
| Linux x64 glibc, second | `cpython-3.14.11+20261211-x86_64-unknown-linux-gnu-install_only_stripped.tar.gz` | `aaa35bdf0d0e1319bebdeb87b480c990ad47aecf3d76ac20bcfcb4f482907aaa` |
| Windows x64, bootstrap only until safe handles qualify | `cpython-3.14.11+20261211-x86_64-pc-windows-msvc-install_only_stripped.tar.gz` | `5247f95c0eb3fa100b7b74257a224e4a82678c3454f006128c52ddff3ac22b50` |

Canonical URL prefix:
`https://github.com/astral-sh/python-build-standalone/releases/download/20261211/`.
Use the exact asset name, URL-encoding `+` as `%2B`. Compressed sizes respectively
24,114,347 /32,761,523 /23,769,276 bytes; expanded sizes NOT_MEASURED.
The recipe selects SQLite3.55.0; actual binary identity/options/linkage remain
NOT_QUALIFIED. Never replace the accepted local runtime or source to test these.

## Execution contract

1. **B0, trust and execution environment.** Admit an existing maintained verifier
   through independent authenticated installation/provenance evidence, record its
   exact version/hash/dependencies and fresh trust roots. The locally found ad-hoc
   GitHub CLI and same-release verifier hashes are not such evidence. This prerequisite
   is currently **BLOCKED**. Do not retry the old Cosign/Sigstore bootstrap without
   genuinely new evidence, implement a new crypto verifier, or install anything in
   system Python/Homebrew. An already authorized independent verification host may
   supply evidence; do not move a denied operation elsewhere to evade its denial.
   Separately establish genuinely authorized OS isolation for product execution;
   A's sandbox-application denial is not resolved by this architecture approval.
2. **Publisher authentication.** Prefer established GitHub CLI immutable-release
   verification plus build-provenance verification using the admitted verifier.
   Check publisher repository identity/ID, release/tag, exact subject name/hash,
   signing workflow/issuer, source commit, hosted builder and current trust-root
   validity/revocation evidence. Bind expected identities before accepting results.
   [Pinned release workflow](https://github.com/astral-sh/python-build-standalone/blob/8e4de408f39222dad5101bdc04cf8bab9e8e49b5/.github/workflows/release.yml)
   includes provenance generation; that is not proof every chosen subject verifies.
   If signed provenance identifies a different source revision, stop and review the
   discrepancy; do not silently repin. Immutable badges and API digests alone are
   insufficient. Retain bundles, trusted-root provenance and verification output.
3. **Bounded intake.** Only after B0, fetch one exact archive into owned quarantine,
   check bytes/hash, authenticate before extraction/execution. Validate member types,
   limits, duplicate paths, path traversal and link containment without executing
   archive code. Reject special/set-id/escaping members. Stage one new private
   generation; preserve the working runtime and prior receipts/evidence.
   Before copying code beyond inert intake or first execution, confirm the applicable
   use/test rights and required notices for the exact selected inputs using their
   license metadata/texts and the FS-P02 ledger. Unknown rights block that reuse;
   they do not imply an unnecessary blanket shipping audit of excluded payloads.
   Full redistribution/source-offer obligations remain a separate step8 shipping gate.
4. **C09 adaptation.** Extend the existing lifecycle/build tools with admitted
   ready-runtime input and immutable generation identity. No resolver, implicit latest,
   pip invocation, environment activation or global PATH/registry changes. Verify
   isolated absolute startup, no site/cwd/PYTHONPATH injection, actual executable,
   stdlib/app inventories and native dependencies before application imports.
   Keep no-site/bytecode/cache protections. Use upstream PBS; do not create a Python
   distribution build system or require user compilation.
5. **SQLite.** Execute the real retained qualifier and installed product flows.
   Record version>=3.51.3, full source ID, provider/symbol origin, actual loaded
   libraries, VFS/default and supported filesystem, compile options/digest, upstream
   patch/security/recipe relationship and licenses. No system SQLite inference,
   DLL/preload substitution, backend change or version-only admission.
6. **Actual tests.** Full current BP01–BP04 inventory, wheel/RECORD/payload,
   install/start/uninstall, required valid-pyc canary/redirect negatives and native
   isolation, concurrency/CAS/descriptor/integrity/metadata-backup/recovery checks
   per real target. Validate complete fixture/schema/operator inputs before launch.
   Required SKIP/BLOCKED/PARTIAL/NOT_RUN never qualifies the affected scope.
   Denied forced termination stays BLOCKED; power loss stays NOT_RUN. Windows
   runtime/bootstrap evidence does not establish positive filesystem/state support.
7. **Updates and rollback.** Test an explicit offline update into a second owned
   app+runtime generation, interrupted staging/activation, corrupt or substituted
   inputs, mismatched app/runtime receipts and rollback to the preserved verified
   pair. C09 must not introduce a symlink import-root fallback or reuse a receipt
   across runtimes. Activation selects a validated absolute generation with explicit
   authority; no automatic network updater. Do not downgrade schema, overwrite
   state, reactivate old grants or equate executable rollback with data recovery.
8. **Actual payload rights.** Reuse the FS-P02 ledger; identify actual included and
   statically linked components, licenses/notices/source duties per artifact.
   Record OS prerequisites separately. Candidate packaging and future minimal
   shipping selection are distinct; if pip/test data remain, their duties remain.
   Do not claim Linux/Windows/Apple rights from a different target or PBS project
   license. No distribution before exact shipped obligations are resolved.
9. **Review and receipt.** Independent review of exact changes and artifacts;
   report separate local-product, runtime/native, hosted/platform and distribution
   verdicts. A successful product suite with a required native BLOCKED case leaves
   the native profile HOLD. No entire FND ID closes from a subset alone.

After B0 in a genuinely permitted execution context, these are established verification
commands, **not commands executed in A**. `ADMITTED_GH` must be the already admitted
absolute executable, not an arbitrary PATH lookup. The archive variable names an
owned quarantined exact asset. Provenance verification additionally requires the
predeclared identity/source/root policy from step2; a repo name alone is insufficient.

```bash
"$ADMITTED_GH" release verify 20261211 --repo astral-sh/python-build-standalone
"$ADMITTED_GH" release verify-asset 20261211 "$QUARANTINED_ARCHIVE" --repo astral-sh/python-build-standalone
"$ADMITTED_GH" attestation verify "$QUARANTINED_ARCHIVE" --repo astral-sh/python-build-standalone --format json
```

[Release verification](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/secure-your-dependencies/verify-release-integrity),
[provenance verification policy options](https://cli.github.com/manual/gh_attestation_verify),
[offline roots/repository ID](https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/verify-attestations-offline).
Command availability is not verifier authenticity; B0 is still a real STOP gate.

## Owner-approved execution order

Execute FS-P03-B in the order above, starting with the macOSarm64 artifact.
Adapt C09 and qualify the actual new runtime in isolation; keep the preserved
runtime unchanged. Proposed additional peak scratch cap:1024MiB, one target at a
time, preflight expanded/cache-test/update-pair needs and stop before exceeding it.
No full repository/environment clones. Keep source/verification/build/qualification
manifests and receipts; account every owned temporary object before any cleanup.
Do not delete existing ETAP02/FS evidence or change unrelated retention policies.
Only macOSarm64 is the active target; other targets need their actual admitted hosts
and later scope selection. Windows remains runtime/bootstrap F0 until E/F1.
Hosted dispatch/publication and PR11 merge remain forbidden. Separately approved
BP05 synthetic source authoring does not waive B's runtime/native gates.
If B0 or OS isolation remains blocked, stop dependent execution and
return that concrete blocker; do not declare a ready runtime qualified.
