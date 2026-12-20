---
name: specialist-license-intake
description: "Inventory exact supplied components and identify license evidence, notices and unresolved distribution obligations."
---

# Component rights intake

- Scope: The actual components and artifacts used or proposed for distribution; do not treat every system-loaded library as a bundled payload.

1. Identify exact names, versions, origins and artifact digests. Separate distributed, build-only, test-only and operating-system components, including embedded or transitive material that changes the delivered artifact.
2. Locate applicable license texts and notices for those exact components. Record the evidence rather than inferring rights from a repository badge, package metadata or an unrelated version.
3. Describe redistribution, attribution and source-availability questions as supported findings or unresolved obligations. A license identifier alone is not a legal opinion, and access to source does not establish permission to copy all included assets.
4. Check the proposed package inventory against the notices and exclusions. Mark future platform/runtime variants separately until their actual payload is known; avoid qualifying components the product does not deliver.

Return a component-level record with verified evidence and unknowns. Unresolved rights block the affected reuse or distribution decision, without implying that independently designed behavior is prohibited.

Content status: CONTENT_CANDIDATE. Copyright AreXoN Labs. License: MIT.
