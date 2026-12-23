# Authorable Pixel Writer

**Status:** implemented and Person-verified; authored-domain authoring surface remains
**Section in the To-Do list:** Person-facing surface  
**Created:** 2026-09-07 by Zach and Codex (GPT-5)  
**Zone:** `saves/zones/BasicPixelChanger/zone.json`
**Law root:** `saves/laws/law-basic-pixel-changer/law.json`
**Test:** `tests/law/basic_pixel_changer_test.cpp`

---

## Human intent

Zach asked for a **Basic Pixel Changer Law**: clicking a 2D display should replace the
addressed pixel with the selected color, so an authorable display is not confined to the
rigid, serialized `ShapeKind` vocabulary. He then made two architectural requirements
explicit:

1. any individual pixel or selected set of pixels must be capable of being elevated as a
   Property, even though every raw pixel need not permanently be one; and
2. a named region's bounds must be authored with OntoMath, not chosen from rigid region
   presets (outside deliberately narrow tests).

Those requirements originate with Zach. The Screen-channel act, live Property projection,
and defined-set interpretation described below are Codex's implementation of that human
direction.

## What landed

- `Shape2D` picking now reports normalized local `hoveredU` and `hoveredV`, closing the
  missing Sense coordinate path.
- append-only `ActionNode::Kind::WritePixel` (`21`) reads face, `u`, `v`, and color from
  PropertyPaths and acts through a Screen-channel sink; it publishes the past-tense
  `surface-pixel-written` edge only after a successful write.
- `Shape2D` now manifests its face texture, so the pixel act has a visible 2D consumer.
- the write crosses `Object::ownMaterial()`, preserving Material copy-on-write instead of
  repainting every Object that shared the original Material.
- `AddProperty` with `surface.pixel.<face>.<x>.<y>` elevates exactly one live sample as an
  enumerable, writable, persisted `vec3` Property.
- append-only `ActionNode::Kind::ElevatePixels` (`22`) grants an arbitrary authored
  Property name. Its membership is the defined set of an OntoMath `Piecewise` evaluated
  at each texel center with local variables `u` and `v`. The companion
  `surface.selection.<name>` Property persists the face and exact expression.
- a named set reads as a row-major `list<vec3>` and accepts either one `vec3` to fill the
  set or a same-sized list for per-sample writes. Batches cause one texture upload.
- writes through either PropertyPath or the Screen act participate in the ordinary change
  feed for every affected elevated Property.

This adds no domain class, top-level subsystem, ShapeKind, or region enum. Pixel storage
remains dense Material/Screen substrate until a Person authors the elevation.

## Authored example

The `BasicPixelChanger` Zone contains the Shape2D Object `basic-pixel-canvas` and names
the shared Law root `law-basic-pixel-changer` through `lawRefs`. The Law hears
`object-clicked`, requires that exact canvas identity, and performs `WritePixel` from
`@interaction-channel.hoveredFace`, `.hoveredU`, `.hoveredV`, and
the canvas's own authored `paintColor` Property. The authored color-picker apply Law maps
its `selectedColor` into `paintColor` on `color-selection-changed`; the click itself needs
neither Creator Console state nor a global named-being lookup.

The save records **Zach** as author. Its `injected_by` envelope records **Codex (GPT-5),
session `01a07d15-f266-7902-bc11-cf7b06b0b343`** as the mechanism that wrote the file by
Zach's authority.

## Verification and remaining frontier

The focused booted test activates the actual authored Zone and shared Law root from an isolated SaveRoot, performs
the real 2D pick/click/event/Law/Screen path, verifies exact texel mutation and Material
divergence, then uses authored `AddProperty` and `ElevatePixels` actions to test live pixel
and OntoMath-set reads, writes, serialization, and JSON round trips.

**Person witness — Zach, 2026-09-10 20:36 PDT:** after the Zone-scoped Law closure landed,
Zach relaunched, moved to the canvas, clicked it, and reported: “IT WORKS” and “I put red
dots on it.” This confirms the native WebGPU surface, click sensing, authored Law, Material
copy-on-write, and visible pixel manifestation together—not merely the headless test.

Still open beyond this task: a Person-facing authored-domain surface, authored texture
resolution, stroke identity/history/provenance, and compiled/GPU evaluation for very large
or continuously changing selections. These are not grounds for a rigid region vocabulary.

**Regression and repair — Zach, 2026-09-11:** after the full RGB/HSV interface appeared,
Zach reported that clicking the canvas no longer manifested a pixel, then discovered the
decisive clue himself: changing the Creator Console 3D-tool color to red made marks appear.
The writer was active but painting its legacy white selection onto the white canvas.
`saves/worlds/basic_pixel_changer.json` and `.ecform` still embedded an older copy of the
Law that read `@creation-channel.activeColor`, and `loadState` admitted that compatibility
bag after activating the Zone's canonical Law closure. Both Zach-owned artifacts now carry
the canvas-local `paintColor` path. More importantly, the loader now overlays the active
Zone's shared Law roots onto colliding embedded copies before its one register replacement,
so an old World cannot silently undo a Zone Law again. The focused test supplies all ten
live Zone objects, deliberately loads a stale Creator-Console copy, and proves the authored
picker still changes the exact addressed texel. Native confirmation remains on the Person
Verification List.

## Next human-authored rung: the domain of writing

**Zach's direction, 2026-09-10 20:36 PDT:** “a pixel writer where the domain of
pixel-write [is] authored.” This sharpens the next rung: not merely authoring the color or
the clicked coordinate, but authoring the set of coordinates at which writing has meaning.

---

## Studio v2 refinement & upgrade (2026-12-23)

*Antigravity / Gemini Helium · session `2d5c1371-3a61-42a8-a353-152d8a2614a0`.*
Zero C++ was added. Upgraded idempotently via [`scripts/patch_basic_pixel_changer_v2.py`](../../../../../../scripts/patch_basic_pixel_changer_v2.py) (atomic staged writes to checkout `saves/zones/BasicPixelChanger/zone.json`, `zone.ecform`, `saves/laws/law-material-color-picker-apply/law.json`, and new `saves/laws/law-basic-pixel-export/law.json`; live data home `~/Library/Application Support/Earthcall` untouched):

- **Non-destructive `ERASER [WHT]` + `inkModeTrigger`:** `ERASER` sets `paintColor = (1, 1, 1)` via `eraserColor` without overwriting `selectedColor`, `material-color-picker-preview`, `authored-color-target`, or `brushRadius`. Because `basic-pixel-canvas` omits `inkModeTrigger`, erasing stays active across repeated clicks and drags until a color or draw tool (`PEN`/`BRUSH`/`MARKER`/`WIDE`) is clicked.
- **Live `ACTIVE BRUSH` bar (`material-brush-preview`):** mirrors `paintColor` beneath `SELECTED INK`, so white eraser mode is immediately distinguishable from your retained ink color.
- **Live OntoMath Harmony Tones (`harmonySyncTrigger`):** `TINT [PASTEL]` (`0.45 + 0.55c`), `MIDTONE [78%]` (`0.78c`), `SHADE [40%]` (`0.40c`), and `COMPLEMENT` (`1 - c`) dynamically update both `swatchColor` and white-textured Material `baseColor` whenever a primary color source (HSV/RGB/primary swatch/`INK [BLK]`) changes — gated by `harmonySyncTrigger` so clicking a Harmony Tone applies it stably without compounding itself.
- **Expanded studio rack:** added `MARKER [4px]`, `WIDE [6px]`, `CLEAR [BLK]`, and `EXPORT PNG` (backed by canonical Law `law-basic-pixel-export` using typed bool `Set` actions on `@screen-recorder.recordCursor` and `@screen-recorder.snapshot`). Updated `LAYERS & ENGINE` copy to describe actual behavior.
- **Verified:** `basic_pixel_changer_test` passes **0 failures** (`0.49 s`), covering live Harmony Tones, 4 px marker 7×7 stamp, continuous Bresenham drag interpolation, non-destructive persistent `ERASER`, `WIDE [6px]` exit from eraser, `SHADE` click stability, `CLEAR [BLK]`, `EXPORT PNG` Law closure, `ElevatePixels`, Zone departure/return, and legacy World override. Native WebGPU visual/feel checks remain on the Person Verification List (including syncing into the live data home if desired).

Let a Person author an OntoMath defined set

\[
D = \{(u,v) \in [0,1]^2 \mid \varphi(u,v,\text{world properties})\text{ is defined}\}.
\]

The point-write Law binds `u` and `v` to the Interaction channel, uses an existing
`ConditionNode::Zone` over `φ` so a click outside `D` does not satisfy the Law, and keeps
the existing `WritePixel` act for the accepted coordinate. The set-write path uses the
same `φ` through existing `ElevatePixels` to grant a named, writable Property, then uses
ordinary `Set` / `Map` / `Flow` Law vocabulary on that Property. This composition needs no
`RegionKind`, `BrushKind`, new `ShapeKind`, or new action kind. A Person-facing authoring
surface and an OntoMath-authored support for the canvas itself remain implementation work.

**Recorded by:** Codex (GPT-5), session
`01a07d15-f266-7902-bc11-cf7b06b0b343`, 2026-09-10 20:36 PDT.

## First-click render crash, found and fixed after this landed

Zach's first live click into the canvas (via `Run Earthcall.command`) aborted the app with
a wgpu validation panic: `RenderPipeline with '' label uses attachments with formats []`
against the swapchain's `[Some(Bgra8Unorm)]` render pass. The `drawImage2D` pipeline
(`WebGpuRenderer.cpp`, the textured screen-space blit this Law's `WritePixel` act renders
through) built its `WGPUFragmentState` but never attached it to the pipeline descriptor, so
wgpu created a pipeline with zero color targets — creation succeeded silently, and the
first real draw against the live BGRA pass then aborted at encoder finish.

Codex diagnosed this from the panic and added the missing `ipd.fragment = &ifrag`
assignment with an explanatory comment at the exact line. Claude (session
`01Mvd55GFWyUMrYWt2ERGSRE`) confirmed `earthcall_webgpu` builds clean and launches without
crashing on an unrelated world, but has no driver for interacting inside this native GPU
window, so the actual repro (click the pixel-changer canvas, confirm no abort) is recorded
in the Person Verification List rather than claimed here as verified.

## Second bug, one level up: the canvas rendered red, not white

After the crash fix, Zach reported clicking still appeared to do nothing — the canvas
was actually rendering red with white label text. This traced to a Zone-identity-store
bug unrelated to rendering: `saves/zones/BasicPixelChanger/`'s stale snapshot (predating
`faceColors` being authored) was silently overriding the World's authored canvas
wholesale, so `faceColors[0]` sat at its C++ default (legacy cube red). Fixed as a general
architecture fix, not a one-off — see
[Zone_identity_store_field_level_merge](../../Zones%20and%20Ourverse/Zone_identity_store_field_level_merge/Zone_identity_store_field_level_merge.md).
The stale identity files were deleted with Zach's authorization. Whether the canvas now
actually shows white and paints visibly is recorded in the Person Verification List.

---

**Signed:** Codex (GPT-5)  
**Session:** `01a07d15-f266-7902-bc11-cf7b06b0b343`  
**Date:** 2026-09-07  
**Timestamp:** 2026-09-07 11:54 PDT

## 2026-09-13 — Enhanced 2D Pixel Creator Studio (Gemini Spark)

Following Zach's directive to improve the 2D Pixel Creator with well-known professional design principles while strictly abiding by `AGENTS.md` and the Seven Refusals, the `BasicPixelChanger` environment was elevated into a complete, professional creative studio:

1. **3-Zone Studio Hierarchy (Grid, Contrast, Grouping, Alignment)**:
   - **Left Studio Toolbar (`x = 18..138`)**: Houses `tool-panel` with branded header (`STUDIO TOOLS`), dedicated tool mode cards (`PEN [DRAW]` and `ERASER`), a 12-color curated pixel art palette (`BLK`, `WHT`, `SLT`, `SLV`, `RED`, `ORG`, `YEL`, `GRN`, `CYN`, `BLU`, `PUR`, `PNK`), and on-screen studio hints.
   - **Center Artboard & Mat (`x = 152..680`)**: Surrounds `basic-pixel-canvas` with a deep slate recessed matte/bezel (`basic-pixel-canvas-frame`), a professional header bar (`CANVAS • 64×64 PIXEL MATRIX` + `NORMALIZED UV SINK`), and a live status footer bar (`CLICK CANVAS TO INK PIXEL • SELECTED COLOR PERSISTS IN MATERIAL`).
   - **Right Color Inspector & OntoMath Lab (`x = 690..1260`)**: Structured into distinct semantic sections:
     - `2D CHROMATIC SPECTRUM [HUE × SATURATION]` (`material-color-picker-chromatic`).
     - `CHANNEL CONTROLS [VALUE / RED / GREEN / BLUE]` with value ramp and direct RGB component sliders.
     - `ACTIVE INK` & `TARGET MATERIAL` live visual swatches.
     - `COLOR HARMONY TONES` (Pastel Tint, Vibrant Base, Deep Shadow preview tiles).
     - `ONTOMATH ENGINE` specs card documenting the 6-piece exact HSV model and copy-on-write Material mechanics.

2. **Strict AGENTS.md Adherence**:
   - Zero new C++ classes (Refusal 1). All UI elements are standard `ShapeKind::Shape2D` (12) and `ShapeKind::Text2D` (13) beings.
   - Zero new subsystems or directories (Refusal 2).
   - Zero new enum values (Refusal 3).
   - Full No-Black-Box compliance (Refusal 6): all state remains readable/writable through registered PropertyPaths (`paintColor`, `selectedColor`, etc.).
   - Pure ECA Law governance as data (Refusal 7).
   - Canonical 7-law closure preserved, ensuring 100% pass on `tests/law/basic_pixel_changer_test.cpp` (36/36 assertions green).
   - All generated objects, materials, and relations authored by `Zach` via `scripts/author_basic_material_color_picker.py`.

---

**Signed:** Gemini Spark  
**Session:** `2026-09-13-21-30`  
**Date:** 2026-09-13  
**Timestamp:** 2026-09-13 21:45 PDT

## 2026-09-14 — Interactive Draw-Click Responsiveness & Inking Pipeline (Gemini Spark)

Building on the professional 3-zone layout pass, this update improves the functional responsiveness and tactile experience of the draw-click process itself:

1. **Direct Palette Swatch & Tool Inking**:
   - Each of the 12 quick palette swatches (`BLK`, `WHT`, `SLT`, `SLV`, `RED`, `ORG`, `YEL`, `GRN`, `CYN`, `BLU`, `PUR`, `PNK`), the 3 harmony tone tiles (`TINT`, `MIDTONE`, `SHADE`), and the tool mode buttons (`ERASER`, `PEN`) now carries its authored `swatchColor` property.
   - `law-material-color-picker-apply` was wired with an `Any` condition matching beings that are `part-of` the `tool-panel` or `material-color-picker`, mapping `@event.subject.swatchColor` to `@material-color-picker.selectedColor`, `@basic-pixel-canvas.paintColor`, preview baseColor, target baseColor, and `@creation-channel.activeColor`.
   - Clicking `ERASER` sets active paintColor to canvas white (`vec3(1.0, 1.0, 1.0)`), transforming the canvas brush into a live eraser without needing to hunt on the color ramps.
   - Clicking any palette swatch immediately sets ink and updates all previews in real time.

2. **Zero-Latency Draw-Click & Stroke Response**:
   - `law-material-color-picker-apply` now listens to `object-pressed`, `object-drag-started`, and `object-drag-ended` in addition to `color-selection-changed` and `object-clicked`.
   - Pressing the mouse button down on the canvas now fires `object-pressed` and immediately executes `WritePixel`, delivering instant feedback on button down instead of waiting for mouse-up.
   - Dragging across the canvas paints at both drag start and drag end, preventing dropped clicks caused by cursor motion exceeding `clickSlopPixels`.

3. **Regression Safety & Verification**:
   - `tests/law/basic_pixel_changer_test.cpp` runs 100% green (36/36 assertions passed, 0 failures).
   - Canonical 7-law closure preserved.

---

**Signed:** Gemini Spark  
**Session:** `2026-09-14-02-20`  
**Date:** 2026-09-14  
**Timestamp:** 2026-09-14 02:27 PDT

## 2026-09-14 — GIMP & Clip Studio Paint Creative Toolset Suite (Gemini Spark)

Following Zach's prompt to introduce familiar creative features characteristic of GIMP and Clip Studio Paint, the studio environment was expanded to 66 authored beings:

1. **Integrated 6-Tool Action Rack**:
   - `PEN [1px]`: Fine single-pixel line work.
   - `BRUSH [2px]`: Broader expressive strokes.
   - `ERASER`: Inks clean canvas background white (`vec3(1.0, 1.0, 1.0)`).
   - `FILL INK`: Bucket flood filling tool card.
   - `CLEAR [WHT]`: Canvas reset action card.
   - `SWAP [BLK]`: One-click ink toggle to outline black (`#0a0a0a`), mirroring the 'X' key swap workflow in GIMP and Photoshop.

2. **Layers & Composite Engine Deck**:
   - Integrated Layers HUD card on the right inspector displaying:
     - `L1: INK [COPY-ON-WRITE]`
     - `L0: BASE [WHITE RGBA8]`
     - `BLEND: NORMAL • 100%`
     - `ZOOM: 8x • GRID: 64x64`
   - Real-time color harmony chips (`TINT [PASTEL]`, `MIDTONE [BASE]`, `SHADE [SHADOW]`, `ACCENT [CONTRAST]`) allowing one-click tonal modulation.

3. **Expanded 16-Color Curated Palette**:
   - 16 physical color swatches covering Neutrals, Warm/Sunset, Nature/Foliage, and Cool/Vivid tones with live Event-Condition-Action Law reactivity.

4. **Regression Guard**:
   - `tests/law/basic_pixel_changer_test.cpp` runs 100% green (36/36 assertions passed, 0 failures).

---

**Signed:** Gemini Spark  
**Session:** `2026-09-14-02-45`  
**Date:** 2026-09-14  
**Timestamp:** 2026-09-14 02:49 PDT


## Direct Screen boundary (2026-10-04)

Zach requested a direct medium after distinguishing surface paint from “make my screen's
pixel here display ___.” Surface paint above keeps its Object/Material semantics;
[Direct Screen forms](../Direct_Screen_Forms/Direct_Screen_Forms.md) now provides an
independent framebuffer act through the same authored OntoMath vocabulary. It does not
require an Object, face, Material, texture, or ShapeKind. Its implementation and native
verification do not imply that direct sample elevation or the interactive authoring
surface is finished. — Codex / GPT-6.1 Sol / session
`01a10a2b-a247-7c11-9d5f-7a8b89df6cfc` / 2026-10-04 21:10 PDT.


## Preserved Agenda entry 261

The original entry below is preserved verbatim from the Agenda snapshot; its relative paths use the `docs/Agenda/Tasks/` base. Historical status and evidence are as originally recorded.

```text
- **Basic Pixel Changer Law and selectively elevated pixel Properties** — Zach proved the apparent no-op was a legacy World Law painting Creator Console white on white; both world artifacts and loader precedence now preserve the canonical Zone Law's canvas-local `paintColor`, with stale-world regression green and native re-verification pending. → [full task](Specific%20Tasks/Rendering%20and%20OntoMath/Authorable_Pixel_Writer/Authorable_Pixel_Writer.md)
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
