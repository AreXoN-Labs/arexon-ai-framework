---
name: specialist-container-image-hardening
description: "Reduce container image attack surface while preserving required runtime behavior."
license: MIT
---

# Container Image Hardening

## Activation
- Use when an application is intentionally packaged as a container image.
- Do not use for claiming that a container alone provides complete host isolation.

## Procedure
1. Inventory the image's actual executable payload, base digest, runtime user and required filesystem/network behavior. Separate build tools from runtime components rather than removing packages solely to reduce a displayed size.
2. Choose a minimal compatible runtime payload and explicit ownership for writable paths. Inspect entrypoint and inherited configuration so an apparently harmless base change does not add startup code or ambient credentials.
3. Test the image with a non-privileged runtime identity where the application supports it, including denied writes, missing capabilities and read-only resources. A successful shell launch does not prove the real service works under those constraints.
4. Scan exact retained components using available evidence and document unresolved findings. Preserve required license notices and diagnose compatibility failures instead of restoring broad privileges automatically. Do not equate fewer files, a scanner score or an unsigned digest with verified image safety.

## Acceptance
- The intended application path works under explicitly scoped runtime privileges and writable locations.
- The delivered image inventory and remaining security/compatibility limits match the exact tested digest.

## Provenance
Pin manifests, runtime and tested environment with observed checks. Live infrastructure effects remain UNKNOWN unless actually qualified; design references are inventory metadata, not copied procedures or deployment guarantees.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
