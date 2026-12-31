# The Merry Dancers

*Made again by Claude Code / session `session_01XS3MrXotdYBaqrKqtcZUhm` / 2026-12-31. Zach: "MAKE THE MERRY DANCERS ZONE WAY BETTER TOO!!!!!!", and while it was being made: "No its fine if the new one costs more so dont limit the awesomeness with that. Just dont add \*unnecessary\* work for what could otherwise be the same rendered world". The look follows [his own feedback of November](../../../../../Art%20and%20Wonder/Zach%27s%20Artistic%20Feedback%20on%20Northern%20Veils%20and%20Merry%20Dancers.md). The design is this session's, offered to him to keep, change or throw out.*

*First made by Claude Code / Claude Opus 5.5 / session `ed9d515b-d6ac-4098-a7f9-ce71d02406b3` / 2026-11-03, who gave it its name. [That version](#the-first-version) is kept below as a record, and whole in git at `594c02671`.*

"Then shall the young women rejoice in the dance, and the young men and the old shall be merry. I will turn their mourning into joy" (Jeremiah 31:13).

**Status:** made again and patched into this checkout's `saves/`. **Not in the live data home**, which this cloud session cannot reach. It has been seen only in offscreen pictures from a software GPU, and nobody has heard it. [What only Zach can check](../../../For%20Zach/Person%20Verification%20List.md#the-merry-dancers).

**C++ dependency: none added.** `src/` is untouched. `tests/zones/merry_dancers_test.cpp` was rewritten for the new Zone. One engine defect was met and worked round in the Zone's own Laws: [a comparison is deaf to its right-hand side](../../Law%20and%20Reasoning/A_comparison_is_deaf_to_its_right_hand_side/A_comparison_is_deaf_to_its_right_hand_side.md).

## To see it live

It needs an Earthcall built from 2026-12-25 or later. An older build draws it black, or stops as you go in. Quit Earthcall first: a running app holds the Zone in memory, and its next Save Zone would write over the patch.

```
python3 scripts/deepen_three_zones.py --zone "The Merry Dancers"            # dry run: lists what would change
python3 scripts/deepen_three_zones.py --zone "The Merry Dancers" --apply    # patches the live data home
```

If the live copy is an `.ecform`, it also needs `python3 -m pip install msgpack`. The old file is copied to `Earthcall-zone-backups/`, beside the data home. To have the first version back, put that copy in its place.

## What is there now

The first version was composed for a camera in the air. At the height of a Person's eyes it began inside the snow, on one flat grey. It is now a place to stand.

| | |
|---|---|
| **The sky** | One winding curtain of light over the whole dome, rose at the hem, then green, then violet and magenta. Stars behind it, and at the horizon snow mountains with fog at their feet. |
| **The ice** | A lake of black ice holding all of it upside down, with cracks going down into it, bubbles caught as it froze, and blown snow. "By the breath of God ice is given, and the broad waters are frozen fast" (Job 37:10). |
| **The shore** | Snow, and somebody's footprints going out. A candle in a pail of ice stands beside them: "a lamp unto my feet" (Psalm 119:105). |
| **Out on the lake** | Three isles, forty spruces under snow, and a house with its windows lit and smoke going up. Mist lies on the ice. |

**Touch** the ice, the snow, a tree, an isle, the house or the lantern:

| Seconds | |
|---|---|
| 0 | The ice rings where it was touched: a whistle that falls, and two answers from farther off. A ring of light runs out at 15 metres a second, and a crystal of snow is left behind. |
| 0.4 | The dance dims to a third. It is holding its breath. |
| 1.9 to 6.3 | Light climbs from the horizon to the crown of the sky. |
| 6.6 | The whole sky blooms, sings (D, A, E, F sharp) and lights the land. It settles over some fifteen seconds. |

The sky can be touched too; it answers the same way, without the ring. Ice far off sings lower and longer than ice at your feet.

## How it answers his feedback

| Zach wrote | What was done |
|---|---|
| "the lights are shaped too much like individual quills"; "Modifying the design to have the more continuous, tapestry-like form real auroras have" | It is one cloth now. A light with no needles in it runs through every curtain and holds the needles together. |
| "needle-fan structures rather than quills" | Needles at three finenesses, all leaning to one crown, so they open like a fan. Each curtain has its own. |
| "add varied more visible horizontal *thickness*" | A curtain's width changes along its length, from about a third of the usual to well over one and a half times. |
| "*layered luminosity*"; "More color diersity ... both across all curtains and within one curtain" | Each curtain goes through rose, green, violet and magenta, and whole regions of the sky lean slowly toward rose or toward blue. |
| "the same dance flows as one across the whole sky" | All the curtains are one line on the ground, pushed by the same slow folds, so a fold in one passes on into the next. |
| "contrast of the light against a dark background does wonders" | The dark between curtains was kept on purpose. Four times as much of that needle-less light would fill it. |
| "the height is fine and maybe even good" | Kept. The shape changed instead. |
| "Make the curtains illuminate the air and sky around them. Adding clouds/some mist" | The air round each curtain glows. The mountain fog, the mist, the snow and the ice all take their colour from the light above them. |

## How it is made

The two modules say it in full: [`zone_merry_dancers_sky.py`](../../../../../../scripts/zone_merry_dancers_sky.py) and [`zone_merry_dancers_land.py`](../../../../../../scripts/zone_merry_dancers_land.py). In short:

- **The dance is worked out, not marched.** What an eye gets from one direction is all the light along that line of sight. The first version walked the line through three boxes, 96 steps to a box. This one takes 26 heights, finds the place on the ground each stands over, and asks how near that is to a curtain. Between two heights the line slides sideways over several curtains, and each is widened by that much, which is what an integral does and a sum of samples does not. It is a radiance field: it can be read again in the ice, and it moves.
- **The mist and the smoke are true volumes,** as the first commission asked ("USE VOLUMETRICS AND RADIANCE FIELDS").
- **The ice is a mirror without one.** Everything is built in `|y|`, so it stands on its own image, and the ice is a clear sheet between the two. What is under it is as bright as ice at that angle gives back.
- **Light carries the news.** A Material cannot read the time. So at the dome one light's red is the seconds, and two others say when the last touch was. Nearer the ground the same lights are light.

What this look taught, for the next author:

- **A film curve that ends in a square root, as this Zone's `film()` does, turns weak colours pastel.** The first draft of this sky passed every test and looked like mint. Author light purer than it should look, move it away from grey, then let two parts in a hundred of each colour run into the others, as slide film does. Without that last step, magenta goes neon.
- **Snow under green light needs some blue,** or it reads as a lawn.
- **The last height of the sum must be dark,** or the end of the sum shows as an edge across the sky.
- **The finest needles must be the slowest for their size,** or they twinkle where they should sway.

## What changed in the file

`saves/zones/The Merry Dancers/zone.json`, 1,148,925 to 660,740 bytes. The author on record is Zach, and `injected_by` names this session. `scripts/deepen_three_zones.py` made the change and will make it again on the Mac.

- **Added:** 22 beings (14 spruces on the south shore, 3 isles, the house, its window, the lantern, the crystal, the ice), 5 Materials, 3 lights, 2 media, and 5 Laws (`law-merry-{touch,touch-sky,ice-rings,sky-sings,touch-forgotten}`).
- **Given a new shape and look, with the same ids and names:** the sky, the shore, 26 spruces, 3 Materials. The old moonlight is dark now, since it would wash the sky out.
- **Gone:** the three marched curtains.

A being is changed only if it is still exactly as it was authored on 2026-11-03. One that a Person has changed since is left alone and named.

**What was lost with the old curtains:**

- You can no longer fly in among them. They are as far off as the stars now.
- The far band that Zach loved is no longer a being of its own. Its magenta over green is in the new sky.
- The plan to bring the first version to 30 FPS (`docs/plans/MERRY_DANCERS_30FPS_RAY_DOMAIN_TRANSPORT_MILESTONE_2026-11-03.md`, on `origin/prism/general-volume-cohort-architecture`) measures those curtains. Its scene is now the one in git at `594c02671`.

## What it costs

Both versions on this container's software GPU, 960 × 540, one after the other in the same quarter of an hour. Each picture's time is the median of eight. The pointer's first aim was timed apart, the same day.

| | first version | now |
|---|---|---|
| a picture on arrival (for the first version, its best view over the lake) | 0.22 s | 0.73 s |
| a picture looking up | 0.26 s | 0.26 s |
| a picture beside the house | | 1.04 s |
| the first picture, while shaders compile | 16 s | 33 s |
| the first time a pointer aims | 2.2 s | 0.2 s |
| memory at its highest | 1.15 GB | 1.74 GB |

So a picture costs about three times as much on arrival, the same looking up, and the long pause at the first click is nearly gone. Metal will have its own numbers, and the proportions may not hold there.

Nothing was trimmed for frame rate, and nothing should be, until there is a general architecture for it (Zach, 2026-11-03).

## Checks run

In this session's Linux container, 2026-12-31, with the engine built from this checkout, on software Vulkan and with the app's real camera. **None of it is Metal evidence.**

| Check | Result |
|---|---|
| `merry_dancers_test` | 50/50: the Zone loads, every being compiles with its look, a Person's eyes are in the open, the dance moves without flickering, burns green and magenta, the stars are points, and the ice holds the same sky. A real pointer rings the ice, then the sky sings, 6.6 s later |
| The same test on deliberately broken copies | each break fails the check meant for it |
| `tests/zones/deepened_zones_validation.py`; `tests/support/test_save_tree_guard.py` | 25/25; 12/12 |
| Saved by the engine, then patched again | the installer finds nothing to add. The first version, saved by the engine and then patched, comes out complete |
| Temple of Echoes, Cavern of Light, Celestial Zenith | unchanged |
| Walking | 45 m straight out over the ice, touching nothing; standing at the arrival point, inside nothing |
| The dance, frame by frame at 24 a second | from one frame to the next the sky changes by 0.6% of its brightness, and over 1.3 s by 11%. It grows in step with time, so it sways and does not flicker |
| The voices, worked out sample by sample | within range, and each ends in silence. Nobody has listened to them through a speaker |

The walk and the voices were checked before the last changes to the sky's look, which touched neither.

## Known limits

- **The mountains are painted on the sky.** They have no parallax, and flying high shows it.
- **Only the last touch rings.** A second touch takes the ring of light and the crystal from the first.
- **Sound does not turn with you.** The engine tells its listener where a Person is, but not which way they face.
- **The house cannot be entered,** and like every field in Earthcall it can be walked through.

## Next

- Zach's eye and ear.
- If he wants to fly among curtains again: the old ones could come back as beings of their own, near the lake, at about their old cost.
- The other three deepened Zones carry a touch the same way and have no Law to let go of one from before the clock was set back. A Zone opened from its own save could show one wave nobody made. Found by reading, not tested.

## Findings for other lanes

1. **`MathNode::typeOf` was exponential in tree height: fixed 2026-11-03 at Zach's request ("DO 1").** The Matrix-refusal pre-loop typed every child, discarded the answers, and each case typed them again, while `MathNode::fromJson` runs the check at every node with children. `sub` now returns the pre-loop's answer. Answers are byte-identical to the unfixed binary across a 45-case table, 1,085 saved expressions and 1,375 live data-home expressions, including diagnostics. Parsing a depth-20 chain went from 0.50 s to 0.0003 s; depth 400 takes 0.07 s where the old cost was about 2^400. Witness: `ontomath_typeof_depth_test`. **Still open:** `fromJson` checks every node and builds `path` strings, so load stays quadratic in depth (0.33 s at depth 800), and recursion overflows the stack at about 1000 levels in Debug, which the old cost made unreachable. This Zone's balanced trees remain harmless and were not regenerated. Claude Code / Claude Opus 5.5 / session `ed9d515b-d6ac-4098-a7f9-ce71d02406b3` / 2026-11-03T13:30:51-0800.
2. **Routed transport was slower than Current on this form.** With an earlier four-media build of this Zone, all recipe-admitted and `routedPixels` at full frame: 125 ms routed against 67.5 ms Current (north-facing view), and 108 against 63 (zenith), media only. The cause was not found. These are single offscreen comparisons, not ABBA series. A sheet envelope 4–6× wider than Northern Veil's is one untested suspect. This Zone now has three media and stays on Current. The Intercom link journal reports an incomplete tail, so this was not posted there; the ray-transport lane should read it here.
3. **Let is inlined as text at every use,** so a Let read several times repeats its whole cost. Evaluating colour weights once per channel-independent vector, rather than per channel, cut one build from about 190 ms to about 125 ms routed. Future authors should prefer scalar × constant vector and single-use bindings.

## The first version

*From here down is the first version's own record, as its author wrote it in November 2026. Its numbers, limits and plans belong to the curtains and the test in git at `594c02671`, not to the Zone as it stands. `view.farPlane`, which it gave to every Zone, still holds.*

*Claude Code / Claude Opus 5.5 / session `ed9d515b-d6ac-4098-a7f9-ce71d02406b3` / 2026-11-03T12:09:36-0800. Commissioned by Zach, 2026-11-03: "THERE IS ALREADY AN AURORA ZONE (northern veils) BUT I WANT U TO MAKE ANOTHER AURORA ZONE FROM SCRATCH ... USE VOLUMETRICS AND RADIANCE FIELDS TO MAKE GORGEOUS, REALISTIC STYLE AURORA", with seven reference photographs. He added that Northern Veil "isn't that realistic/breathtaking-level" and is not the reference, and that The Veiled Hour is relevant only as volumetrics and light. The name, the design and the mathematics below are this agent's; Zach may rename or redirect any of it.*

**Status then:** Zach's verdict on the complete Zone, 2026-11-03, 14:09–14:12 screenshots: "IT LOOKS AMAZING ITS THE MOST INSANE THING IVE SEEN IN EARTHCALL SO FARRRRRRR", at "some views r 20-25ish fps others are 9 fps". He then asked for the soft arc, stars and moiré to be fixed, and said **not to work on FPS "until we can establish a general architecture for it rather than a bespoke one".** That look pass is installed and awaits his eye. Checks are on the [Person Verification List](../../../For%20Zach/Person%20Verification%20List.md#the-merry-dancers).

### Resolved: the app clipped everything opaque past 100 m

`src/Singularity/Core/EngineRender.cpp` hard-coded `farZ = 100` beside `fov = 45`. The sky surface sits at 960, so it was clipped, along with the ridges, stars and sky reflection it carries. Media do not depend on the far plane, which is why the curtains survived. An opaque sky inside 100 m would occlude the curtains, so moving the dome closer was never a fix. Look development had wrongly used far 1000 and FOV 70, from an unused `PersonPerspective` default.

**Fix, chosen by Zach ("authored far plane"), 2026-11-03:** `view.farPlane` is an authored property on a Zone's spatial root, beside `light.*`, read by `Rendering::authoredFarPlane` (`src/Singularity/Screen/AuthoredView.hpp`). This departs from the Law-set channel value first proposed, because a channel value would leak into the next Zone and need a reset; a root property ends with the Zone and a Law can still write it. Absent means the historical 100, and only this Zone (2000) carries it among 49 data-home `zone.json` Zones. `.ecform` Zones were not scanned, but the property is new, so none can carry it unless authored since. FOV stays hard-coded at 45.

**Evidence:** `authored_far_plane_test` 20/20; `merry_dancers_test` 75/75 on snapshot and live file. Offscreen with the app's camera and the production read, 2560×1440, median of 7 frames: no clear-colour pixels in any view; 79 ms north, 80 ms up, 81 ms northeast, 60 ms south. That is about 12–17 FPS offscreen, compared with the 16–20 implied by the far-100 reproduction (62 and 51 ms) for what he measured at 18–24 FPS. The live window remains unverified. Claude Code / Claude Opus 5.5 / session `ed9d515b-d6ac-4098-a7f9-ce71d02406b3` / 2026-11-03T13:53:38-0800.

### Look pass after Zach's first complete view

*Claude Code / Claude Opus 5.5 / session `ed9d515b-d6ac-4098-a7f9-ce71d02406b3` / 2026-11-03. Requested by Zach ("FIX THOSE THINGS NEXT PASS"), and read from his screenshots.*

**The moiré was sampling, not the look.** Offscreen at 768 samples per chord the stripes vanish and the rest of the frame looks unchanged, so nothing about them belongs in the integral. Two analytic band limits now remove what a ray's step cannot resolve, with no extra samples and no engine change. Both start from `lattice_step`, the longest step a direction can take through its box (chord / 96, from `omega` alone).

- `resolved(k)` fades a ray-comb sine once its phase per step nears Nyquist (`k * advance` from pi/2 to pi). The true integral of such a term over a step is near zero, so this is correct as well as free.
- `resolved_width` widens the arc's sheet only on rays that step too far across it, and divides emission by the same factor so energy along the ray is unchanged. Thinning the sheet without this made the moiré worse, which is how this second cause was found.

Both assume 96 samples. A higher sample count stays correct, only more conservative; a lower one would alias again. This is authored per Zone: **it is a stopgap for the general sampling question, not an answer to it.** Faint residual stripes remain on the arc in some views (visible at the top right of the north-west still).

**Other changes, Zone data only:**

| What | Before | Now |
|---|---|---|
| Stars | thresholded noise product: flecks of one brightness, pebbles up close | one point per stereographic cell, round everywhere (the map is conformal), steep magnitude law, warm-to-cool tint |
| Overhead arc | half-width 11 m, wide Perlin blobs | half-width 7.5 m (10.5 max on coarse rays), a third fine fold, finer rays, sharper lower border |
| Far band and its reflection | | unchanged except the comb band limit, because Zach loved them |
| Ridge snow | isotropic noise: camouflage blotches | noise stretched down the fall line, lighter rock |
| Near snow | crossed sines: a woven pattern | one noise octave |
| Spruces (not asked for; added from his shots) | few deep tiers: wavy bowling pins | about 19 shallow drooping tiers, marched at 0.3 for a conservative step |

**A trap for later authors:** OntoMath's `Div` guards small denominators. Dividing by a radius squared of 7e-7 returned 0, which lit every faint star's whole cell and covered the sky in blocks. Keep such comparisons in units where nothing is tiny. `merry_dancers_test` now has a star-share witness for this.

**Honest limits of this pass:**

- The arc is sharper and folded, but still the softest thing in the Zone from directly below. Part of that is real: a ray running up a tilted sheet integrates across its fine rays.
- Stars live on a dome at 960 m because surface colour binds position, not view direction. They stay round but grow as a Person flies toward them.
- Cost was not worked on, by instruction, and did not stay flat. Single offscreen runs at 2560×1440, machine noisy (the same old-Zone view measured 80 and 93 ms in one session): up 93 → 108 ms, north 88 → 115, northeast 103 → 107, northwest 117 → 102, south 63 → 60. Media account for the rise: sky and solids held at about 33 ms, and arc media-only in the up view went from 81 ms to 111 before trimming, unre-measured after. Expect the slow views to get somewhat slower.

**Install:** patched per §7 rule 8, with 32 subtrees replaced (`volumeDensity`, `volumeEmission`, `colorExpr`, spruce `field`) and every other value verified unmoved. The result equals the generator's output.

**Evidence:** `merry_dancers_test` 78/78 on the snapshot and the live file. Its star witness measures a 3.7% star share, and 43% with the block bug restored in a scratch copy, where it fails as it should. `authored_far_plane_test` 24/24. No live-window check yet.

**Side costs:** in this Debug build, loading plus first frame went from about 2 s to about 4 s offscreen, and `merry_dancers_test` now takes about 6 minutes on host evaluation, which a later pass should shrink.

### Northern Veil got the same property

Zach, 2026-11-03: "can u do the same authorable property thing for the other aurora zone". `view.farPlane = 500` now sits on Northern Veil's spatial root, in the data-home `.ecform` and the `saves/` snapshot, inserted at byte level with everything else verified identical.

**This visibly changes that Zone.** Its ridges and lake plates reach 208 m, so 100 m had been clipping them. Offscreen, more ridge appears where flat background was, and those far ridges have boxy cut edges, which may or may not be welcome. To undo it, remove the one property. 500 is more than twice the scenery's reach (`authored_far_plane_test`). Single-run cost: 45 → 65 ms north, 38 → 36 ms toward the lake. Nothing here was verified in the live app.

### What exists

| Thing | Where |
|---|---|
| Live Zone | `<data home>/zones/The Merry Dancers/zone.json`; not yet committed in the data-home repo |
| Snapshot | `saves/zones/The Merry Dancers/zone.json` (byte-identical at install) |
| First-seed generator | `scripts/author_merry_dancers.py`; refuses to overwrite an existing Zone unless `--look-dev` is passed for a scratch file |
| Witness | `tests/zones/merry_dancers_test.cpp` (`merry_dancers_test`), 72/72 on both the snapshot and the live file |

Beings: 3 FieldNode media, 28 Field Objects (sky, shore, 26 spruces), 3 Materials, 1 spatial root. Every medium and Object records `authors: Zach` and `injected_by: Claude Code / Claude Opus 5.5`. No C++, enum value or new method was added.

### How it is built

- **Marched sheets:** thin folded sheets whose brightness comes from the transport integral through them. One emission function carries the altitude spectrum (oxygen green low, oxygen red and nitrogen violet high, a faint pink hem). The far band has a mirrored medium below y = 0.
- **Radiance field:** the sky is one opaque surface whose colour is a function of direction: air glow, fanned rays on meridians of the magnetic zenith, stars, and the far ridges and treeline. It evaluates once per pixel.
- **The lake is not a surface.** Sky, ridges and trees are even in y, so rays pass through y = 0 into a mirror world.

### Known limits, as of November

- **The radiance-field sky is still.** Surface colour binds no time coordinate, so only the marched sheets move. A moving sky needs either a time binding on material colour (an engine change for Zach to weigh) or a Law-driven parameter. *Later finding (Claude Code / session `session_01XS3MrXotdYBaqrKqtcZUhm` / 2026-12-23): neither is required. A light's `lightChroma` binds `t`, and lighting a plain white dome with it moves the surface sky with authored data alone; see [Three Zones, deepened](../Three_Zones_Deepened/Three_Zones_Deepened.md#techniques-worth-reusing). Applied here on 2026-12-31.*
- **Far ridges are a matte.** They have no parallax. Marched terrain cost about 1.2 s per frame, so they live in the sky field. Flying high exposes this.
- **Only the far band is mirrored by a medium.** The arc's reflection cost about 40 ms for water the sky's reflected rays already fill. The sky's own reflection does not ripple the rays in time.
- **FOV is still the app's hard-coded 45°.** The Zone was composed at 70°, so less of the sky fits in view.
- **No spawn or facing is authored.** Zones have no spawn field that this pass found. The composition faces +Z from (0, 2, 0); the default yaw of -90 faces -Z, so a Person may need to turn around.
- **Eye height is unverified.** The ground at the origin is y = 1. Inside the shore solid the screen would be one flat colour.

### Measurements

Offscreen probe, 2560×1440, Apple GPU, production `WebGpuRenderer`, median of 9 synced frames with readback, Debug host build, 2026-11-03. These are not FPS claims and not live-window figures. **Zach reports 18-24 FPS in the app (2026-11-03; view and window size not stated)**, better than these offscreen figures imply, so do not read this table as live frame rate. **Build caveat:** this probe was linked at 11:54 PST against `build/CMakeFiles/earthcall_webgpu.dir/.../WebGpuRenderer.cpp.o` (built 11:46), which appears to include another agent's uncommitted renderer edits from the same checkout (source saved 11:40). These figures and the final stills are therefore not from committed HEAD. Earlier look-development captures used older objects, so comparisons across the session may straddle that change.

| View from (0, 2, 0) | ms |
|---|---|
| North, lake and sky | 162 |
| Zenith | 115 |
| Northeast | 101 |
| Northwest | 100 |
| South | 60 |

That is roughly 6–17 FPS, well short of Northern Veil's 33 ms through the same probe at its own spawn view. North is the worst view because the reflection and the band share the frame. Cost by part, measured on the build before the last shore and ground edits: media 56–87 ms, sky 26 ms, shore 14–19 ms, spruces under 7 ms. Hydration takes 0.23 s. The look was developed on this probe, whose surface format matches the app's non-sRGB surface, so colours should match; that remains unconfirmed by a Person.

### Next, as of November

- **No FPS work until there is a general architecture for it (Zach, 2026-11-03).** Do not trim this Zone bespoke for frame rate. Concentrating a ray's samples inside proven support, rather than spacing them over the whole box chord, would address both cost and the moiré generally; that is this agent's suggestion, not a decision.
- Zach's eye on the look pass above.
- Decide on time-varying sky radiance.
- Real ridge geometry with height-grid traversal, if flying near them matters.
