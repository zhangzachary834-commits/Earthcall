# Chess frame budget witness

Original performance entry from the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), reproduced verbatim with its original status and evidence.

```text
- **The chess frame is slightly over budget, and that is all.** 35 objects, 36 laws: the
  simulation half medians **6.0-7.1 ms** on an idle machine in Debug `-O0` against a 5.5 ms
  aspiration (`Zone::update` 4.3-5.0 ms vs 3.0; `LawManager::tick` 1.8-2.1 ms vs 2.0). No
  hitching (p95 ≈ median), no drift, and the world opens in 1.4-2.1 s. At 35 objects the
  quadratic above has not yet had room to hurt. Low priority on its own; it goes away with
  the item above.
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
