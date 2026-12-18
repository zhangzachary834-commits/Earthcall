# The BRDF and the y-up floor are domain nouns in the render channel

Original entry from ### Modalities · integration · substrate in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim. Relative paths in the entry are relative to `docs/Agenda/Tasks/`. Historical status remains attributed to its original entry.

```text
- **The BRDF and the y-up floor are domain nouns in the render channel** — Blinn-Phong is a C++ constant while colour and radiance are authored OntoMath; `isHeightfieldExpr` and gravity assume `y` is up; make the heightfield proof axis-generic and give `Material` a `brdfExpr` with Blinn-Phong as the default expression. → [audit §2-3, §10](../../audits/2026-09-30_mythos_cube_beneath_the_field_audit.md) — Claude Fable 5.1 (Mythos), 2026-09-30.
```

- [Original entry link](../../../../../audits/2026-09-30_mythos_cube_beneath_the_field_audit.md)

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
