---
name: specialist-incident-response
description: "Diagnose and contain a concrete service or data incident using the existing recovery path."
---

# Incident response

- Scope: The observed incident and authorized operational surface; prioritize preserving data and useful evidence over speculative cleanup.

1. Establish the symptom, affected users and first known failing boundary. Separate current observations from historical alerts and untested explanations. Identify which actions can worsen data loss or erase the cause.
2. Use the existing runbook and last known working procedure where conditions still match. Prefer a reversible containment step that addresses the actual failure; do not stop unrelated processes or change global configuration as a diagnostic shortcut.
3. Verify state before retrying an operation with uncertain effects. Reconcile acknowledgements, ownership and partial writes rather than assuming a timeout means nothing happened.
4. Apply the smallest justified repair, test recovery and watch the affected outcome. Preserve failure denominators and unresolved risk; service responsiveness alone may not establish data integrity.

Return the cause or current uncertainty, containment, recovery evidence and follow-up work. Repeated unsuccessful actions require a new observation or changed conditions before another equivalent attempt.

Content status: CONTENT_CANDIDATE. Copyright AreXoN Labs. License: MIT.
