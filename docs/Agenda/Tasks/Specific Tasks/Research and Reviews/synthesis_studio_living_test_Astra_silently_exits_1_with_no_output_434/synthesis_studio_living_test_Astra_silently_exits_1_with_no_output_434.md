# synthesis_studio_living_test (Astra) silently exits 1 with no output

Original entry from ## Housekeeping: in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim. Relative paths in the entry are relative to `docs/Agenda/Tasks/`. Historical status remains attributed to its original entry.

```text
- **`synthesis_studio_living_test` (Astra) silently exits 1 with no output** — found 2026-09-09, not investigated (unrelated to the matter-buffer work in progress at the time — the test is self-contained, its own docstring says "No real Zone store is read," and it never touches `ZoneManager`'s matter/legacy-splitter path). Its fixture `saves/worlds/synthesis_studio_living.json` exists, so the early `if (!exists) return 1;` isn't the cause; something later fails before its first `check()` prints, and `std::setbuf(stdout, nullptr)` rules out a buffering explanation. Needs its own look.
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
