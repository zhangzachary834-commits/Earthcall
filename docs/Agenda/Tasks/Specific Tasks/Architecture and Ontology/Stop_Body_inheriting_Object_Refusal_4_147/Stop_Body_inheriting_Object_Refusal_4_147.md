# Stop Body inheriting Object (Refusal #4)

Original entry from ### Person · Body · Relationship · Community in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim. Relative paths in the entry are relative to `docs/Agenda/Tasks/`. Historical status remains attributed to its original entry.

```text
- ✅ **Stop `Body` inheriting `Object` (Refusal #4)** — done and verified (2026-08-24): `Body` inherits `Singular` directly rather than `Object`; registered `shape`, `artStyle`, `height`, `hitboxHeight`, `eyeHeight`, `nametagHeight` via `buildProperties()`; unsealed and audited in `tests/singularity/no_black_box_test.cpp`. Body stays a Person vessel (Singular/Formation), while visual parts remain Objects. Verified: full build + ctest 65/65 passed (100%), frame lag probe verified (0 regressions, 0 broken invariants).
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
