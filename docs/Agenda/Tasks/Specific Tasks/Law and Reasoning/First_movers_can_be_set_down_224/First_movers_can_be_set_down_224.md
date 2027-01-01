# First movers can be set down

Original entry from ### Law · Kernel · Governance in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim. Relative paths in the entry are relative to `docs/Agenda/Tasks/`. Historical status remains attributed to its original entry.

```text
- ✅ **First movers can be set down** — done and verified (2026-08-18): `Law::enabled` now actually stops first-mover *actuation* (`LocomotionChannel::step`, CreationChannel's developer spawn). `@locomotion-channel.enabled` / `@creation-channel.enabled` are registered. Save persists only `firstMoverEnabled` (slug → bool), never the channel's C++. Law Graph checkbox + metalaw both work; reload restores the gate. Kernel guards (infrasound, Person body) are not this switch. Verified: `law_persistence_test` section 8; `channel_paths_test` 261/0; `no_black_box_test` 181/0.
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
