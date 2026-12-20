# BP04 first stabilization package — FS-P01

**OWNER_APPROVED / EXECUTED_PARTIAL / CRYPTO_BLOCKED.** The owner authorized this
procedure with a200MiB budget. [FS-P01 results](../reports/bp04-fs-p01.md) record
completed permitted work and blocked verification; no verifier was downloaded.
The procedure below is retained for reproducibility, not a provider admission or
authorization to change the SQLite backend. Local ETAP02 product PASS remains
accepted; overall BP04 remains PARTIAL/HOLD. All eleven limitations stay open.

## Problem and bounded outcome

FND-L04 lacks a complete authenticated source/native-provider chain. The preserved
CPython3.14.11 archive matches its pinned SHA256, but its Sigstore verification
was not executed. Apple SQLite3.54.0 has observed source ID, options and VFS;
its shared-cache image, backport correspondence and redistribution rights remain
incomplete. Hash equality and a version above3.51.3 do not close these gaps.

FS-P01 addresses the **source/provider provenance subset of FND-L04**, supplying
evidence to FND-L05/L10/L11. It does not promise full closure of any limitation.
It appends new provenance evidence to the retained build lineage; historical tests
remain tests executed before that verification. A successful source verification
does not authenticate the compiler, OS, loaded provider or every build output.

## Inputs and permitted actions after approval

1. Recheck the preserved source, build manifest, runtime inventory and accepted
   wheel before work. Keep them read-only. Source SHA256 is
   `700b6544c39dab58dcde2d9358e77a3408995aa1bf9fa6eb51105432fe4e6335`;
   runtime executable SHA256 is
   `66f0f96379933b64e165d8bcc4dd2bce8ca7804383a98e0a35142448b8a0a263`.
2. Obtain the exact official source signature bundle and verification metadata,
   record original URLs, sizes, digests and retrieval time. Do not replace source
   bytes, rebuild/relink Python, change PATH or install into the active runtime.
3. Qualify one maintainer-only verifier through the bootstrap gate below. Keep
   the executable, roots, bundles and logs in an isolated owned evidence/tool
   directory, separate from the product runtime and system/Homebrew environments.
   The proposed workspace budget is200MiB; measure actual allocated bytes and
   free space first. Stop for review if that budget or the proposed tool is
   insufficient; no automatic alternative dependency/environment installation.
4. Execute authentic positive and negative source-verification cases only after
   verifier admission. Preserve immutable inputs and separate scratch negatives.
5. Complete a read-only provider ledger: OS/build and actual loader identity;
   binding versus C API version/source ID; default and available VFS;
   canonical compile-option digest; available image authentication evidence;
   vendor source/backport correspondence and exact notices/rights. Record missing
   evidence as UNKNOWN/PARTIAL. Do not extract/replace shared-cache images or
   claim upstream correspondence from the `aapl` suffix. Correlate known fixes
   with C06's actual SQL, journal policy and exposed inputs without treating
   absence of WAL use as a universal immunity proof.
6. Publish only local evidence projections for independent review. There is no
   repository publication, hosted-CI dispatch, runtime distribution or cleanup.

## Verifier candidate and mandatory bootstrap gate

Python's [official verification guidance](https://www.python.org/downloads/metadata/sigstore/)
specifies Sigstore for3.14 and identifies `hugo@python.org` with OIDC issuer
`https://github.com/login/oauth`. It also describes standalone Cosign as an
alternative. The active offline Python fixture lacks `_ssl`; installing a new
dependency stack into it is not the proposed solution.

Candidate only: [Cosign v3.1.6](https://github.com/sigstore/cosign/releases/tag/v3.1.6),
Darwin arm64. Release metadata was inspected; the binary was **not downloaded
or executed** in this planning stage.

| Metadata | Pinned value |
| --- | --- |
| Release commit | `252f10a80ba871152a12e5ee324ad1e02c85d079` |
| Asset | `cosign-darwin-arm64`,99904258bytes |
| Asset SHA256 reported by GitHub | `0ce6045c42e9f21427b3a8b70d54b130ca35cdd88a38358cc303fc6fec7366ba` |
| Verification material | Exact release signature bundle, checksums and Darwin arm64 SBOM; record and authenticate their lineage |
| Source license | [Apache2.0 at the pinned commit](https://github.com/sigstore/cosign/blob/252f10a80ba871152a12e5ee324ad1e02c85d079/LICENSE); transitive binary/SBOM rights require intake |

**Before executing this binary, establish an independently admitted verification
or authenticated delivery chain for the verifier itself.** A published checksum,
GitHub tag's verified marker or verification of the binary by that same binary
alone is insufficient. Verify exact asset/source/release/SBOM correspondence and
the available independently trusted identity/attestation chain. Availability of a
compatible already-admitted verifier/attestation route has not been established.
If no acceptable bootstrap route exists, verifier execution and dependent
cryptographic source verification stop with BLOCKED. Independent read-only
provider/rights-ledger and preservation work can continue and yield PARTIAL;
they do not require a fictitious full provenance PASS. Retain the evidence and
propose the precise missing trust step. Owner approval of FS-P01 does not
waive this gate. No insecure verification flags, quarantine removal, implicit
fallback installation or repeated previously denied operation is permitted.

After admission, the intended upstream-supported invocation is:

```text
cosign verify-blob --bundle Python-3.14.11.tar.xz.sigstore --certificate-identity hugo@python.org --certificate-oidc-issuer https://github.com/login/oauth Python-3.14.11.tar.xz
```

The bundle filename is a local evidence name, not an assertion about a remote
asset's filename. Resolve the exact official link before retrieval. Follow the
maintained [Cosign verification procedure](https://docs.sigstore.dev/cosign/verifying/verify/)
for trust roots, certificate identity, issuer, transparency evidence and signing
time. Record the actual root/log verification and any online dependency. Never
use an identity wildcard or bypass transparency/SCT checks to obtain PASS.

## Verifier host boundary before cryptographic tests

An owned directory alone is not isolation. After authenticating the verifier,
qualify an enforced process boundary before using it on source verification:

- Start from a fresh allowlisted environment with explicit executable paths;
  use owned HOME/TMP/cache/trust-root locations. Exclude ambient credentials,
  user configuration, site paths and PATH-based discovery. No global cache writes.
- Permit reads only of exact admitted executable/dependencies, necessary explicitly
  inventoried OS substrate, exact source/bundle/trust inputs and owned scratch.
  Deny unrelated user/project data; source, runtime and trust inputs stay read-only.
  Limit writes to owned workspace outputs/caches. Preserve enforced policy and
  its identity, not merely a written assertion.
- Default-deny network. Record any required official metadata/root/log endpoints
  from the maintained verification flow before enabling a narrowly scoped fetch
  step. No general network grant or ambient account/proxy credentials. If the
  host cannot enforce the required network boundary, keep that dependent online
  step BLOCKED; do not broaden access to make verification succeed.
- Before cryptographic cases, exercise an owned out-of-scope canary read/write,
  global-cache-write denial, input/runtime-write denial and the declared network
  boundary. Confirm allowed owned scratch use. Use only owned test canaries;
  these cases are not evidence of cross-UID/root-compromise protection.

Failure to establish this boundary blocks verifier execution in that scope.
Independent read-only provenance/rights work can still continue. No weakening of
the retained product runtime's previously qualified boundary is permitted.

## Acceptance, tests and rollback

- Positive: exact preserved source verifies against the specified signer/issuer
  and authenticated trust material. Preserve command, verifier identity, output,
  roots/log evidence, bundle/source digests and observation time.
- Negative: changed payload, wrong identity, wrong issuer, truncated/changed
  bundle and invalid trust material must fail closed; no original input is edited.
- Recheck original source/runtime inventory and26 accepted wheel payloads. Run
  matrix/DAG/link/JSON and87-capability register checks. A provenance-only report
  change does not justify rerunning all unchanged product tests. Any separately
  approved executed product/runtime/native input change requires the complete
  applicable52BP04 cases, BP01–BP03 regression, installation/native/concurrency/
  integrity/recovery checks and independent review before qualification.
- Provider ledger must distinguish observed identities from authenticated
  provenance, known backports, rights clearance and per-platform admission.
  Unknown Apple shared-cache image/backport/rights evidence remains PARTIAL.
- Independent review is required for the exact completed package. Source
  verification PASS may coexist with FND-L04 PARTIAL and BP04 HOLD.
- Rollback: stop verifier use, retain immutable evidence and record revocation;
  no product runtime mutation requires rollback. No automatic artifact deletion.

Not included: new runtime builds, backend or SQLite-floor changes, Windows safe
handles, Git backends, object-recovery implementation, client delivery, BP05,
forced process termination, global environment changes, publication or PR11 merge.
The retained ETAP02 source/runtime/manifests/checksums/test evidence are preserved.
