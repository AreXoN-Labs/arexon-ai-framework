---
name: specialist-mobile
description: "Implement or review a mobile feature across lifecycle, offline state and device constraints."
---

# Mobile behavior

- Scope: The requested mobile feature and claimed platform; do not infer parity between operating systems or device classes.

1. Trace the feature through navigation, state restoration and background/foreground transitions. Identify which state belongs on the device and which operation depends on an external service.
2. Design for interrupted work, unavailable connectivity and repeated user actions. Distinguish local acceptance from server acknowledgement; retries need a stable operation identity when effects can duplicate.
3. Preserve platform permission prompts and existing credential handling. Request only the capability the feature requires, and avoid collecting device or user data as an incidental debugging convenience.
4. Test the meaningful lifecycle and layout cases on available targets. Include cold start, rotation or size changes where relevant, and explicit handling of failed persistence or stale cached data.

Return implemented behavior, actual device/runtime observations and remaining platform gaps. Simulator success does not prove hardware, distribution or background-execution support; keep those claims separate.

Content status: CONTENT_CANDIDATE. Copyright AreXoN Labs. License: MIT.
