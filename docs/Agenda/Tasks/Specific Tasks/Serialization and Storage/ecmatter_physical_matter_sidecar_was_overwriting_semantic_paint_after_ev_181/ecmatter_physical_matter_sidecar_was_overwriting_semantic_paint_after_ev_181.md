# .ecmatter physical-matter sidecar was overwriting semantic paint after every load (found by Sol, 2026-09-08)

Original entry from ### Joys · Ourverse · Zones in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim below. Relative paths in the original entry are relative to `docs/Agenda/Tasks/`. This record preserves the original status and evidence as recorded at the time; it does not independently reverify them.

```text
- ✅ **`.ecmatter` physical-matter sidecar was overwriting semantic paint after every load (found by Sol, 2026-09-08)** — done: `applyMatterFlatBuffer` ran after the JSON zone load and unconditionally overwrote `materialId`/`faceTextures`/`faceColors` from a FlatBuffer entity resolved by bare object id across every Zone at once, no ownership check — one authored world's `.ecmatter` had 382 duplicate bare ids. Those three fields are semantic/Material state already covered by the JSON path, so the matter buffer no longer reads or writes any of them. Same task doc as above.
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
