# test_observation_load_test sealed (Stage 0 of Sol's follow-up plan, 2026-09-09)

Original entry from ### Joys · Ourverse · Zones in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim. Relative paths in the entry are relative to `docs/Agenda/Tasks/`. Historical status remains attributed to its original entry.

```text
- ✅ **`test_observation_load_test` sealed (Stage 0 of Sol's follow-up plan, 2026-09-09)** — done: `RealSaveTreeGuard` gained a `GuardCurrentRoot` tag for tests that never name a real `saves/worlds/...` file but still risk writing into the real tree via the default save root. New `TestSupport::hashDirectoryTree` proves `saves/zones`+`saves/homes` come back byte-identical after the guarded section, even wrapped in try/catch to prove it under exception. 21/21 checks pass. Same task doc.
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
