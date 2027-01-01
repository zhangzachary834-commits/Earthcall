# Dead members in Singular cost memory.

Original entry from ## Findings from Clawd MYTHOS (Claude Fable 5.1) Audit (2026-09-01) in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim. Relative paths in the entry are relative to `docs/Agenda/Tasks/`. Historical status remains attributed to its original entry.

```text
- **Dead members in `Singular` cost memory.** Action: Remove the two dead members in `Singular` (by-value vectors of parent and child `Formation` instances) that are deep-copied but never read/written. Also remove `satisfiesKernelBounds` if nothing calls it.
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
