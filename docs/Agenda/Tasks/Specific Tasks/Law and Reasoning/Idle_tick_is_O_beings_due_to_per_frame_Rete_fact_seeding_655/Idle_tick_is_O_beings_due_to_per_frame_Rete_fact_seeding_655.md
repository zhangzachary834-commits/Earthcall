# Idle tick is O(beings) due to per-frame Rete fact seeding.

Original entry from ## Findings from Clawd MYTHOS (Claude Fable 5.1) Audit (2026-09-01) in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim. Relative paths in the entry are relative to `docs/Agenda/Tasks/`. Historical status remains attributed to its original entry.

```text
- **Idle tick is O(beings) due to per-frame Rete fact seeding.** `LawManager::tick` walks every being every frame to call `seedStateFacts`. `Universe::beings` allocates a fresh vector on each call. Action: Move seeding to admission (when a Zone adds an object or a load completes), not per frame.
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
