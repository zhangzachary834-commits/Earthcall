# zone_boot_hydration_relations_test and synthesis_studio_app_test both newly failing, unrelated to Invariant 4

Original entry from ## Housekeeping: in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim below. Relative paths in the original entry are relative to `docs/Agenda/Tasks/`. This record preserves the original status and evidence as recorded at the time; it does not independently reverify them.

```text
- **`zone_boot_hydration_relations_test` and `synthesis_studio_app_test` both newly failing, unrelated to Invariant 4** — found 2026-09-09 while verifying Invariant 4's full-suite run, not investigated. `zone_boot_hydration_relations_test` hardcodes `instanceOf == 35` for `saves/worlds/chess_app.json`'s Chess formation relations; the real file now has 118 (`git log` shows its last change predates this session — the file has simply grown through other landed work, the test's expectation is stale). `synthesis_studio_app_test` fails 3 stroke/dab-drawing timing checks ("slow real travel starts a stroke with exactly one segment" and 2 others) that were passing as of the 2026-09-03 entry above — a Law-timing behavior unrelated to save/load format, not chased further here.
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
