# Invariant 1 (scoped .ecmatter writer) — the actual reason the sidecar reached 1,441 entities (2026-09-09)

Original entry from ### Joys · Ourverse · Zones in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim below. Relative paths in the original entry are relative to `docs/Agenda/Tasks/`. This record preserves the original status and evidence as recorded at the time; it does not independently reverify them.

```text
- ✅ **Invariant 1 (scoped `.ecmatter` writer) — the actual reason the sidecar reached 1,441 entities (2026-09-09)** — done: `buildMatterFlatBuffer` gained an optional Zone-id scope (default = every live Zone, unchanged for the two call sites where the `.ecform` side ALSO embeds every live Zone — Save / Quick Save). The one call site that actually caused the bug — `loadState`'s "Legacy JSON splitter," minting a `.ecmatter` for a World for the first time — now scopes to exactly the Zone ids that World's own `zones`/`zoneRefs` name, not every Zone hydrated into `_zones` this session (boot hydration alone can pull in dozens). 4 tests in new `tests/zones/matter_scoped_writer_test.cpp`. Same task doc. Stage A (Invariants 1–3) is now complete; 4 (atomic generation commit), 5 (registered-property persistence audit), and 6 (identity-boundary validation) still open.
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
