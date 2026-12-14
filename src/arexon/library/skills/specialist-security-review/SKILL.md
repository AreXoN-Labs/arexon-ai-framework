---
name: specialist-security-review
description: "Review a specific change for exploitable trust-boundary and data-protection failures, with bounded evidence."
---

# Scoped security review

- Scope: The changed trust boundary and reachable effects; this is not a blanket audit of every dependency or unrelated module.

1. Identify the attacker-controlled input, actual authority and protected resource. Follow the path from input to file, process, network, credential or state effect; distinguish policy metadata from enforceable permissions.
2. Check the concrete failure modes suggested by that path: traversal, stale approval, identity confusion, injection, resource exhaustion or accidental disclosure. Prefer a small non-destructive negative case over speculative severity labels.
3. Verify that errors preserve the intended boundary. Unknown identity or acknowledgement must not become authorization or success. Sanitized diagnostics should retain useful categories without echoing sensitive payloads.
4. Review the repair and its regression evidence independently where the project requires it. State the affected versions, assumptions and checks not executed. Source inspection does not certify deployment isolation or exhaustive vulnerability absence.

Return actionable findings with reachable scenarios and evidence. Do not execute an exploit against external systems or expand permissions merely to demonstrate a concern.

Content status: CONTENT_CANDIDATE. Copyright AreXoN Labs. License: MIT.
