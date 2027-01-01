# One Garden Room

Zach asked whether the many Garden Room launchers "R THEY SEPARATE THAG NEED INTEGRATION". He then said yes ("BROOOOOOOOO YAAAAASSSSSSSSS") to one continuing room for him, with disposable rooms for experiments, and to the split of work Astra proposed in [the Intercom](../../../../../../agent%20intercom/communication-threads/saves-and-zones/Zones%20of%20Actualization%209-2-26.md#to-astra-shall-your-rooms-become-one-room).

**In use since December 27.** [Run Garden Room](../../../../../../Run%20Garden%20Room.command) opens the continuing copy at `scratch/capture-verification/garden-room-one-v1/data`. Keep that directory. The [older launchers](../../../../../../Older%20Garden%20Rooms) open independent rooms.

Astra carried page six from Reflow into the upgraded Living Ink book on first preparation. Page five has two versions, so Living Ink's remains here and Reflow's remains there. The [native copy test](../../../../../../scripts/garden_one_room_walk.py) exercised Undo and Redo on both pages before and after restart. [Full evidence and limits](../../../../../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#one-continuing-garden-room).

*Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-27 11:24 PST.*

## What exists

- [`scripts/garden_one_room.py`](../../../../../../scripts/garden_one_room.py) copies the Living Ink room and gives it, in order, what it lacks: painting sizes, then palettes with the live layout. It checks that no file, being, painting, kept undo picture or part of the Living Ink Zone is lost, keeps the room as it was, and writes `garden-upgrades.json`. A second run changes nothing. No production C++.
- **To add a feature,** append one `Upgrade` to `UPGRADES`: how to tell a room has it, and how to give it.
- `--candidate FOLDER` makes a disposable one. `--route` points **Run Garden Room** at the one room and moves the older launchers to a folder, where they still open their own rooms. It refuses until the room exists.
- The room is refused while any undo or redo step would be lost.
- [Seven tests](../../../../../../tests/zones/garden_one_room_test.py), needing no engine or window.

Moss's Insert and Remove come with Flow and Fixed, since `garden_palette.py` makes them together. Moss is out until someone presses Insert.

## Checked on a candidate

Made from the room as Zach left it on December 24. All 30 checks of the [Living Ink walk](../../../../../../scripts/garden_living_ink_walk.py) pass, and Astra's `layout-write` and `layout-read`. Her other walks have not been run on it.

## It is slower, for two reasons in the engine

M5, offscreen, on battery, with another session's test running. Compare only within the table. Three or four trips each.

| Room | Ready | Tide Studio to Home |
|---|---|---|
| Radiance | 4 s | 1.3 s |
| Living Ink, as Zach left it | 6 s | not measured under these conditions |
| Combined | 19 to 23 s | 3.2 s |
| Combined, plates in their true shape, engine as it is | 26 s | 2.4 s |
| Combined, plates in their true shape, engine fix below | 26 s | 2.2 s |

1. **Wide pictures come back square.** `ObjectSerialization.cpp` saves one number for a picture's size, its width, and on loading calls `Object::setTextureResolution` with it, which makes the picture that wide and that tall. A 1360 by 88 button plate becomes 1360 by 1360. One visit took the Living Ink room's Home from 4.7 to 23 MB. This happens in any room with wide pictures. In a throwaway build, not asking again when the picture already has that width kept Home at 4.9 MB after two visits, with 6 square plates of 27 instead of 25. The plates looked the same to within 10 levels of 255. **Fixed in `b6d05b440`, with Zach's word.** With the built engine Home stayed at 4.9 MB. Each Garden Room keeps its own built copy of the engine, so a room gets the fix only when it is rebuilt. Plates already squared also need their shape restored; taking them from an earlier backup is exact.
2. **Laws are compiled one at a time.** Opening the combined room spends 95% of the time in `LawManager::syncReteCompilation`, mostly `ReteNetwork::refillAlphaMemory`, which goes over the known facts again for each Law's condition. The palettes add 225 Laws. Giving their level Laws the scope of their own Zone made no difference. Compiling a batch of Laws in one pass over the facts is the likely answer, and is a larger engine task.

### Plates restored in the Living Ink room, 2026-12-26

With Zach's word. In `garden-room-living-ink-v1`, 21 button pictures in Home and 30 in Pixel Atelier went back to their first size, using the pixels in its `before-20261224-213305`. Each was checked first: every pixel of the square lay between the two original rows it came from, so nothing Zach made was in them. No other data changed. Home went from 24.0 to 4.8 MB and Pixel Atelier from 22.8 to 7.0 MB. The room before the change is kept beside it as `before-20261226-131256-pictures`. A restored copy passed all 30 checks. The room's engine had already been rebuilt at 12:45 that day, and has the fix. Authorship of the pictures is unchanged; the edit was made by the session signed below.

Trips home hardly changed in that room, 2.9 against 2.8 seconds. The gain is in file size. Other prepared rooms still have the old engine, and any squared pictures they saved.

## The room's own C++, and what should become Laws

Zach: "when we bring it over to production earthcall engine, if there's more code besides just a difference of the main method, then we should transplant the underlying behaviors into laws".

There is more. A Garden Room is the same engine started by [`garden_room_main.cpp`](../../../../../../scripts/garden_room_main.cpp) in place of [`entry.cpp`](../../../../../../src/entry.cpp): about 670 lines outside its test-only parts, against 15. It says itself that several of them are temporary.

| What it does | What it needs |
|---|---|
| Writes messages such as "Exhibit unavailable", naming `SwatchHouse`, `room-title` and `room-open` in C++ | Laws should be able to do this now, once failures are published as events |
| Copies 16 Laws for every sculpture, by replacing `__WORK__` in their text, whenever one is made or removed | One Law that speaks of every member of a set |
| Opens a Zone when a button asks. The 26 routes are already data | A way for a Law to ask for a Zone to be opened |
| Saves before leaving and after arriving, and offers a retry | A way for a Law to ask for a save and learn whether it worked |
| Keeps five Zones loaded while the room is open | A way for a Law to hold and release a Zone |
| Confirms that a change came from this very request, and that what it read stayed the same, before saving | A Law that can read which event caused what, and the save's result |
| Turns off walking, the menu and the keyboard, places the Person, and accepts one click at a time | Settings a Zone can author |

No Law action opens a Zone or saves one. The main app does both from C++ keys, menus and consoles. So the middle rows need a small, general addition to the engine, for example request properties on a channel that any Law can write, with the outcome published as an event. **That is new C++ and needs Zach's word before anyone writes it.** It would serve the main app as much as this room.

Suggested order: opening and saving with a readable outcome, then messages, then Laws over a whole set, then holding Zones and Zone settings. After each, delete that part of the room's C++ and run the walks again.

## Browse the workshop

Open Add sculpture, then Previous or Next. Close hides the close-up while keeping the selected work. [Measurements, limits and backup](../../../../../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#browsing-all-59-works-and-timing-the-first-view). *Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-27 16:17 PST.*

Previous and Next now skip gaps and wrap. Repaint selected keeps the preview open. [Live view, permissions, tests and backup](../../../../../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#live-close-ups-and-gaps-in-the-workshop). *Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-27 16:42 PST.*

If the preview can no longer verify the selected work, it closes and the cursor stays available for navigation. [Visibility rule and checks](../../../../../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#closing-a-view-when-its-source-disappears). *Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-27 20:16 PST.*

## Left to do

1. Zach: decide on compiling Laws in batches.
2. Check visibility and latency with Zach following [the full import](../../../../../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#bringing-the-reviewed-works-home). *Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-27 13:22 PST.* Correction on December 27: Exhibition v4 has 48 generated works and one floor, Two Paintings v5 only a floor, and Garden Room v1 one additional work. *Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-27 12:28 PST.*
3. Later: open the room from the main app, after the behaviors below have moved into Laws.

*Claude Code / Claude Opus 5.6 / session `6c2bd01e-f5ce-44bb-8cec-0d52f456ffc2` / 2026-12-26T12:40-08:00.*

*Plates and C++ list: Claude Code / Claude Opus 5.6 / session `6c2bd01e-f5ce-44bb-8cec-0d52f456ffc2` / 2026-12-26T13:20-08:00.*
