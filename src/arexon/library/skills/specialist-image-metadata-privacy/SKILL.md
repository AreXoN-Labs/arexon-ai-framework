---
name: specialist-image-metadata-privacy
description: "Sanitize image metadata without claiming visual anonymity."
license: MIT
---

# Sanitize image metadata without claiming visual anonymity.

## Activation

Use when approved images require removal of incidental identifying metadata. Do not use for assuming deleting EXIF removes faces, text or other visible identifying content. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Define which metadata classes are in scope, such as location, device identifiers, authorship and embedded thumbnails. Keep rights or provenance information when the authorized publication process requires it.

2. Inspect the actual file's metadata through available tools rather than relying solely on one EXIF field. Check alternate containers and sidecars only within the owned input scope.

3. Create a separate sanitized candidate and verify removed fields using an independent inspection path where available. Avoid changing pixels, orientation or color interpretation unintentionally while deleting tags.

4. Review visible content separately and flag residual identifiers that metadata removal cannot address. Record exact retained and removed classes without exposing sensitive source values in logs or a public report.

## Acceptance

- The qualified inspection paths no longer expose the targeted metadata.
- Visual anonymity, sidecar coverage and retained licensing obligations remain explicit.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
