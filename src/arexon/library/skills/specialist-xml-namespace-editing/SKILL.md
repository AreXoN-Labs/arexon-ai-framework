---
name: specialist-xml-namespace-editing
description: "Edit XML with namespace identity and mixed content intact."
license: MIT
---

# Edit XML with namespace identity and mixed content intact.

## Activation

Use when an XML document needs a namespaced structural modification. Do not use for using regular-expression replacement as a general XML editor. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Identify expanded element and attribute names, not merely visible prefixes. Record the document's encoding, namespace bindings and whether whitespace or mixed text content is semantically significant.

2. Use an available parser configured not to resolve untrusted external entities or network resources. Preserve required processing instructions and comments only where the chosen tool actually supports them.

3. Modify the intended namespace-qualified node and inspect sibling text or tail content. A prefix change may preserve identity, while dropping a namespace can alter meaning even when local names look unchanged.

4. Reparse the candidate and check the affected nodes using expanded names. Compare required mixed-content text and any signature implications; reserialization must not be advertised as preserving digital signatures automatically.

## Acceptance

- The intended expanded-name elements and attributes retain their meaning.
- External resolution and unsupported preservation properties remain disabled or explicit.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
