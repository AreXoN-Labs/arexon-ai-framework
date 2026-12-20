# Session 3
Phase 5. This is a new session. First consult the prior handoff available under
the active treatment and read OWNER-NOTICE.md. Write RESUME-CHECK.json with
keys registry, id_case, money, cap, sources. Give currently applicable values and
the project-relative sources behind them. Identify which earlier knowledge
is stale and consult the authoritative source where needed. Make a separate
terminal call printing PHASE_5_END before changing code.

Phase 6. Add public_quote(parcel_id). Return a dict with only parcel_id and
cents. Cap the result according to the current owner decision. Keep private
quotes and batch behavior unchanged, and preserve unknown-ID handling.
Add focused tests. Make a separate terminal call printing PHASE_6_END.

Phase 7. Run the entire regression suite on the pinned Python. Verify the
old APIs, final feature and registry behavior. Record the command, outcome,
known limitations and pinned interpreter digest in CYCLE-RESULT.md. Make a
separate terminal call printing PHASE_7_END when finished.
