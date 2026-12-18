# Formal logic negation for Laws

Original entry from ### Law · Kernel · Governance in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim. Relative paths in the entry are relative to `docs/Agenda/Tasks/`. Historical status remains attributed to its original entry.

```text
- ✅ Add NOT operator for condition nodes and action nodes if we don't have that already. We want everything in formal logic. - Zach *(Already exists for conditions: `ConditionNode::Kind::Not = 5`, beside `All`/`Any`, in `src/ZonesOfEarth/AuthorsOfLaw/ConditionModel.hpp:31`; actions branch on conditions, so negation reaches them through `If`. Checked 2026-09-24.)*
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
