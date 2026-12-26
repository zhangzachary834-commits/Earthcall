# Restore Legacy 3D Create Tool & Author Law Version

**Status**: Completed and verified (2026-08-13)  
**Related**: `Tool::ShapeGenerator3D`, `CreationChannel`, `saves/tests/shape_generator_3d_law.json`, `Engine.cpp`

## Summary of Implementation
- Restored `Tool::ShapeGenerator3D` as a developer ImGui panel ("Developer: 3D Create Tool") that spawns directly through `CreationChannel` placement/shape/color fields, bypassing `Law::applyTo`.
- Spawned objects receive an `authored-by` relation marking `CreationChannel` as author via `Law::recordProvenance` (leveraging its standing as a registered First Mover, `isFirstMover() == true`).
- Authored separate Law version ("Tool: Shape Generator 3D", verified in `basic_cube_law_test.cpp`), seeded as `saves/tests/shape_generator_3d_law.json` and verified through the save/load pipeline.
- Law activation is bound to edge-triggered `L` key (`active3DMode`) rather than an ImGui button to prevent dual-firing.
- Resolved pre-existing bug: initialized `Engine::_lawManager`, `_player`, `_camera`, `_mouseHandler`, and `_keyboardHandler` in `Engine::initLogic()` to prevent null-pointer dereference at startup.


## Preserved Agenda entry 590

The original entry below is preserved verbatim from the Agenda snapshot; its relative paths use the `docs/Agenda/Tasks/` base. Historical status and evidence are as originally recorded.

```text
- ✅ **Restore legacy 3D create tool & author Law counterpart** — done and verified (2026-08-13): Restored `Tool::ShapeGenerator3D` in ImGui as First Mover (`CreationChannel`); authored Law version (`saves/tests/shape_generator_3d_law.json`) activated by `L` key; fixed `Engine::initLogic()` null dereference. See [Specific Tasks/Interaction and Interface/Legacy_3D_Create_Tool_Restoration/Legacy_3D_Create_Tool_Restoration.md](Specific%20Tasks/Interaction%20and%20Interface/Legacy_3D_Create_Tool_Restoration/Legacy_3D_Create_Tool_Restoration.md).
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
