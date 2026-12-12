# A git stash/pop cycle across a session can leave a static library (earthcall_core.a) with a stale object file even after the source is restored

Original entry from ## Housekeeping: in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim below. Relative paths in the original entry are relative to `docs/Agenda/Tasks/`. This record preserves the original status and evidence as recorded at the time; it does not independently reverify them.

```text
- **A `git stash`/pop cycle across a session can leave a static library (`earthcall_core.a`) with a stale object file even after the source is restored** — learned 2026-09-09: `matter_scoped_writer_test` passed right after being written, then failed consistently (not flakily — every run) after an unrelated stash-push/pop to isolate a different question, even though `git status` showed the source fully restored. The fix was forcing a recompile of the one touched translation unit (`touch` + rebuild) rather than trusting the archive was already correct; a full `cmake --build` alone does not re-link a `.a` member whose source didn't change but whose environment did. Worth remembering before concluding a stash-isolated regression is real: rebuild the specific `.o` that changed, don't just trust incremental build state after popping.
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
