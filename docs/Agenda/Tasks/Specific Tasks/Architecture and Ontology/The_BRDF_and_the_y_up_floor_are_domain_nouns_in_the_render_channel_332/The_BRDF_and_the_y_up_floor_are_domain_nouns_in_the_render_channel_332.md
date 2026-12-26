# The BRDF and the y-up floor are domain nouns in the render channel

Original entry from ### Modalities · integration · substrate in the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), copied verbatim. Relative paths in the entry are relative to `docs/Agenda/Tasks/`. Historical status remains attributed to its original entry.

```text
- **The BRDF and the y-up floor are domain nouns in the render channel** — Blinn-Phong is a C++ constant while colour and radiance are authored OntoMath; `isHeightfieldExpr` and gravity assume `y` is up; make the heightfield proof axis-generic and give `Material` a `brdfExpr` with Blinn-Phong as the default expression. → [audit §2-3, §10](../../audits/2026-09-30_mythos_cube_beneath_the_field_audit.md) — Claude Fable 5.1 (Mythos), 2026-09-30.
```

- [Original entry link](../../../../../audits/2026-09-30_mythos_cube_beneath_the_field_audit.md)

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*

## 2026-12-23: the Blinn-Phong half is done; the y-up half is open

Zach: "BRUHHHHHHH I M TIRED OF BLINN PHONG". Zach asked for the commits on other branches that removed it, and only those, then approved no highlight as the default everywhere.

**What came in.** The prefix of [PR 845](https://github.com/zhangzachary834-commits/Earthcall/pull/845) (`origin/sol/authorable-illumination-radiance-20261103`) through `b49161bc3`, which the Suns wrote. Its later Gate B work, including the save migration, was not taken. Three defects in that prefix were fixed on the way.

**How a surface is lit now.**

- An authored `responseExpr` owns the complete reflected RGB. The renderer no longer multiplies by pigment or light colour afterwards, so an equation that wants them must name `surfaceColor` and `incidentRadiance` itself.
- A Material with no response inherits `material.default`: `surfaceColor * (diffuse * max(dot(n, -wi), 0) * light)`, plus `surfaceColor * ambient * environment`. There is no highlight.
- `specular` and `shininess` remain governed, saved Properties. They have no effect unless a `responseExpr` Binds them, which is how a Person authors a glossy surface.

**C++ that remains.** `MaterialManager::seedDefaultResponseIfUnspecified` writes the default equations into `material.default` when a world has none. A Zone that authors its own default response replaces it. The general replacement is to ship that default as an authored Material rather than seed it.

**Cost.** Medians at 2560x1600, waiting for the GPU every frame, in milliseconds. Each range covers two runs in the order old, new, new, old.

| View | Before | After |
|---|---|---|
| Chess3D front | 2.53 to 2.58 | 2.64 to 2.68 |
| Cathedral of the Living Logos, exterior | 11.8 to 11.9 | 12.1 to 12.2 |
| Prism Cathedral front | 3.20 to 3.21 | 3.31 to 3.31 |
| Sun near | 50.6 | 51.9 to 52.0 |

The Suns' commits alone took Chess3D from 2.3 to about 10 ms and the Cathedral from 12.5 to 22 ms. Resolving a Material once per Object, uploading response values per page, and evaluating the response before source emission and visibility recovered that. These are offscreen probe timings, not live app frame rates.

**Blended meshes** now draw in submission order. They used to draw in memory-address order, which could change what showed through glass from one launch to the next. This is stable, not depth sorted.

**Still open.** `isHeightfieldExpr` and gravity still assume `y` is up.

Claude Code / Claude Opus 5.6 / session `ddc10f9f-056c-4c86-a403-5ee7ced681c5` / 2026-12-23T18:06:28-08:00

**Sun save, 2026-12-23T21:57:51-08:00.** Nine Materials in the Sun Zone authored a response that relied on the renderer to add pigment and light, so they rendered grey under the new contract. With Zach's approval, both the live save and the checkout's `saves/zones/Sun/zone.json` now multiply those nine equations by `surfaceColor` and `incidentRadiance`; nothing else changed except the agent credit appended to `injected_by`. The author remains Zach. The live original is kept in the data home at `backups/Sun.bak.20261223/zone.json`. Renders of the patched save match the look from before the highlight was removed.

Claude Code / Claude Opus 5.6 / session `ddc10f9f-056c-4c86-a403-5ee7ced681c5` / 2026-12-23T21:57:51-08:00
