---
name: specialist-calendar-metric-alignment
description: "Align analytical periods across time zones, business calendars and daylight transitions."
license: MIT
---

# Calendar Metric Alignment

## Activation
- Use when metric values depend on calendar grouping or reporting cutoffs.
- Do not use for event-time watermarking inside a streaming processor.

## Procedure
1. Define the reporting timezone, business-day boundary and calendar source. Distinguish an instant from a local date and establish how source timestamps encode their timezone or offset; do not infer missing offsets from a machine default.
2. Translate raw event instants into the declared reporting periods before aggregating. Account for shortened or extended days, fiscal periods and incomplete current periods, and document whether revisions can move an event into a different published bucket.
3. Create fixtures around a daylight transition, month or year boundary and the reporting cutoff. Include ambiguous local times and missing timezone metadata; unsupported input must remain rejected or unresolved rather than being assigned a convenient date.
4. Compare totals before and after calendar mapping and explain any intentional exclusions. Report the calendar/version and period completeness with the metric so two charts cannot appear comparable while using different definitions of a day.

## Acceptance
- Boundary instants map to the expected reporting periods under a declared calendar and timezone.
- Aggregate totals reconcile, and ambiguous or incomplete periods remain explicitly qualified.

## Provenance
Record dataset and metric-definition versions, calculation scope and observed checks. Causal interpretations and unmeasured segments remain UNKNOWN; design references are inventory metadata, not copied procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
