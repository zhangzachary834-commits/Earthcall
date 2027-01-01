# Register authority, authors, targets, and isFirstMover on Law as Kernel-tier read-only properties (2026-11-05)

Original entry from ### Law · Kernel · Governance in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim. Relative paths in the entry are relative to `docs/Agenda/Tasks/`. Historical status remains attributed to its original entry.

```text
- ✅ **Register `authority`, `authors`, `targets`, and `isFirstMover` on `Law` as Kernel-tier read-only properties (2026-11-05)** — registered as read-only `ComputedProperty` getters on `Law` with zero setters; added to `TransferPolicy` `Tier::Kernel` so writes refuse with `ReadOnly` and set-to-set transfer cannot forge them; witnessed by MetaLaw condition tests in `law_model_test.cpp`. → [audit §1, §7, §9](../../audits/2026-09-24_mythos_ungoverned_governor_audit.md)
```

- [Original entry link](../../../../../audits/2026-09-24_mythos_ungoverned_governor_audit.md)

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
