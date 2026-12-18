# One Person-facing creation path, end-to-end

Original entry from ## Near-term priorities (2026-08-14 — from architecture review): in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim. Relative paths in the entry are relative to `docs/Agenda/Tasks/`. Historical status remains attributed to its original entry.

```text
- **One Person-facing creation path, end-to-end**: Prove full loop (Law fires → object exists → save → reload → re-target by stable identifier) using Shape Generator 3D law seed (`saves/tests/shape_generator_3d_law.json`). **Blocked on the 2026-08-18 audit** ([SHAPE_GENERATOR_LAW_AUDIT_2026-08-18.md](../../audits/SHAPE_GENERATOR_LAW_AUDIT_2026-08-18.md)): the booted law fires at the origin because nothing calls `updatePlacement` once L arms it; loading the seed adds a second law (`law-3`) that double-spawns. Fix order is in the audit §4.
```

- [Original entry link](../../../../../audits/SHAPE_GENERATOR_LAW_AUDIT_2026-08-18.md)

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
