# 382 duplicate bare object ids in .ecmatter sidecars — structural fix (Sol's Invariants 2/3, 2026-09-08)

Original entry from ### Joys · Ourverse · Zones in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim. Relative paths in the entry are relative to `docs/Agenda/Tasks/`. Historical status remains attributed to its original entry.

```text
- ✅ **382 duplicate bare object ids in `.ecmatter` sidecars — structural fix (Sol's Invariants 2/3, 2026-09-08)** — done: `Entity` gained an append-only `owner_identifier` field; matter is now resolved and applied by composite `(owner, id)` address via a two-pass resolve-then-refuse-on-collision, never last-record-wins. A stale `owner_identifier` (object legitimately moved, e.g. `loadTestObservation`'s re-parenting) falls through to safe bare-id resolution rather than refusing outright. 9 tests in `matter_semantic_precedence_test.cpp`. Same task doc.
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
