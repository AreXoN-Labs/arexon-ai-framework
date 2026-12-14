---
name: specialist-font-embedding-audit
description: "Audit font availability, embedding and substitution consequences."
license: MIT
---

# Audit font availability, embedding and substitution consequences.

## Activation

Use when documents or exports depend on font fidelity or redistribution. Do not use for assuming a locally installed font may be bundled or embedded legally. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Inventory fonts referenced and actually embedded in the supplied artifact using available inspection tools. Distinguish a font name in metadata from the glyph program that a consumer will render.

2. Check the supplied license or attributable embedding permissions before proposing redistribution. Metadata flags can inform technical behavior but do not replace the applicable licensing terms.

3. Inspect missing glyphs, substituted metrics and line wrapping with an available target renderer. Include non-ASCII text and symbol ranges because an apparently correct Latin sample can hide a fallback font.

4. Report each font's observed presence, rights evidence and substitution risk. Offer an available lawful alternative when needed without downloading or installing fonts as a side effect of the audit.

## Acceptance

- Font presence and tested glyph coverage are traceable to the actual artifact.
- Embedding rights and visual substitution limits remain separately qualified.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
