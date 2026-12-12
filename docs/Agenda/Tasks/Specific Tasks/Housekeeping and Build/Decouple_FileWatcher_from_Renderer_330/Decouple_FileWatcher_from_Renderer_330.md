# Decouple FileWatcher from Renderer

Original entry from ### Modalities · integration · substrate in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim. Relative paths in the entry are relative to `docs/Agenda/Tasks/`. Historical status remains attributed to its original entry.

```text
- ✅ **Decouple FileWatcher from Renderer** — Minimum-Maximum Principle fix (2026-10-02): Remove hardcoded `.wgsl` and `currentRenderer().reloadShaders()` logic from FileWatcher. Hot-reload must be driven by the EventBus listening to `file-modified` events.
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
