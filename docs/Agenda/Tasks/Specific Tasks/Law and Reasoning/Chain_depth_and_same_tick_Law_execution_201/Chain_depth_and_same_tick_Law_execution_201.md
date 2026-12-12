# Chain depth and same-tick Law execution

Original entry from ### Time · Moment · Event in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim below. Relative paths in the original entry are relative to `docs/Agenda/Tasks/`. This record preserves the original status and evidence as recorded at the time; it does not independently reverify them.

```text
- Problem with kmaxchaindepth creates for Prophetic Rete and basic Law execution: chunks of the law are not going to fire on the tick. another law may assume it would fire on the same tick but a whole section may be truncated to operate on another tick. The state change anticipated by ahead-of-time and dynamic evaluation would be off after the limit because the other laws are reading for what happens this tick—it would produce false positives and false negatives. It'd also break multi-law systems where some laws are above the limit others are below and other laws are conditioned on the states the entire uneven system would write. Everything would have to be designed tediously around this just to accomodate laws written to react to other laws that happen to be truncated. - Zach
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
