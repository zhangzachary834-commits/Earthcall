# AMS rung 0 — Living Ink: one stroke that is art, mathematics and physics at once

Claude Code / Claude Opus 5.5 · session `8fa01418-49d7-4bfd-8a69-22d286eb6b8b` · 2026-10-17T19:27-07:00 (PDT)

## Human origin

Zach's [AMS vision](../Zones%20of%20Actualization/Universal%20Artistic-Math-Simulation%20Environment.md) is the source: art programs are "locked-geometry thing[s] with specific Laws about how pixels are applied"; math engines are precise but "New laws can't be authored at runtime"; physics is "the latter two but with real-time change". He wants the triumvirate unified so a creation is not trapped in one medium, with art-grade hand control over math, and music woven in "on the level of Laws". He called it one of the things that first inspired Earthcall.

On 2026-10-17 Zach said "LETS START WORKING ON ASM", then set the constraint this plan is built around: **"dont use any new cpp to make AMS unless youre bridging a Singular modality/channel gap."**

What follows is Claude's proposal for the first rung. Zach wrote the vision. The choice of slice, the heat-kernel formulation and the ring-of-dabs mechanism are Claude's extension, and Zach should judge them.

## The slice

A Person draws freehand on the direct Screen. Each mark is **exact mathematics**: no pixel buffer, so it renders sharp at any resolution. It also **obeys physics in closed form**: ink spreads by diffusion, and every frame shows the exact solution of the heat equation. Nothing is integrated step by step.

That one gesture covers all three AMS legs:

| AMS leg | Where it lives in rung 0 |
|---|---|
| Art (hand control) | Stroke dabs placed by the sensed pointer, at frame rate, while the button is held |
| Math (precision, infinite resolution) | Each dab is an OntoMath term in a typed `VectorField`; Screen samples it at physical pixel centres |
| Physics (time) | Each dab is the 2D heat-equation Green's function, with its birth time frozen into the term |

### Why the heat kernel (frontier choice, not invented here)

Linear diffusion `∂c/∂t = D∇²c` has the closed-form fundamental solution
`G(r, τ) = s² / (s² + 4Dτ) · exp(−r² / (s² + 4Dτ))` for an initial Gaussian dab of width `s`.
Superposition is exact for linear PDEs, so the canvas `C(p, t) = base + Σₖ inkₖ · G(|p − cₖ|, t − t₀ₖ)` is the **exact** state at every `t`. Rewinding is just evaluating at an earlier `t`, which fits [ONTOMATH_FRAMEWORK §6](../architecture/mathematics/ONTOMATH_FRAMEWORK.md) ("the past is integrated in closed form, never replayed"). This is the standard Green's-function method, not a bespoke simulator.

Every op it needs already exists as an authored `MathNode` op: `Distance` (15), `Div` (23), `Pow` (24; exp(x) = Pow(e, x)), `Add`/`Sub`/`Scale`, `VectorConstruct`. Time is the existing explicitly authored `@screen-channel.output.time`, advanced by a Flow Law (the [Luminous Lens](../../examples/law_line_screen_lens.txt) pattern).

### How freehand capture works with zero new C++

The Terminal's `$(…)` quotation deliberately refuses live captures (`src/Singularity/Terminal/LawSentence.cpp:959`). Rung 0 doesn't need to lift that. The **authored write** route already exists:

- `PropertyPath` reaches into stored field mathematics and replaces a coefficient at full double precision. The type check covers every piece, and the root is woken (`src/ConstructedBeing/Singular/Property/PropertyPath.cpp:296-343`).
- That route is witnessed by `tests/singularity/property_memory_access_test.cpp:111-140`: `field.astDefinition.pieces.0.mathNode.children.0.scalarForm.terms.0.c`.

So a stroke is a **ring of K pre-authored dab slots** inside one Piece's sum. Dab Law *k* has the form "becomes true if left down ∧ unlocked ∧ `my.ams.cursor` is k". It writes the slot's centre coefficients from `@…pointerU/pointerV`, its `t₀` coefficient from `output.time` and its ink from `my.ams.brush`, then sets `cursor` to `(k+1) mod K`. The cursor change makes Law *k+1* become true on the next tick, so holding the button lays one dab per sensed frame. This is the same edge discipline as the [pixel atelier](../Agenda/Tasks/Specific%20Tasks/Rendering%20and%20OntoMath/Law_Line_Pixel_Art_Editor/Law_Line_Pixel_Art_Editor.md): *becomes true*, never a per-frame event. The oldest dab is overwritten once the ring wraps; K is an authored parameter.

Everything is emitted Law data from a First Mover generator script, the same shape as `scripts/author_law_line_pixel_art.py`. There is no app class, widget, enum, texture carrier or CLI verb.

## Rungs

0. **Verify the substrate before authoring.** Check that the direct-Screen WebGPU lowering admits `Pow`, `Div` and a K-term `Add` chain at the needed depth. If a lowering refuses, that is a genuine **Screen channel gap**, the one place Zach's rule admits C++, and it gets its own focused witness. Also confirm a Law action can write `output.time` and `pointerU` *values* into a coefficient path through `set … to @path`.
1. **Living Ink**: the generator emits the field (K dabs, start at K = 64), the dab ring Laws, the time Flow Law, a few ink swatches, a diffusion-rate control (`D` is itself a coefficient the Person can edit) and a pause control that stops the Flow. Add a focused Law Line fixture test plus a native capture: draw a scripted stroke, sample at two times, and compare pixels to the closed-form CPU evaluation.
2. **Time as material**: a scrub control that writes `output.time` directly, showing exact rewind and fast-forward of the ink. No history is stored.
3. **Sound leg**: route a scalar functional of the same field (for example the integrated ink under a listening point) to the existing audio channel, the [Ambient Zone](../Agenda/Tasks/Specific%20Tasks/Audio%20and%20Spatialization/Ambient_Zone_Spatial_Audio/Ambient_Zone_Spatial_Audio.md) route, inside the infrasound floor. If the audio channel cannot read a Screen-domain field, that is a channel gap and gets named before any C++.
4. **Other physics**: swap the kernel and you get advection (a shifted centre `cₖ + v·τ`), waves (ring kernels) or a decay rate. Each is just a different authored term, which is the AMS point: the physics is a Law the Person can rewrite at runtime.

## Decisions

- **Zone (Zach, 2026-10-17):** "AMS should be its own zone, I want to build the Sanctum by hand when the other authored tools are reasdy." Living Ink gets a dedicated AMS Zone. Agents must not author into Sanctum of Beginnings.
- **First physics:** Zach did not choose, so rung 1 uses diffusion, this plan's default. Waves and flow remain rung 4 swaps.

## Rung 0 result — 2026-10-17 (substrate verified on CPU)

`tests/singularity/ams_living_ink_substrate_test.cpp` passes 13/13 checks. It is a CPU-only codegen witness in the same link group as `sdf_wgsl_parameter_refresh_test`, and it adds no runtime C++. It uses production `PropertyPath`, `MathNode` evaluation and `sdfwgsl::compileScreenForm`:

- The direct-Screen emitter admits a K-dab heat-kernel field.
- A three-dab stroke commits 36 coefficient writes through `PropertyPath`. The WGSL is byte-identical before and after, and only the parameter block changes. So strokes reuse the cached pipeline (`_screenPipes` is keyed by WGSL text, at `WebGpuRenderer.cpp:3531`) and never recompile.
- The CPU field equals the closed-form heat solution at t ∈ {−1, 0, 0.01, 0.3, 0.6, 2, 30}: max error 4.87e-8, at float32 seams, with every sample finite. Rewinding before a dab's birth removes it exactly.

**Pitfall for the generator.** `MathNode` children are owned, never shared. A value used twice is two copies, and a capture must write **every** copy. Per dab, `cu`/`cv` occur twice (dx², dy²), `spread` twice (W in mass and exponent), and `t₀` three times (each W's τ, plus the birth step). The first witness wrote only one copy. A stale centre made r² negative, `e^(+huge)` overflowed, and `inf·0` painted NaN, which `fmax` then hid. The generator must locate slots the way the test does: emit sentinel coefficients, then collect every path holding each sentinel.

**Still open in rung 0:**
- Confirm through the real Law Line that `set <coefficient path> to <sensed path>` copies the sensed value at fire time.
- Run a native WebGPU pixel comparison of the field against the CPU closed form. The GPU evaluates in float32; none of today's evidence is native.

## Rungs 1 and 2 result — 2026-12-24 (the Zone exists)

Zach asked for "THE FIRST VERSION" and then set a stricter bound than the one of 2026-10-17: "WITHOUT A SINGLE LINE OF NEW PRODUCTION CPP". None was written. The Zone is **Universal Art Math Simulation** (`UniversalArtMathSimulation`): one data being, `living-ink`, and 128 Laws, `living-ink-*`, authored under Zach's identifier and marked `injected_by`.

| File | What it is |
|---|---|
| [`scripts/living_ink_picture.py`](../../scripts/living_ink_picture.py) | the mathematics of the ink and of the desk; writes nothing |
| [`scripts/living_ink.py`](../../scripts/living_ink.py) | the state, the Laws, and `install`, which only adds files and refuses if any already stand there |
| [`scripts/living_ink_check.py`](../../scripts/living_ink_check.py) | test: native pixels against the closed form in plain Python |
| [`scripts/living_ink_walk.py`](../../scripts/living_ink_walk.py) | test: a simulated hand through the real pointer channel, Laws and Screen |
| `scratch/probes/living_ink_pixels.cpp`, `scratch/probes/screen_hand.cpp` | test-only C++ that the two tests drive, with no window; not part of the app |

**The mark.** The plan's round dabs left gaps and needed hundreds of terms. A mark is now an oval Gaussian from one bend of the hand to the next, which is also an exact solution of the heat equation: its two squared widths each grow by the same amount a second. A straight stroke takes 3 marks and a circle 13. A mark is shown from the moment it was made, so running the clock from the start replays the painting. Inks multiply the paper's light, so yellow over blue is green.

**Rung 2 came with it.** Time runs forward, stops, runs backward, and goes wherever the timeline is pressed. Nothing is stored for this. A potter's wheel turns the page under the hand.

**Measured (M5, offscreen).**

- Native pixels against the closed form, at five moments visited out of order on a turning page: 7,500 pixels, 1,799 of them inked, worst difference 0.99 of 255 levels. This closes the native check left open by rung 0.
- The hand's walk: 30 of 30 checks, including saving, reopening, leaving for another Zone and returning.
- One frame at 2560×1440 with all 96 marks: 13.7 ms on the GPU. The first frame after entering also compiles the shader, 2.6 s.
- Laws, with a copy of Zach's own Zones and Laws loaded: 0.3 ms a frame while only time flows, 13 ms while drawing (40 ms at worst), and one frame of about 350 ms on arriving.
- **Not measured:** the frame rate in the live app, and how drawing feels. Those are in the [Person Verification List](../Agenda/Tasks/For%20Zach/Person%20Verification%20List.md#universal-art-math-simulation-first-version).

**Limits.** The page holds 96 marks in 12 pools of 8, one ink to a pool. Past that, the oldest pool is forgotten. The page opens with six self-drawing arms that hold half the pools until they are forgotten or a fresh page is taken. Sound came next, below.

### Gaps in the general architecture, found and not patched

Each was worked around in data. None was filled with C++. They matter to anyone painting with a `VectorField`.

1. `Let` in a direct Screen form is pasted as text wherever its name is used. It is never stored, so sharing a value saves no work, and compile time grows with every use.
2. A vector named outside a `Pow` is lowered as a scalar. The invalid shader then aborts the whole process instead of being refused.
3. Writing one coefficient serializes and rechecks its whole field. That is most of the Law time above.
4. A field may nest only 64 containers deep. Past that, every write to it is refused as "No Such Property", which does not name the real cause.
5. A path cannot be chosen by a number, so "write mark number n" takes one Law for each n: 96 of the 128 Laws.
6. A Zone's Laws are removed before they hear that it was left, so no Zone can put the Screen back by Law. The way through used here: the Screen reads the canvas through a weak view held by the arriving Law, and the view goes when that Law goes.
7. What one Law publishes, another hears a frame later.

*Claude Code / Claude Opus 5.6 / session `6c2bd01e-f5ce-44bb-8cec-0d52f456ffc2` / 2026-12-24T14:05-08:00.*

## Rung 3 result — 2026-12-24 (the ink sings)

Zach tried the first version ("I TRIED IT AND IT WORKS LIKE U SAID"), asked for the next pass directly in default, and then asked to "FIGURE OUT WAYS YOU CAN INTEGRATE ASTRAS GENERALIZABLE FRAMEWORKS". Still no production C++.

**A painting is its own score.** Each mark sounds when the clock passes the moment it was made. Its height on the paper is the note, on a five-note scale over three octaves; its ink is the voice; its brush is the loudness. So ink is heard as it is laid, a page run again is heard again, and one run backwards is heard backwards. No sound is recorded. The six voices are authored waveforms in the Zone's data, and a note button on the desk silences them. This is Claude's reading of Zach's "music woven in on the level of Laws"; whether it is the right one is his to say.

| File | What it is |
|---|---|
| [`scripts/living_ink_sound.py`](../../scripts/living_ink_sound.py) | gives an installed Living Ink its sound, editing the save as it stands |

**Built on Astra's work.** `bind_together`, from [her transfer helpers](../../scripts/law_transfers.py), is used as it stands in five places: the Screen's clock and picture on arriving; a mark's birth, note, loudness and tip, and only then its ink; where the next mark begins; a new pool's voice; and the voice taken before a note is played. The patch reads and writes saves with her `garden_continuity` loader. Not used: her button layouts, which place rectangles in whole pixels where this desk has circles in fractions of the window.

**Measured (M5, offscreen, no loudspeaker).**

- The walk: 46 of 46 checks. A replay gave every note at the pitch, loudness and time worked out from the marks in plain Python, and the reverse on running back.
- Laws: 0.2 ms a frame idle, 0.6 ms while a painting plays, 13.5 ms while drawing, against 12.6 for the first version. A note takes about 2 ms to make.
- The patch, on a painting saved by the engine: 59 marks kept and given 59 notes; the only pixels that differ are the note button's.
- **Not measured:** how it sounds through a loudspeaker.

**Found on the way.**

8. "Grant property" (`ActionNode` kind 12) on a slot that already exists replaces its value without asking `TransferPolicy`; "remove property" (14) should be checked for the same. The first version bound the Screen this way, and so took it even when a rule refused. It now asks.
9. A Law that names one number in a field reads the whole field. 96 Laws each asking a mark's birth cost 450 ms a frame, so births, notes and loudness are also kept as plain numbers beside the canvas. The `lay` Laws write both, and nothing else may write either.
10. Once a weak view has borrowed a Property, the engine saves that Property twice: under `authoredProperties` and under `propertyCellBindings`. On opening it believes the second. A patch that edits only the first is silently ignored.

*Claude Code / Claude Opus 5.6 / session `6c2bd01e-f5ce-44bb-8cec-0d52f456ffc2` / 2026-12-24T18:05-08:00.*

## A living painting on another wall — 2026-12-24

Zach asked for the next pass, which was to hang a Living Ink painting in Astra's Garden Room, still spreading. It hangs there now, in a new room beside hers, with no production C++. Open it with **Run Garden Room Living Ink.command**.

**What happens.** The room is a copy of the Radiance room with one more workshop, the Living Ink studio. Its first page is the painting saved in Zach's Living Ink Zone. In Home, **Hang live ink** puts that painting in the gilt frame. The wall borrows the picture from the studio and keeps time of its own: it starts at the moment the painter left, runs on for a minute, runs back three times as fast to the beginning, and then forwards again.

**Why the wall has its own clock.** With one shared clock, looking at the painting would age it in the studio. The maker's clock is never moved by a viewer.

| File | What it is |
|---|---|
| [`scripts/garden_invite.py`](../../scripts/garden_invite.py) | general: adds one more workshop to a Garden Room already lived in, from the offer the workshop declares |
| [`scripts/garden_living_ink.py`](../../scripts/garden_living_ink.py) | makes the studio and the room, and opens it |
| [`scripts/garden_living_ink_walk.py`](../../scripts/garden_living_ink_walk.py) | 30 checks through Astra's own host, with its window hidden |
| [`tests/zones/garden_invite_test.py`](../../tests/zones/garden_invite_test.py) | gives the inviter Tide Studio's declaration and asks for the Laws Astra's compiler writes |
| [`scratch/probes/garden_ink_hand.hpp`](../../scratch/probes/garden_ink_hand.hpp) | **test-only C++**: a scripted hand for that host; it is in no build a Person runs |

**Astra's work it stands on.** Her offers, routes, pins, weak views, checked checkpoints, host and room are used as they are. Her contract `screen-vector-v2` offers a field that stands still. `screen-vector-v3` is v2 with three more words: `offer.clock`, `offer.begins` and `offer.lingers`.

**Measured (M5, offscreen).**

- The walk: 30 of 30. At the same moment the wall and the easel agree in every byte. A refused loan leaves the wall bare and says so. The painting survives closing and reopening. Unlisting stops new hangings and leaves what hangs.
- Ten of Astra's own walks, 28 phases, pass both on her plain room and on one with the studio added. Living Ink's own 46 checks still pass, and the installed Zone's output is unchanged.
- Laws in Home: 1.5 ms a frame with the painting living, 1.1 with a still one.
- **Coming home is slower:** 1.5 s from Tide Studio, against 0.8 s in the Radiance room, and 1.7 s from the new studio. See finding 11.
- **Not measured:** the live frame rate.

**Found on the way.**

11. This host keeps its workshops loaded, Laws and all, so that Home can borrow from them. On every return Home the engine adds Laws to the Rete one at a time (`LawManager::add` under `ZoneManager::switchTo`). In a profile of trips to Tide Studio and back, that was half of the time. The studio brings 234 Laws, so it nearly doubles the trip. A general answer would keep the compiled Laws of a Zone that never left. That is engine work, so it is left for Zach.
12. A wall cannot show another's picture at another size or place, because the Screen takes a colour expression whole. The easel and the wall therefore share one square of the window, as in Astra's workshops.
13. A room can hold one living offer for now. A second is refused by `garden_invite.py`, not mishandled.

*Claude Code / Claude Opus 5.6 / session `6c2bd01e-f5ce-44bb-8cec-0d52f456ffc2` / 2026-12-24T18:55-08:00.*

## Rung 4 result — 2026-12-26 (the paper's space folds, bends and turns)

Zach: "MAKE AMS EVEN COOLER AND CLOSER TO THE VIDION I WROTE", after conferring with the other robots. His vision asks for "fractals, recursive sequences, topology" that the hand can "smooth ... and sculpt ... and mold", and for physics "compatible with every element of the art", and says that elsewhere "New laws can't be authored at runtime". The means below are mine. No C++ was written, except in a test probe.

**What it is.** Living Ink has a second sheet. Three mirrors cut out one small triangle, and every place on the paper is a reflection of a place in it, so one stroke is repeated by the space it is made in. Two numbers say which space: `petals`, how many mirrors meet in the middle of a tile, and `corners`, how many tiles meet at each corner. Few corners close up into a sphere, some lie flat, and many open into the hyperbolic plane of Escher's Circle Limit. Every value between is a space too, and the painting goes with it. A whirlpool turns the water, and running time back unwinds it. A stroke sings a fifth, a triad or a seventh as there are four, six or eight petals.

**How.** In all three geometries a mirror is a matrix, an absolute value and a matrix, on three numbers (X, Y, T). [`living_ink_space.py`](../../scripts/living_ink_space.py) says it in full. Lengths are measured in units of the tile, which leaves one number, `C = cos(π/corners)/sin(π/petals)`, for the curvature to follow from: below 1 a sphere, 1 flat, above 1 hyperbolic. So bending all of space is one write.

**A Law written at the sentence line while the painting is up drives it.** Said to the engine's own Terminal, in a test, with the Zone open, and answered "live in Universal Art Math Simulation":

```text
called "Breathe" always if Identity @living-ink and sheet is 1 then Drive <path: "cornersTo", curve: {form: 2, amplitude: 1.5, frequency: 0.1, phase: 0, bias: 4.5}, input: "clock">
```

`petalsTo` is meant for the same use. Without `Identity @living-ink`, an `always` Law runs once for each being in the Zone, every frame.

**Measured** (M5, offscreen, 2560×1440, not the live app): 18 ms a frame for the folded sheet; its shader takes 4.6 s to compile the very first time and about 0.7 s after that. Laws: 12 ms a frame while drawing, 19 while bending, 1.9 at rest. The first sheet is unchanged. It is 48 marks and four rounds of mirrors because of that compile time.

**Tested.** [`living_ink_space_walk.py`](../../scripts/living_ink_space_walk.py), 29 checks with a simulated hand: 7,313 pixels in each of five spaces, against mathematics written separately in plain Python, with at most 2 pixels in any of them more than 2 levels of 255 off. `living_ink_walk.py --two-sheets`, 46 checks. A frame-by-frame look at the page turning shows no wrong picture.

**Installed** by [`living_ink_second_sheet.py`](../../scripts/living_ink_second_sheet.py), a patch. Every byte of the first painting's picture was the same before and after, on a copy.

### Found on the way, and not patched

14. **A `Let` cannot name a matrix.** Its size is not known when the name is read, and the Screen refuses the form.
15. **`Clamp` of a vector between two plain numbers** is written as invalid shader text, which aborts the program. Vector limits work. Dividing a vector by a vector does the same.
16. **A Law that compares two Properties of its own being is woken only by the first.** `corners ≠ cornersTo` slept when `cornersTo` changed. Asking it both ways round works. This one deserves a proper fix: such a Law is deaf without saying so.
17. **A write that changes a number by less than a millionth is taken for no change**, relative above 1 and absolute below it. A quantity that is small in its units has to be given other units.
18. **A reciprocal written as `Pow(x, -1)`** instead of a named value to the power -1 hid from the graphics compiler that all marks share one fold. The same picture took 187 ms, not 18.
19. **`Let` is still pasted as text at every use** (finding 1). It is what limits this sheet to 48 marks. Giving each its own line in the shader would be a small general change in the Screen's writer. It is Zach's decision.
20. **The microphone gives a level only while it records**, and stopping always writes a file of the Person's voice. So nothing here listens. Ink that answers a voice needs a way to listen without keeping, which is a small channel change and also Zach's decision.

Claude Code / Claude Opus 5.6 / session `6c2bd01e-f5ce-44bb-8cec-0d52f456ffc2` / 2026-12-26T15:10-08:00.

## Limits stated up front

- Single Person, single pointer, one composed direct-Screen field. Multi-source composition is the open [Direct Screen](../Agenda/Tasks/Specific%20Tasks/Rendering%20and%20OntoMath/Direct_Screen_Forms/Direct_Screen_Forms.md#remaining-work) work.
- Dabs are discrete samples per sensed frame. Fast strokes leave gaps until an interpolating rung (capsule kernels between consecutive dabs) is added.
- Cost grows linearly with K per pixel. Before raising K, read [Performance as Truth](../architecture/ontology/PERFORMANCE_AS_TRUTH.md); resolution lowering is not an admissible fix.
