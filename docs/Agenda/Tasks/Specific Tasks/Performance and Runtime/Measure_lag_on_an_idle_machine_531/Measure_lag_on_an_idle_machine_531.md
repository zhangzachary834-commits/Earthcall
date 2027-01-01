# Measure lag on an idle machine

Original performance entry from the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), reproduced verbatim with its original status and evidence.

```text
- **Do not measure lag on a busy laptop.** The same tree, same binary, same world measured
  6 ms / 18.8 ms / 26 ms per frame and 1.4 s / 6.8 s / 28.8 s to load as this machine went
  from load average 7 to 93. A first draft of the audit reported the contended numbers as
  Earthcall's and had to be withdrawn. `frame_lag_test` now refuses to enforce or re-record
  a timing when the machine moves under it — but the same caution applies to any Person or
  agent eyeballing a frame rate.
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
