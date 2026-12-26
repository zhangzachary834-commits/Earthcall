# Invariant 4 (atomic generation commit, 2026-09-09)

Original entry from ### Joys · Ourverse · Zones in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim below. Relative paths in the original entry are relative to `docs/Agenda/Tasks/`. This record preserves the original status and evidence as recorded at the time; it does not independently reverify them.

```text
- ✅ **Invariant 4 (atomic generation commit, 2026-09-09)** — done: `.ecform`/`.ecmatter` now share a content-addressed `snapshotId` (matter's own SHA-256), with the root recording that id plus hash/byteLength/schemaVersion under `matterGeneration`. Matter is written+flushed under its generation name before the root's own atomic-rename commit; the superseded generation is deleted only after the new root lands. A root naming a generation that's missing, truncated, hash-mismatched, or from a newer schema than this build understands refuses to hydrate matter — logged, no crash, nothing else mutated — rather than silently re-migrating. Legacy fixed-name saves (no `matterGeneration` key) are unaffected. Scoped to `saveState`/`saveStateWithLog` only, per Sol's own "A-C reviewable independently." 18 checks in new `tests/zones/matter_generation_commit_test.cpp`; updated 2 existing tests (`substrate_split_test`, `save_roundtrip_test`) that had hardcoded the old fixed `.ecmatter` name. Same task doc. Stage B done; 5 (registered-property persistence audit) and 6 (identity-boundary validation) still open, plus Invariant 3's stronger "detached whole-load transaction" form (Stage C).
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
