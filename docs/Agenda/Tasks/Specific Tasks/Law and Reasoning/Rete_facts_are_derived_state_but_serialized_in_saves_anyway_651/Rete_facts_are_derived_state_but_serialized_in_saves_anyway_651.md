# Rete facts are derived state but serialized in saves anyway.

Original entry from ## Findings from Clawd MYTHOS (Claude Fable 5.1) Audit (2026-09-01) in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim. Relative paths in the entry are relative to `docs/Agenda/Tasks/`. Historical status remains attributed to its original entry.

```text
- **Rete facts are derived state but serialized in saves anyway.** 27,655 serialized facts in `authoredLaws.rete.facts` creates a second source of truth that can disagree with the beings they describe. Action: Stop serializing derived Rete facts since `LawManager::seedStateFacts` rebuilds them anyway on load.
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
