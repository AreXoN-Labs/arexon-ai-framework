# Durable development artifacts

Accepted development versions use GitHub **Pre-release**, never a stable release or
an implicit PyPI upload. [BP01 0.1.0a1](https://github.com/AreXoN-Labs/arexon-ai-framework/releases/tag/v0.1.0-alpha.1)
preserves the five original accepted CI payloads beyond Actions' 30-day expiration.
Release assets remain subject to GitHub deletion/account/service availability;
maintainers can retain a separately verified offline copy. No infinite retention or
publisher authentication is promised by a checksum.

## Repeatable acceptance procedure

1. Record owner acceptance of the exact source SHA and version. Verify live PR SHA,
   independent review, required/product CI, rules, comments and publication intake.
   Do not archive an unreviewed mutable checkout as the accepted product.
2. Download artifacts from the exact immutable accepted run using authenticated
   `gh run download RUN --name ARTIFACT --dir NEW_OWNED_DIRECTORY`. Record run, job,
   artifact IDs, OS, architecture, interpreter and source SHA. Hash every file.
3. For each cell, require the original wheel name, version and SHA256 to match its
   `bp01-result.json` or `bp02-result.json`. Inspect actual wheel payload/RECORD,
   licenses and sanitized reports; a report's digest is not independent provenance.
   Exclude receipts, paths, build logs, CPython, backend/vendors and credentials.
4. Store the unchanged original wheel plus sanitized reports in a per-cell ZIP.
   Put OS/Python in the ZIP name, preserving the wheel's normative filename. Identical
   application bytes do not imply identical ZIP/METADATA/RECORD hashes across hosts.
5. Create `artifact-manifest.json`: format/version, accepted source SHA, CI run/job
   locators, each ZIP and inner wheel name/digest/size, exact test outcomes and limits.
   Include installation, uninstallation, usage, MIT license and known limitations
   from that accepted source, with immutable source links.
6. Produce `SHA256SUMS` for every asset including the manifest, excluding the sum
   file itself. Scan all unpacked content and asset names; obtain independent review
   of the release scope. A checksum proves bytes only, not rights or host trust.
7. Publish the exact accepted commit with an explicit `--target SHA`,
   `--prerelease --latest=false`, a development tag and reviewed `--notes-file` using
   `gh release create`. Do not use current HEAD by default. Check existing tag/source
   before any update; no force tag replacement. Never include a PyPI publication.
8. Re-download each published asset and verify byte-for-byte SHA256 equivalence,
   tag target and `isPrerelease=true`. Save sanitized provenance in the next package
   report. Preserve failed, blocked, skipped and unexecuted scopes.

Future accepted versions repeat this procedure. Publication is an externally
performed maintainer action, not an automatic framework update or grant.
The published GitHub pre-releases cover BP01–BP03. Use the exact tagged checkout
and release manifests for each package. Local Lite builds and merged development
source have their own evidence. See [public status](../reports/public-status.md).
Official Releases require separate owner approval.
