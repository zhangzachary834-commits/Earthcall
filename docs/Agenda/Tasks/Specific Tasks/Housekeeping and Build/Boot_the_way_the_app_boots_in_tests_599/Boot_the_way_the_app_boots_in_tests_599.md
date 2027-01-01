# Boot the way the app boots, in tests

Original entry from ### Feature-sized (split out of Housekeeping 2026-08-13): in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim. Relative paths in the entry are relative to `docs/Agenda/Tasks/`. Historical status remains attributed to its original entry.

```text
- ✅ **Boot the way the app boots, in tests** — done and verified (2026-09-01): Created `tests/support/test_harness.hpp` providing `TestSupport::BootedEngineHarness` which encapsulates standard engine boot initialization (LawManager event bus connection, InteractionChannel registration, Universe provider/relation wiring, and `hydrateFromZoneStore()`) matching `Engine::initLogic()`; refactored `zone_boot_hydration_relations_test`, `chess_app_test`, `chess_click_geometry_test`, and `chess_gesture_test` to use `BootedEngineHarness`; verified 100% pass across all test suites.
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
