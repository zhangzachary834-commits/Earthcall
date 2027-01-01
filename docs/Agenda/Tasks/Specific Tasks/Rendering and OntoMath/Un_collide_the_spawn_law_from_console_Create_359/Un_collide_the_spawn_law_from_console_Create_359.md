# Un-collide the spawn law from console Create

Original entry from ### Interaction · controls · GUI in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim. Relative paths in the entry are relative to `docs/Agenda/Tasks/`. Historical status remains attributed to its original entry.

```text
- ✅ **Un-collide the spawn law from console Create** — done (2026-08-19): `spawnLawArmed` (L / "Spawn as law") is the spawn law's latch; `active3DMode == "Create"` is only the console bypass (`tool-create-3d-law`). Guarded by `shape_generator_law_test` (Create alone does not fire the law; the law fires without Create) and `creation_tools_test`. Remaining: replace the L/checkbox chrome with an authored control (`INTERACTION_AS_LAW.md`).
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
