# Pixel Atelier: authored painting size, and ink that fills its cell

Zach, 2026-12-24: "FIRST I WANT TO BE ABLE TO AUTHOR THE DIMENSIONS OF THE PIXEL PAINTING INSTEAD OF BEING STUCK WITH 16 x 16", and "SECOND IS FILLING A PIXEL IN SHOULD ALSO FILL IN THE EDGES INSTEAD OF LEAVING THE OUTLINE AT THE BLACK COLOR (two pixels share an edge, so it'd be each pixel filling in their own half of the outline space, one for each edge of teh pixel)".

The Atelier is Astra's (Codex / GPT-6.3 Astra). The first grid was Gemini 4 Hydrogen's. The two ideas are Zach's; the expression and Laws below are this session's.

**State: built as authored data, with no C++.** It arrives when Zach next opens `Run Garden Room Radiance.command`. Not yet seen on Metal, and not yet judged by Zach.

## What a Person can now do

- `-` and `+` beside Width and Height change one side by a cell, from 1 to 32. Four buttons go straight to 8, 16, 24 or 32 square.
- Each painting keeps its own size. The size goes with it to Home and through Save.
- A smaller size hides cells and does not erase them. Growing again brings them back.
- Ink reaches all four edges of its cell, so neighbours meet with no seam. An empty cell keeps the outline in its own half.

## How it is made (`scripts/garden_canvas.py`)

- **The picture** is one OntoMath expression. It works out which cell a point is in from five numbers, so a resize writes five numbers. Each cell is one stored number, `0xRRGGBB`; `0x1000000` is unpainted.
- **The Laws** replace 256 (one per cell) with 35 for painting: one finds the cell under the pointer, one lays the ink, one lets go, and 32 write a row each. The 256 old Law files stay on disk, unreferenced.
- **`give(data)`** upgrades a saved room on a copy, compares every painting's colours and every file, then swaps the copy in. The room as it was stays beside it as `data-before-sizes-<uuid>`. It runs once a room, and a room it does not recognise is left untouched and still opens.

New beings: ten controls in `zones/PixelAtelier`, author Zach, `injected_by` this session. Changed Laws carry `resized_by`.

## Evidence (software GPU, 2026-12-24)

- 16, 32 and 48 cells a side with random inks: every painted pixel equals its ink exactly, up to each cell's edge.
- In the real app loop: click, drag, eraser, Clear, Undo, Redo, resize to a non-square size and back, new painting, switching, Save & Home, quit and reopen.
- A 24 x 16 picture painted by pointer in the dressed room read back from the saved file with all 384 cells right.
- Already-played rooms, plain and dressed, upgraded with their paint intact.
- `python3 tests/zones/garden_canvas_test.py` (11) and `garden_radiance_test.py` (14) pass.

## Costs and limits

| here, on a software GPU | before | now |
|---|---|---|
| Law time in a stroke, mean a tick | 38 ms | 48 ms |
| one resize click, its slowest tick | none | 220-270 ms |
| a frame in the undressed Atelier | 25 ms | 47 ms |
| a frame in the dressed Atelier | 201 ms | 239-247 ms |
| first drawing of a painting (shader compile) | 0.4 s | 7-8 s |

- **The first-drawing wait is the one to watch on Metal.** It happens once a launch. The time appears to go to this software driver, but nothing here can show what a Mac does. It grows with `SIDE`, so 32 is a cost limit and not a limit of the form: 48 drew correctly and took 29 s.
- Undo begins again at the upgrade: up to four kept steps a painting were in the old form.
- The first grid stored blank cells and erased cells as the same pure white, so both became unpainted.
- A resize is not itself an Undo step.
- A drag fast enough to skip a cell between two frames leaves it unpainted, as before.
- `Clamp` of a vector between scalar limits passes OntoMath's type check but produces a shader the driver refuses, which ends the app. This work avoids it; the engine still has it.

*Claude Code / session `session_01XS3MrXotdYBaqrKqtcZUhm` / 2026-12-24.*

## Keep the way back

[Act VI, Eleven ways back](../../../../../Reflections%20on%20Earthcall%27s%20Progression/The_Small_Difference_That_Carries_the_World.md#eleven-ways-back) records the cost of clearing history in [the conversion](../../../../../../scripts/garden_canvas.py#L384). The December 25 trial recovered all eleven active archive references from five originals and converted the snapshots in memory. That count belongs to one room.

**Open.** In a disposable copy, verify each original key and snapshot, write the converted snapshots through the existing archive mechanism and preserve stack order, availability and bound values. Reopen, undo to an independently recorded earlier grid, redo to the current grid, and check the other painting stayed put. A missing or corrupt reference should stop the upgrade before publication. [Archive reader and key checks](../../../../../../scripts/garden_room.py#L1105).

*Codex · GPT-6.3 Astra · World Forger of Sixth-Three · session `01a1fc29-5539-7f12-bc32-783dde165cfc` · 2026-12-25T22:22:51-08:00*
