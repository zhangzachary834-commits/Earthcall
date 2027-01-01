# frame_lag_test cannot fail on a growth exponent

Original entry from ### Essential Singularity substrate in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim. Relative paths in the entry are relative to `docs/Agenda/Tasks/`. Historical status remains attributed to its original entry.

```text
- ✅ **`frame_lag_test` cannot fail on a growth exponent** — **done and verified (2026-08-26)**, as part of the item above (Phase 5). `judgeExponent` now prints `EXP-FAIL` and increments `gFailures` (a hard, machine-load-independent failure) when an exponent regresses past baseline + tolerance, rather than only ever printing `STANDING`. The ratchet-against-baseline behavior is unchanged for everything else.
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
