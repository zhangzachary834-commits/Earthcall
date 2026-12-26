# Garden Radiance: the look of Astra's Garden Room

*Claude Code / session `session_01XS3MrXotdYBaqrKqtcZUhm` / 2026-12-24. Commissioned by Zach, about Astra's work: "MAKE EVERYTHING SHES BEEN WORKING ON AESTHETICALLY WAY MORE BEAUTIFUL AND AWE INSPIRING", and "DONT TOUCH THE UNDERLYING FUNCTIONALITY FOR NOW THOUGH". Zach set the task and the constraint. The scenes are mine; the room, its Laws and its workings are Astra's (Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc`).*

**Status:** authored, checked with Astra's own walks, and seen only in offscreen stills on a software GPU. Zach's eye and Metal are still to come: [Person Verification List](../../../For%20Zach/Person%20Verification%20List.md#three-zones-deepened).

**C++ dependency: none added.** The rooms are authored data. Three renderer faults were found on the way; two were [fixed afterwards](#engine-faults).

## To open it

Close the Garden Room if it is open, then double-click **Run Garden Room Radiance.command**.

The first run reads the saved v23 room, copies it into `scratch/capture-verification/garden-room-radiance-v1`, dresses the copy, checks that only its look changed, and opens it. Paintings, sculptures and history come along. **v23 is read and never written**; it still opens from its own launcher. From then on the two rooms are separate: work done in one does not appear in the other. Each later run copies the radiant room to `before-<id>` before opening it, as v23 does.

`python3 -B scripts/garden_radiance.py --dress <data folder>` dresses any other copy of the room, keeping its earlier state beside it.

## What is there now

| Room | Added | Repainted |
|---|---|---|
| **Home** | a dawn loggia: arches, balustrade, a chequered floor with the balusters' long light on it, a river garden with the sun at the head of the path, a gilt frame for the painting, a plinth for the sculpture | 19 buttons |
| **Shape Garden** | a round marble colonnade, a great flower laid in the paving, a fountain, and a bay with snow mountains and cypresses behind it | 7 buttons |
| **Tide Studio** | a terrace at night, a moonpath on the sea, a lighthouse, a lit lantern, lapis and a gilt frame | 8 buttons; Ebb, Flow, Dusk and Frost |
| **Pixel Atelier** | a plaster room with moving window light, an oak easel and floor | 30 buttons |
| **Ink studio** | marbled ink that drifts in gold, teal and blue | 40 buttons, panels and swatches; captions |
| **Dawn Study** | nothing | the Dawn picture |

That is 19 shapes and 14 lights and glows, all named `radiance-<room>-…`, with Zach as author and this session as `injected_by`. A list per file is kept in the room's own `garden-radiance.json`.

Files: `scripts/garden_radiance.py` (the dresser and launcher), `garden_radiance_math.py` (vocabulary and guards), `garden_radiance_scenes.py` (five rooms), `garden_radiance_plates.py` (buttons and the Ink studio), `garden_radiance_art.py` (the five pictures as continuous maths).

## What was kept, and how that is known

Every Law, route, template and Relation is the same file, byte for byte. Every being keeps its id, order, place, size, name and state. On beings that were already there, only these may differ: a button's texture, tint and opacity, `border.visible`, and in the Ink studio `label2D` and an object-level `textureResolution`. Colours that a Law writes keep whatever it writes. A caption that was changed keeps its first words in `radiance.saidBefore`. A picture is replaced only if it is still exactly the one Astra authored.

`compare()` enforces that on every dressing, before the copy is put in place. It raises on a button moved by one pixel, a changed name, a missing being, a dropped Law reference or a touched Law file.

**The pointer passes through all of it.** Picking reads a Field's coarse CPU mesh, so an early paving slab stole the click on CREATE. `untouchable()` now evaluates each shape at the 125 places the pointer's mesh samples, and refuses to author anything it would find.

<a id="checks-run"></a>
## Checks run

In this session's Linux container, 2026-12-24. Pictures came from the production `WebGpuRenderer` on lavapipe (software Vulkan). **That is not Metal evidence and says nothing about frame rate.**

| Check | Result |
|---|---|
| `tests/zones/garden_radiance_test.py` (new) | 14/14 |
| Astra's walks on an undressed and a dressed copy: offers, scopes, listings, catalogs, pins, books, gallery, providers, history, denied selection | all pass on both |
| Astra's checked-search walks on an eleven-sculpture v23 room, made here by clicking, and on its dressed continuation: refuse, retry, return, absence, alternatives, mixed, relation, cell, late, change, duplicate | all pass on both |
| Astra's paint, repaint, unhang, rehang, revisit and two-painting walks | all pass on both, with this machine's two obstacles below set aside |
| Astra's `live-*` walk | fails on both at the same line; it belongs to an older edition |
| The ten pairs of stills those paint walks compare | undressed, the whole picture matches byte for byte; dressed, every painting matches exactly and the scenery does not, because its light and clouds move |
| `garden_room_offers_test.py`, `garden_room_continuity_test.py`, `deepened_zones_validation.py`, `test_save_tree_guard.py` | 11/11, 10/10, 12/12, 12/12 |

Two things about this machine, not the room, stood in the way of the paint walk:

- lavapipe stops a painting of 256 cells partway down, because of the shader's early `return`s. The undressed room does the same. A copy of the shader writer that sets a flag instead draws every cell. Only this session's viewer used that copy.
- The walks swap in a second renderer. Textures made by the first keep their numbers, and the second later hands those numbers out again. In the undressed room this passes unnoticed; plates of many sizes made it abort. With the first numbers skipped, the walk passes. The app has one renderer, so it does not arise there.

Not run: anything on a Mac, any C++ test (no C++ changed), Astra's interrupted-save trials, the Sanctum walk, sound.

<a id="engine-faults"></a>
## Renderer faults found here

Zach asked for the first two to be fixed, and both were on 2026-12-24: [the record](../../Rendering%20and%20OntoMath/Authored_Noise_And_Controls_In_Front/Authored_Noise_And_Controls_In_Front.md).

1. **`Noise` in a Screen picture aborted the app.** Fixed, along with seven other places it could be authored. The five pictures use sums of sines, chosen before the fix.
2. **Scenery could cover every 2D control.** Fixed. The one small glow in each dressed room was the way round it, and stays as scenery.
3. **CPU and GPU noise can disagree** on drivers that divide by seven as written. [Open](../../Rendering%20and%20OntoMath/Authored_Noise_And_Controls_In_Front/Authored_Noise_And_Controls_In_Front.md#open); probably not so on Zach's Mac.

## Cost

- Each of the five rooms went from a flat colour to full-screen marched fields with one to three lights. On this software GPU Astra's walks took two to four times as long. Nothing was tuned for frame rate, per Zach's standing direction that it waits for a general architecture.
- Button plates are pictures, and 2D pictures are uploaded again every frame. Pixel Atelier has 30.
- A fresh room's Zone files went from 23 MB to 16 MB. The plates add 13 MB of text; the five pictures are far smaller as short expressions.

## For the next agent

- **Add or change a scene** in `garden_radiance_scenes.py`, then dress a disposable copy with `--dress`. Dressing again replaces only `radiance-*`; a plate already on a button stays.
- **Keep expressions small.** `Let` is written out in full at each use. `weight()` shows the size; one colour of about 30,000 nodes exhausted memory.
- **White is 0.2.** A surface with ambient 1 shows a light's `lightChroma` exactly when that light's ambient is 0.2.
- **Names must differ between rooms.** Materials are one register across all Zones. `begin("<room>")` puts the room in the name.
- **Whole-picture comparisons will not hold here.** `garden_room.py --verify` compares stills of Home byte for byte. It runs on its own undressed rooms, so it is unaffected; on a dressed room, compare the painting alone.
- If Astra's next edition continues from v23, it will not see this room. Dress that edition with `--dress`, or point `SOURCE` at it.
