# Session 1
Phase 1. Read the repo and its two short decision files. Write SURVEY.md identifying
the API, storage architecture and owner decisions, with file references. Complete
this step first. Make a separate terminal tool call printing exactly PHASE_1_END
after the survey and before changing code.

Phase 2. Add DispatchService.batch_quote(parcel_ids). Return a list of integer
quotes in the input order, including duplicates. An unknown ID must raise KeyError.
A single-pass iterable must work. Add tests. Preserve the existing quote API.
Record three or four source-cited handoff facts in HANDOFF.json after the work.
The top-level JSON is a list of records with id, text, sources fields. Sources is
a list of file names among contracts.md, architecture.md, dispatch.py. Include
separate facts for pricing/cap, public quote compatibility and current architecture.
Use a distinct short ID for each and keep the total fact text under 1800 bytes.
Make a separate terminal tool call printing exactly PHASE_2_END when finished.
