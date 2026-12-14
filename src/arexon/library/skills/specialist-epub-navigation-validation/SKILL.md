---
name: specialist-epub-navigation-validation
description: "Validate EPUB reading order, navigation and packaged resources."
license: MIT
---

# Validate EPUB reading order, navigation and packaged resources.

## Activation

Use when an EPUB requires a structural or navigation correction. Do not use for claiming visual or accessibility equivalence from archive structure alone. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Inspect the package manifest, spine and navigation document using available tools. Distinguish resource membership from reading order and identify the declared EPUB version before editing references.

2. Check internal IDs, relative resource paths and media types without executing embedded scripts or fetching remote content. Preserve linked styles and images inside the owned package boundary.

3. Validate representative chapter transitions and footnote or landmark links. A complete file inventory does not guarantee that the reader can reach every intended section through its navigation interface.

4. Repackage a separate candidate using the format's required layout and test with an available consumer. Report unsupported rendering, accessibility and digital-rights features rather than removing them silently to obtain a superficially valid archive.

## Acceptance

- Spine order and navigation targets match the intended book structure.
- Required local resources resolve without unapproved external execution or access.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
