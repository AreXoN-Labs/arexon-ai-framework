---
name: specialist-flutter-platform-channels
description: "Define bounded Flutter platform-channel contracts. Use when Flutter code exchanges messages with native plugins through platform channels."
license: MIT
---

# Define bounded Flutter platform-channel contracts

## Activation

Use when Flutter code exchanges messages with native plugins through platform channels. Do not use for assuming channel metadata qualifies an untested native plugin or platform.

## Procedure

1. Inspect the channel name, codec and supported method shapes on both Dart and native sides. Define optional values and numeric ranges explicitly instead of assuming every language represents them identically.

2. Keep request identity and reply completion clear. Each supported invocation must complete once with a result or structured failure, and missing native handlers must remain distinguishable from a valid null result.

3. Observe platform thread requirements and event-subscription cleanup. Bound queued messages and stop native event producers when the owning listener is cancelled where the plugin contract requires it.

4. Exercise codec fixtures and a real supported platform host separately when available. Include unknown methods, malformed arguments and cancellation without relabeling mock channel success as native integration success.

## Variant and failure path

A native callback can arrive after a Dart listener has been replaced. Tie delivery to the active subscription identity and test cancellation followed by resubscription so an old producer cannot update the new consumer silently.

## Acceptance

- Messages round-trip with the declared types and one terminal outcome per method call.
- Mock and native evidence are separate, and event teardown cannot leak stale cross-platform deliveries.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
