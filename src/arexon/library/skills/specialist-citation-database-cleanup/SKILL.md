---
name: specialist-citation-database-cleanup
description: "Clean bibliographic records without merging distinct works."
license: MIT
---

# Clean bibliographic records without merging distinct works.

## Activation

Use when a BibTeX, RIS or comparable citation set has duplicates or broken fields. Do not use for inventing missing bibliographic metadata or assuming matching titles prove identical editions. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Inspect the actual format and supported parser, including escaped characters and record identifiers. Separate citation keys used by manuscripts from external identifiers such as a DOI.

2. Propose duplicates using several fields and inspect conflicting years, editions or author lists. Preserve a deterministic crosswalk when keys change so existing manuscript references can be updated safely.

3. Normalize only agreed field conventions and retain source provenance for corrected values. Do not query external services or transmit private references unless that access is part of the authorized task.

4. Parse the candidate and reconcile record counts, merged identities and unresolved conflicts. Verify representative in-text keys against the resulting database rather than declaring success from syntactically valid bibliography output alone.

## Acceptance

- Distinct editions and unresolved conflicts are not silently merged.
- Changed citation keys have an explicit manuscript-compatible crosswalk.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
