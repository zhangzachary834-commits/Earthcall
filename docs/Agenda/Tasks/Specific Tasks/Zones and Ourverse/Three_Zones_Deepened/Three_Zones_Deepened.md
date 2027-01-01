# Three Zones, deepened: Temple of Echoes, Cavern of Light, Celestial Zenith

*Claude Code / session `session_01XS3MrXotdYBaqrKqtcZUhm` / 2026-12-23, continued 2026-12-31. Commissioned by Zach: "GO INTO SEVERAL ZONES AND MAKE THEM WAY COOLER", then "AND DONT ADD A NEW LINE OF PRODUCTION CPP FOR THIS". Zach set the task and the constraint. The choice of Zones, the designs and the Scriptures they answer to are this session's, offered for Zach to keep, change or throw out. Later the same day, asked about three things this session had found and left alone, Zach answered: "YES STAND THE PILLARS UP AND FIX THE FLOOR AND ALTAR". [That is done](#stones-floor-altar). On 2026-12-31 he asked again: "NOW PICK ONE OF THE ZONES U WOKRED ON EARLIER AND MAKE THEM LOOK EVEN BETTER!!!!!!!! (not the garden zones though)". This session picked [Celestial Zenith](#hour-before-dawn). Told that the Temple's own cube had gone dark, he answered the same day: "FIX THE TEMPLE CUBE". [That is done too](#temple-cube).*

**Status:** authored, patched into this checkout's `saves/`, and seen only in offscreen stills. **Not in the live data home**, which this cloud session cannot reach. Zach's eye is still to come: [Person Verification List](../../../For%20Zach/Person%20Verification%20List.md#three-zones-deepened).

**C++ dependency: none added,** in December's first pass or on the 31st. `src/` is untouched. A viewer and a pick/collision probe were compiled in this session's scratch folder and are not in the repository.

## To see them live

**Rebuild first.** Celestial Zenith's look needs an Earthcall built from 2026-12-25 or later ([why](#engine-needed)). An older build draws it black or wrongly lit, or stops as you go in.

Then quit Earthcall. A running app holds these Zones in memory, and its next Save Zone would write over the patch.

```
python3 scripts/deepen_three_zones.py            # dry run: lists what would be added
python3 scripts/deepen_three_zones.py --apply    # patches the live data home
```

It needs `msgpack` (`python3 -m pip install msgpack`) because these Zones are stored as `.ecform`. It adds by stable id and leaves alone whatever is already there, including one of these beings after a Person has changed it. The exceptions are the ones Zach asked for: in Celestial Zenith [a repair](#stones-floor-altar) and then [a better look](#hour-before-dawn), and in the Temple [the cube's light](#temple-cube). The same script also carries [The Merry Dancers](../The_Merry_Dancers/The_Merry_Dancers.md), made again the same day and given mountains and a higher sky on 2027-01-01; `--zone` picks one Zone. Running it twice is safe, and any earlier version of this script is brought up to date. Old files are copied to `Earthcall-zone-backups/`, beside the data home and never inside it. The rules it follows are [FIRST_MOVER_AUTHORING §7](../../../../../architecture/law/FIRST_MOVER_AUTHORING.md).

## What is there now

Every being that was already in these Zones is where it was, with every value it had, except the fourteen in Celestial Zenith that Zach asked to have repaired. Four of that Zone's materials (gold, obsidian and the two glows) also gained an answer to light, and kept every number they had.

| Zone | Before | Added | Touch |
|---|---|---|---|
| **Temple of Echoes** — "Deep calls to deep" (Ps 42:7) | one white cube in the dark | six nested rings of arches centred on the cube, each 1.7 times the last; an open crown of sixteen ribs; a fall of light through its eye; three turning halos; still water that mirrors all of it. Gold fronts of light leave the cube and blue ones come home | the cube, a halo or the round stone: a chord, and a wave of light out through the rings |
| **Cavern of Light** — "The light shines in the darkness" (Jn 1:5) | a cube with seventy tori inside it, all at the origin | a 92 m cavern with stalactites; one shaft of day resting on those beings; six crystal clusters; glow-worms; caustics; lake mist; stepping stones | a crystal: its tone, and a ring of light across the hall |
| **Celestial Zenith** — "the morning stars sang together" (Job 38:7) | an altar, a gold ring, twelve stones, twelve lights | [the hour before dawn](#hour-before-dawn) over a sea of glass: the Milky Way wheeling about one Morning Star; twelve beams from the Zone's own lights to it; three turning bands; gold bindings on the stones; twelve crystal stars; an altar of three steps with horns and twelve jewels. The stones, floor and altar were first [repaired](#stones-floor-altar) | a star: its note, and all twelve leap in turn |

Files: `scripts/deepen_three_zones.py` (installer), `scripts/zone_temple_of_echoes.py`, `scripts/zone_cavern_of_light.py`, `scripts/zone_celestial_zenith.py`, `scripts/zone_celestial_zenith_light.py` (how each thing there answers light), `scripts/zone_deepening_math.py`. New Laws, all authored by Zach at authority 0 with this session as injector: `law-temple-echo-{call,wave,halos}`, `law-cavern-crystal-{ring,bloom}`, `law-zenith-{star-sing,stars-breathe,bands-turn,song,heavens-turn}`.

<a id="stones-floor-altar"></a>
## Celestial Zenith: the stones, the floor and the altar

The seed (`scratch/generate_zenith.py`) wrote half-sizes, and its positions prove it. Stones 10 m high are centred at 5, an altar 2 m high at 1, and a floor 2 m thick at −1, so all three meet at y = 0 and each light hovers half a metre over its stone. Two engine facts hid that: a Cylinder's length runs along its local z, and the Cube and RoundedBox kinds are always one unit across, whatever their `shapeParams` say.

| Being | Was | Is |
|---|---|---|
| `zenith.pillar.0.base` … `zenith.pillar.11.base` | lying along z | standing from y = 0 to 10, in the same places (`transform`, `targetRotation`) |
| `zenith.floor` | a 1 m cube | 200 m across and 2 m thick, its top at y = 0 (kind and `materialId` changed, `field` and `fieldExtent` added) |
| `zenith.altar.base` | a 1 m rounded box | 8 × 8 m and 2 m high, edges rounded by 0.5 m (kind changed, `field` and `fieldExtent` added); [reshaped inside that size](#hour-before-dawn) on 2026-12-31 |

Each of the fourteen now carries an authored `mended_by` property with Zach's words, who did it, and what it was before. For the floor and altar that includes the seed's own sizes, because Save Zone resets `shapeParams` on a Field.

- **Why Fields.** A stretched unit box would stretch its rounding too. A box's flat faces also draw as meshes, before every Field, so nothing behind them can show through.
- **The floor is the sea of glass.** It has its own material, `material.zenith.floor`: near-black obsidian at opacity 0.35, over an authored mirror image of the stones, lights, ring and altar. It is last in the Zone's object list because see-through Fields blend in list order. If something is added after it and its reflection disappears, that is why.
- **What followed.** This session's own bindings, reflections, bands, sky light and `law-zenith-bands-turn` were redrawn to fit. Its two media below the floor were removed, because the floor now hides them. Its inlay of light on the floor followed on 2026-12-31, when the floor took over that figure.
- **How it stays safe.** Each repair names the old value and the new. If a being holds anything else, a Person has changed it, and the installer leaves it alone and says so.

**Arriving from a fresh launch.** The camera starts at (0, 0, 3) and Zone switching keeps that place, which is inside the altar's eight metres. While the altar was one block, a Person's eyes were in the marble. Since 2026-12-31 they are above the middle step, facing the stone, and nothing pushes them. Their feet are still at floor height, in the marble: the engine stands a Person on the top of a being's box, not on its shape, so nobody can climb the steps, only pass through them. No Zone can author an arrival point today, and a Law may not move a Person without their consent, so this is disclosed rather than worked around.

The gold ring's lowest point is where the seed put it, 1.5 m above the floor. The altar's top is at 1.70 m, so the ring stands set in the stone.

<a id="hour-before-dawn"></a>
## Celestial Zenith: the hour before dawn

*2026-12-31. The choice of this Zone, the hour, and everything below is this session's design, offered to Zach.*

"Until the day dawns and the morning star rises in your hearts" (2 Pet 1:19). Dawn stands behind the altar, gold at the horizon and above it the scarlet, purple and blue of the tabernacle's curtains (Exod 26:1), over "a sea of glass mingled with fire" (Rev 15:2). Overhead the Milky Way turns once in half an hour about "the bright morning star" (Rev 22:16). The dawn does not turn.

| Being | Before | Now |
|---|---|---|
| ring, bindings, bands | yellow paint | no paint at all. Each point works out where a mirror there would look and gives back the sky in that direction, so gold holds dawn on one side and night on the other, and changes as you walk |
| the twelve stones | flat dark glass | fluted obsidian with gold flecks and cracks mended in gold, lit near the top by its own lamp |
| the twelve lights | a flat colour | smoke lit from within |
| the twelve small stars | a flat colour | cut crystal: the eye's ray bends going in, is thrown back by a far facet and bends again coming out |
| the altar | one rounded block, 8 × 8 × 2 m | inside the same size: three broad steps and a smaller stone with four horns, a panel on each side lit from within ("its lamp is the Lamb", Rev 21:23), and twelve cut jewels, three to a side. Top at 1.70 m, horns to 1.87 m |
| the floor | a glow laid over the glass | the twelvefold figure and its outward wave are in the glass itself, which now returns the dawn |
| smoke of incense | | a thin column rising from the altar in the star's light (Rev 8:3-4) |

The altar's ledges, horns and steps are Ezekiel's (Ezek 43:13-17); Exodus forbids steps at the earlier one (Exod 20:26). The jewels are the twelve on the high priest's breastpiece, one for each tribe (Exod 28:17-21).

**Changed that Zach had already seen and approved:** the altar's shape and height. **Kept:** all 60 beings, their places, the altar's footprint and field box, every number in his four materials, every interaction. His marble material is still in the file, but no being wears it now: the altar has its own, `material.zenith.altar`.

<a id="engine-needed"></a>
**What it needs of the engine.** No change, but a build that has three already on the default branch: `environmentResponseExpr` reaching the shaders (`4ce237c15`), noise allowed inside it (`c65cf891d`), and meshes reading every light (`74f9fdcd1`, late on 2026-12-24). A viewer built on 2026-12-23 drew the Zone black. The installer says this last, after any change to this Zone.

## Techniques worth reusing

These are authored data over what the substrate already does.

1. **A sky that moves.** [The Merry Dancers](../The_Merry_Dancers/The_Merry_Dancers.md) had recorded its surface sky as still, because a Material's `colorExpr` binds no time, and expected a moving one to need an engine change or a Law. (It moves this way itself since 2026-12-31.) A light's `lightChroma` does bind `t`, and it reaches surfaces through the ambient term, which ignores the normal. So the dome is plain white (ambient 1, diffuse 0) and its light is the sky. Set the light's radiance to 0 and gate its colour by distance, or it will tint everything inside the dome. Give every *other* light a finite reach too, or it washes the dome.
2. **A light's position as a parameter.** Fields cannot read arbitrary properties, but a Law can write `origin.y`, and a light's colour is a field of `p - origin`. With radiance 0 the direction no longer matters, so height is free to mean *seconds since the touch*. One property then carries a whole expanding wave.
3. **Still water without a reflection pass.** Write the form in `|y|`. A ray crossing y = 0 enters the mirrored world. Darken below the line, gate direct lights to their own half, and lay a thin emissive medium at y = 0: it brightens near the horizon by itself, because the path through it lengthens.
4. **Repetition without nested folds.** `Let` lowers to its expression's text at every use, so chained reflections grow threefold each. For n bays, take the largest projection onto n directions as `a` and `sqrt(r^2 - a^2)` as `b`; nothing nests.
5. **`exp` ahead of a wavefront overflows.** `0 * exp(big)` is NaN and draws black. Clamp the argument first.
6. **Polished things, without a reflection pass.** `environmentResponseExpr` binds the way a surface faces (`n`) and the way to the eye (`wo`). Mirror one about the other and evaluate the dome's own sky expression in that direction. The cost is one more sky per pixel. It sees the sky and not its neighbours, so a contact that matters (the ring in the altar, a jewel in its setting) is darkened by hand.
7. **Work out in the colour what an answer needs in many places.** `colorExpr` is evaluated once per point and reaches the answer as `surfaceColor`: three free numbers, whatever they mean. A `Let` in the answer would be written out at every use.
8. **Round things about N axes** need only the squared distance to the nearest axis, `r^2 + R^2 - 2Ra`. For the gold on the twelve stones that took 890 operations to 115 (`from_nearest`).
9. **Give `Noise` its place as one vector.** Pushing x, y and z separately writes the push three times, and a chain of octaves multiplies it. The sky went from 582 noises to 90 (`noise_at`).
10. **Shape is what costs.** A field's shape is written out again for every light and every sample of its normal, and each power is a call to a function with seven branches. The first version of this altar ran the compiler out of memory at about 14 GB. `plainly()` writes squares and cubes as products where that is shorter.
11. **A flat being's first click.** Picking meshes a Field on the CPU, by default 24 cells each way however flat it is. An authored `fieldCellSize` of 0.27 took the altar's first click from 445 ms to 243 ms.
12. **Thin sheets of light without marching, deeper colours, and ice that mirrors** came later, with The Merry Dancers: [how it is made](../The_Merry_Dancers/The_Merry_Dancers.md#how-it-is-made).

<a id="checks-run"></a>
## Checks run

All in this session's Linux container, 2026-12-23. The pictures came from the production `WebGpuRenderer` on lavapipe (software Vulkan), offscreen, with the app's camera (FOV 45, authored `view.farPlane`). **That is not Metal evidence, says nothing about frame rate, and nobody has seen the live window yet.** Celestial Zenith's rows are from after the repair; [its second look](#checks-dawn) was checked again.

| Check | Result |
|---|---|
| Every view of the three Zones | drew, 0 field programs refused |
| Laws | load as authored and enabled (3, 2 and 4). Clicking the Temple's own cube, a crystal and a star each fired its Law; the wave lights and all twelve stars moved |
| Engine Save Zone after four seconds of running Laws, compared with Save Zone on the unpatched Zone | original beings and materials identical, apart from the repaired floor and altar (float rounding, and `shapeParams` reset); the stones still upright and the floor still last; none of the 53 new beings or 22 new fields lost; `lawRefs`, `view.farPlane` and `fieldCellSize` kept |
| The engine's own pointer pick (`Object::raycastFace`) | from standing height: the cube, the Voice Stone, all six crystals and the stars aimed at each answer, as do the floor, the altar, a stone and a light in Celestial Zenith. After the first ray, about 0.01 to 0.15 ms |
| Zone files the engine does not load first | `zone.json` was patched beside `zone.ecform` for the Temple and the Cavern. Celestial Zenith's is an older seed with no `spatialRoot`, so it was left alone |
| Arrival point against the engine's collision | inside nothing in the Temple; in the Cavern the shore lifts the Person 4.5 cm; in Celestial Zenith [inside the altar](#stones-floor-altar) |
| `tests/zones/deepened_zones_validation.py` (new) | 12/12 then, 17/17 and, with The Merry Dancers, 25/25 on 2026-12-31, 27/27 on 2027-01-01: adds only, dry run writes nothing, twice is once, a Person's later change is kept, backups stay outside the root, authorship on every being; the stones stand and meet the floor; a stone a Person has moved is left alone; the first version upgrades to the same Zone as a fresh install; the Temple's first version gains the cube's light and nothing else |
| `tests/support/test_save_tree_guard.py` | 12/12 |

Not run: any C++ test (no C++ changed), anything on a Mac, sound through a device. The notes were seen to be authored and their Laws to fire, not heard.

<a id="checks-dawn"></a>
**Celestial Zenith on 2026-12-31,** with the engine at `f87d111dd`:

| Check | Result |
|---|---|
| Seven views at 1280 × 720, and three through the app's own loop (`Core::Engine`) offscreen | drew; 0 field programs refused |
| Laws | all five load as authored and enabled. Clicking a star starts the song's light and moves all twelve; the bands turn; the sky turns 12° in a minute |
| Engine Save Zone after four seconds of running Laws | this version saved by the engine: the installer finds nothing to add. The version before, saved by the engine: upgraded in full |
| Seventeen pointer picks | thirteen as before. The other four were aimed at stars on the far side, which the old altar hid; those stars now answer |
| Old shapes against the shorter ones, 200,000 random points | at most 6e-13 m apart |
| Arrival, using the engine's correction loop | at the launch point nothing pushes a Person. Before, they were eased back 1.1 m over 400 frames |
| What changed in `saves/` | one Zone file, patched, and one new Law folder. Read back key by key against the old file |

<a id="known-limits"></a>
## Known limits and cost

- **Cost went up, probably a lot, when these Zones were deepened.** Each went from a near-empty scene to full-screen marched fields with four to seven lights and three to five media. No frame rate was measured, and none was tuned for, per Zach's standing direction that FPS waits for a general architecture.
- **Celestial Zenith's second look costs less than its first**, because it had to be written more tightly to compile at all. On this container's software GPU, both versions measured the same way on the same day:

| | first look | second look |
|---|---|---|
| to the first picture, 1280 × 720, no shader cache | 55.7 s | 16.9 s |
| the same at 480 × 270, and peak memory | 62.1 s, 6.2 GB | 16.7 s, 2.1 GB |
| each later frame, seven views at 1280 × 720 | 0.99 to 1.61 s | 0.28 to 0.83 s |
| seventeen first clicks together (CPU meshes) | 0.87 s | 0.92 s |
| the Zone file | 211 KB | 588 KB |

  Metal will have its own numbers, and the proportions may not hold there.
- **First entry will hitch.** Shaders compile, and the first pointer ray builds a CPU mesh of each field. The mesh part measured 1.4 s (Temple), 2.1 s (Cavern) and 0.6 s (Zenith, first look) here, against 3.7 s for The Merry Dancers on the same machine. An authored `fieldCellSize` on the sky dome removed about 2.5 to 3 s of it; The Merry Dancers' dome has had the same edit since 2026-12-31. Two more things a pointer does with that mesh, both met on 2027-01-01: [what the pointer taught](../The_Merry_Dancers/The_Merry_Dancers.md#what-the-pointer-taught).
- **The new walls do not stop anyone.** A field pushes a Person out by a few millimetres a frame, which is existing engine behaviour for every field. Running the engine's correction loop at 8 cm a frame, a walk straight through a Temple pier and one out through the Cavern's rock both came out the other side. Celestial Zenith's stones and altar could always be walked through, and still can. The Cavern's cube does stop a Person.
- **Pointing at far architecture is coarse.** Picking reads that mesh, not the exact field. The touchable beings were checked and answer correctly.
- **The Temple's cube is told which face is which by the light, not by its own shape.** Its light knows where each face is because the cube is where Zach left it. Turn or move the cube and the tones, and past 1.25 m the light itself, stay behind.

<a id="temple-cube"></a>
## The Temple's cube, lit again (2026-12-31)

Zach's white cube drew nearly black from 2026-12-24. Until then a mesh read one light's numbers and none of its fields, and this session's Temple leaned on that. `74f9fdcd1` made meshes read every light's fields, which is right, and the Temple's lights turned out to be dim where the cube hangs (0.06 to 0.65 as a front passes).

The remedy is authored data in a light of this session's own, `temple.echo.voice`, "The Call and the Answer", which stands at the cube's heart. Its colour now also lights whatever is within 1.25 m of it, and that is the cube and nothing else. **The cube, its material and its place are untouched.** One value changed in the Zone: that light's `lightChroma`.

- The cube is white, with a tone for each face and a bright line where two meet.
- The Call already left the cube's heart as a growing sphere. So each call now breaks through the six faces as a gold disc, washes over them and fades to white; two seconds later the answer comes home and leaves the cube blue for a moment.

Checked on lavapipe at 1280 × 720, old file against new: in four views (arrival, close, from 35 m, from behind) every pixel that differs lies on the cube, and the middle of its face on arrival went from (15, 15, 22) to (252, 243, 235). Later frames took 2.18 to 2.54 s with either file, so the cost is below what this can measure. An engine older than 2026-12-24 ignores the change and still draws the cube white, as it did.

One route was refused: a piece of its own for the ball, which would have cost everything outside it a single test. A light's colour accepts pieces cut by one coordinate (`lo` and `hi`) and not by a `where`.

## Found in the Zones, left alone

- **A touch from before the clock was set back.** A Zone's own save does not hold the world's time, so a Zone opened from it begins again at nought. If someone had touched something there before it was saved, the wave of that touch would come round once more with nobody there to make it. The Merry Dancers has a fifth Law that lets such a touch go; these three do not yet. Seen in The Merry Dancers, and by reading here; not tested in these three.
- **Cavern of Light's seventy tori are hidden** inside the cube at the same point.
