# Save round-trip stress testing

Original entry from ## Near-term priorities (2026-08-14 — from architecture review): in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim below. Relative paths in the original entry are relative to `docs/Agenda/Tasks/`. This record preserves the original status and evidence as recorded at the time; it does not independently reverify them.

```text
- Stress test the loop preexisting save file -> zone changes in world -> save -> new save file with both the preexisting state. Binary is very hard to read/write to deliberately manipulate—it's not like json where you know exactly where to inject new binary. If only the initial save process understood the meaning of the binary then future saves can't add anything new without corrupting it on all loop on all sorts of edge cases (if there are edge cases)
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
