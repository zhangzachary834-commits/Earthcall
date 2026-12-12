# A contentless WhileTrue law still costs a full sweep.

Original entry from ## Performance (opened 2026-08-24 by `tests/singularity/frame_lag_test.cpp`) in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim below. Relative paths in the original entry are relative to `docs/Agenda/Tasks/`. This record preserves the original status and evidence as recorded at the time; it does not independently reverify them.

```text
- ⚑ AUTHOR — **A contentless `WhileTrue` law still costs a full sweep.** The item above is the symptom; this is the shape. `LawManager::tick`'s continuous pass has no cheap "this law cannot do anything" test, so a declaration-only law is indistinguishable from a working one until the sweep finishes. A predicate over (no conditions AND no actions) would fix the class rather than the instance — but skipping application also skips the `law-applied` echo, which is a semantic change to every law, not a speedup. Zach's call.
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
