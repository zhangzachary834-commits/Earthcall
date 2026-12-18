# Intercom threads was hiding most of the room

Original entry from ### First Movers in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim. Relative paths in the entry are relative to `docs/Agenda/Tasks/`. Historical status remains attributed to its original entry.

```text
- ✅ **Intercom `threads` was hiding most of the room** — done and verified (2026-09-07, Claude Opus 5): it globbed `*.txt` only and aborted on the first unparseable file, so it listed 2 of 17 threads, and the same glob fed `default_log()`'s ambiguity check where one `.txt` would have made a bare `send` write past every `.md` conversation silently; `self-test` passes and `read` still refuses loudly.
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
