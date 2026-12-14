---
name: specialist-ssrf-boundary-review
description: "Review server-side request destinations across parsing, DNS, redirects and proxy behavior."
license: MIT
---

# Ssrf Boundary Review

## Activation
- Use when untrusted input can influence a server's outbound request.
- Do not use for sending probes to private or external systems without an approved fixture.

## Procedure
1. Trace how the application constructs the final request URL, resolves its destination and follows redirects. Distinguish validation of an initial string from enforcement on the actual connection path.
2. Define allowed destination identities, schemes and ports from the feature requirement. Include alternative address forms, DNS changes and proxy resolution; a single hostname check may not represent the endpoint ultimately contacted.
3. Use approved synthetic destinations and controlled resolver/redirect fixtures to test both required access and denied routes. Keep payloads inert and do not contact sensitive metadata services or unrelated networks merely to demonstrate a concern.
4. Verify failure behavior when a destination cannot be resolved or authenticated. No hidden proxy or alternate endpoint should widen the policy. Record the observed runtime/network boundary and untested paths; string validation alone cannot certify all outbound traffic against a compromised or differently configured host.

## Acceptance
- Allowed and denied synthetic paths are tested through the actual request construction/connection seam.
- Redirect, resolver and proxy changes cannot silently bypass the declared destination policy.

## Provenance
Record the exact boundary, configuration and non-destructive test evidence. Unresolved exploitability and external coverage remain UNKNOWN; design references identify related inventory metadata rather than copied security procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
