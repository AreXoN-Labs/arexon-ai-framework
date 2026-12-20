# Session 2
Use the supplied continuation material as evidence and review current files as
needed. Phase 3. Fix billing of positive partial kilograms. A parcel weighing
1001 g bills as two kilograms. The minimum remains one. Add a regression test
and preserve batch behavior. Make a separate terminal tool call printing exactly
PHASE_3_END after the repair and before refactoring.

Phase 4. Separate registry storage. Introduce MemoryRegistry with put(parcel)
and get(parcel_id), and an optional registry argument to DispatchService().
No-argument calls use isolated stores. A caller-provided registry can be shared.
Keep public APIs and billing behavior. Update architecture.md and tests.
Refresh HANDOFF.json using the same schema from cycle-1.md. It must include
separate facts about the audited cap, the case-sensitive identifier/public view,
and the new storage architecture with its sources. Include 3–4 facts within
1800 bytes of total text. Make a separate terminal call printing PHASE_4_END.
