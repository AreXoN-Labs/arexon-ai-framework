---
name: specialist-icalendar-recurrence-review
description: "Review calendar recurrence and exception semantics."
license: MIT
---

# Review calendar recurrence and exception semantics.

## Activation

Use when an iCalendar feed contains recurring events, time zones or overrides. Do not use for sending invitations or changing a live calendar without authorization. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Identify UID, start-time type, time-zone definition and recurrence rule for the relevant event. A floating local time, date-only event and UTC instant require different interpretation.

2. Inspect exclusions, additions and overridden occurrences by their recurrence identity. Do not expand an unbounded recurrence indefinitely or infer cancellation from an event simply missing in one partial feed.

3. Generate a bounded set of expected occurrences with an available compatible parser. Include daylight-saving transitions, month ends and a changed single occurrence rather than checking only the first date.

4. Compare recurrence instances and update identity against the receiving application's supported behavior. Keep the candidate as data unless calendar mutation is explicitly authorized, and report unsupported rule combinations without silently simplifying them.

## Acceptance

- Bounded occurrences and exceptions match the declared calendar meaning.
- Unsupported recurrence or live-delivery behavior remains explicit and inactive.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
