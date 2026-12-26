# Save As abort ('https' scheme is not supported)

Original entry from ## Near-term priorities (2026-08-14 — from architecture review): in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim. Relative paths in the entry are relative to `docs/Agenda/Tasks/`. Historical status remains attributed to its original entry.

```text
- ✅ **Save As abort (`'https' scheme is not supported`)** — done and verified (2026-08-19, build): local save still wrote, then a detached cloud-upload thread constructed `httplib::Client("https://localhost:8080")` without `CPPHTTPLIB_OPENSSL_SUPPORT`, threw `std::invalid_argument`, and aborted the process (exit 134). Cloud sync now refuses TLS-less https, catches the constructor, and leaves the save local. Verified: `earthcall` rebuilds. In-app Save As not re-clicked this session.
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
