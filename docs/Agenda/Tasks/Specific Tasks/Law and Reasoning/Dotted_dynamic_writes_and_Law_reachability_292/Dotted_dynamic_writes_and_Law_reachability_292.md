# Dotted dynamic writes and Law reachability

Original entry from ### First Movers in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim below. Relative paths in the original entry are relative to `docs/Agenda/Tasks/`. This record preserves the original status and evidence as recorded at the time; it does not independently reverify them.

```text
- ✅ *(Fixed 2026-09-15 by `1468d7bc` "prove dotted dynamic writes wake laws"; guarded by `tests/law/dynamic_property_reachability_test.cpp`, which writes `image.pixelWidth` and `region.tint`. Original bullet follows.)* **Phase 2 `PropertyPath` rewrite makes laws deaf to dotted dynamic writes** — partially fixed 2026-09-14 (component writes on single-segment keys now wake laws), but re-measured after the patch every **dotted** key is still deaf (`image.pixelWidth`, `region.tint.g`) because both announce branches derive the name from path segments instead of the resolved dynamic key; fix, probe table, and the Phase 3 hold are on the intercom thread `OntoMath_Image_Ingestion_Phase_1_Update.md`.
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
