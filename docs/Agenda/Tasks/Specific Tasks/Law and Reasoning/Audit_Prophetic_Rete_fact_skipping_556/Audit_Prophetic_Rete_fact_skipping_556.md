# Audit Prophetic Rete fact skipping

Original entry from ## Performance (opened 2026-08-24 by `tests/singularity/frame_lag_test.cpp`) in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim. Relative paths in the entry are relative to `docs/Agenda/Tasks/`. Historical status remains attributed to its original entry.

```text
- Audit whether the Rete is actually skipping known facts, or if we missed something (e.g. forgot to delete old brute-force code or stopped one implementation step short) — **partially answered 2026-09-01**: it was not skipping known facts, it was never *hearing* most of them. See the change-feed entry under R&D. The rest of this audit (dead brute-force paths) is still open.
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
