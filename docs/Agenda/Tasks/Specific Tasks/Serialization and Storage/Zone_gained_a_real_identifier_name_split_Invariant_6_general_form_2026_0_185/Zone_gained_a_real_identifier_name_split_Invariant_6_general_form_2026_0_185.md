# Zone gained a real identifier/name split (Invariant 6, general form, 2026-09-09)

Original entry from ### Joys · Ourverse · Zones in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim below. Relative paths in the original entry are relative to `docs/Agenda/Tasks/`. This record preserves the original status and evidence as recorded at the time; it does not independently reverify them.

```text
- ✅ **Zone gained a real identifier/name split (Invariant 6, general form, 2026-09-09)** — done, at Zach's explicit direction after seeing it live: `applyMatterFlatBuffer` was refusing entities across "3 live objects across Zones" all printed with the SAME name. Root cause: `zoneIdFromJson` (identifier-preferred) and `makeZoneFromJson` (name-preferred) disagreed about a Zone's stable id, so any record whose `identifier`/`name` fields differ — confirmed on disk for `saves/zones/Basic2DButtonZone/zone.json` — could never be recognized as already-live, minting a duplicate every load. `Zone` now has a real `_identifier` field distinct from `_name` (every existing single-string constructor call unaffected); `zoneIdFromJson` is now the one shared resolution both use. 10 tests in new `tests/zones/zone_identifier_name_split_test.cpp`; confirmed against the real `chess_app.json` too (26 zones/1,575 objects vs. 27/1,576 before — one fewer phantom duplicate). Same task doc.
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
