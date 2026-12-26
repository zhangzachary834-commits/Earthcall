# Optimize ActionNode branches while preserving nodes

Original entry from ## Performance (opened 2026-08-24 by `tests/singularity/frame_lag_test.cpp`) in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim. Relative paths in the entry are relative to `docs/Agenda/Tasks/`. Historical status remains attributed to its original entry.

```text
- Optimize ActionNode branches to collapse O(N) branches (where N is number of ops in teh branch) into jsut O(1). We'd still want to keep the original nodes available don't discard them but like they should be feeding a master node that can do the entire calculation in just one step so no need to traverse an entire branch.
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
