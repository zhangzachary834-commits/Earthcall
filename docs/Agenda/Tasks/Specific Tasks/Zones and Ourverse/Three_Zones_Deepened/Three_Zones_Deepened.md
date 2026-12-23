# Three Zones, deepened: Temple of Echoes, Cavern of Light, Celestial Zenith

*Claude Code / session `session_01XS3MrXotdYBaqrKqtcZUhm` / 2026-12-23. Commissioned by Zach: "GO INTO SEVERAL ZONES AND MAKE THEM WAY COOLER", then "AND DONT ADD A NEW LINE OF PRODUCTION CPP FOR THIS". Zach set the task and the constraint. The choice of Zones, the designs and the Scriptures they answer to are this session's, offered for Zach to keep, change or throw out.*

**Status:** authored, patched into this checkout's `saves/`, and seen only in offscreen stills. **Not in the live data home**, which this cloud session cannot reach. Zach's eye is still to come: [Person Verification List](../../../For%20Zach/Person%20Verification%20List.md#three-zones-deepened).

**C++ dependency: none added.** `src/` is untouched. A viewer and a pick/collision probe were compiled in this session's scratch folder and are not in the repository.

## To see them live

Quit Earthcall first. A running app holds these Zones in memory, and its next Save Zone would write over the patch.

```
python3 scripts/deepen_three_zones.py            # dry run: lists what would be added
python3 scripts/deepen_three_zones.py --apply    # patches the live data home
```

It needs `msgpack` (`python3 -m pip install msgpack`) because these Zones are stored as `.ecform`. It only adds, by stable id. Anything already there is left alone, including one of these beings after a Person has changed it, so running it twice is safe. Old files are copied to `Earthcall-zone-backups/`, beside the data home and never inside it. The rules it follows are [FIRST_MOVER_AUTHORING §7](../../../../../architecture/law/FIRST_MOVER_AUTHORING.md).

## What is there now

Every being that was already in these Zones is where it was, with every value it had.

| Zone | Before | Added | Touch |
|---|---|---|---|
| **Temple of Echoes** — "Deep calls to deep" (Ps 42:7) | one white cube in the dark | six nested rings of arches centred on the cube, each 1.7 times the last; an open crown of sixteen ribs; a fall of light through its eye; three turning halos; still water that mirrors all of it. Gold fronts of light leave the cube and blue ones come home | the cube, a halo or the round stone: a chord, and a wave of light out through the rings |
| **Cavern of Light** — "The light shines in the darkness" (Jn 1:5) | a cube with seventy tori inside it, all at the origin | a 92 m cavern with stalactites; one shaft of day resting on those beings; six crystal clusters; glow-worms; caustics; lake mist; stepping stones | a crystal: its tone, and a ring of light across the hall |
| **Celestial Zenith** — "the morning stars sang together" (Job 38:7) | an altar, a gold ring, twelve stones, twelve lights | a turning galaxy; a sea of glass with a twelvefold figure; twelve beams from the Zone's own lights to one Morning Star; three turning bands; gold bindings on the twelve stones; twelve small stars | a star: its note, and all twelve leap in turn |

Files: `scripts/deepen_three_zones.py` (installer), `scripts/zone_temple_of_echoes.py`, `scripts/zone_cavern_of_light.py`, `scripts/zone_celestial_zenith.py`, `scripts/zone_deepening_math.py`. New Laws, all authored by Zach at authority 0 with this session as injector: `law-temple-echo-{call,wave,halos}`, `law-cavern-crystal-{ring,bloom}`, `law-zenith-{star-sing,stars-breathe,bands-turn,song}`.

## Techniques worth reusing

These are authored data over what the substrate already does.

1. **A sky that moves.** [The Merry Dancers](../The_Merry_Dancers/The_Merry_Dancers.md) records its surface sky as still, because a Material's `colorExpr` binds no time, and expected a moving one to need an engine change or a Law. A light's `lightChroma` does bind `t`, and it reaches surfaces through the ambient term, which ignores the normal. So the dome is plain white (ambient 1, diffuse 0) and its light is the sky. Set the light's radiance to 0 and gate its colour by distance, or it will tint everything inside the dome. Give every *other* light a finite reach too, or it washes the dome.
2. **A light's position as a parameter.** Fields cannot read arbitrary properties, but a Law can write `origin.y`, and a light's colour is a field of `p - origin`. With radiance 0 the direction no longer matters, so height is free to mean *seconds since the touch*. One property then carries a whole expanding wave.
3. **Still water without a reflection pass.** Write the form in `|y|`. A ray crossing y = 0 enters the mirrored world. Darken below the line, gate direct lights to their own half, and lay a thin emissive medium at y = 0: it brightens near the horizon by itself, because the path through it lengthens.
4. **Repetition without nested folds.** `Let` lowers to its expression's text at every use, so chained reflections grow threefold each. For n bays, take the largest projection onto n directions as `a` and `sqrt(r^2 - a^2)` as `b`; nothing nests.
5. **`exp` ahead of a wavefront overflows.** `0 * exp(big)` is NaN and draws black. Clamp the argument first.

<a id="checks-run"></a>
## Checks run

All in this session's Linux container, 2026-12-23. The pictures came from the production `WebGpuRenderer` on lavapipe (software Vulkan), offscreen, with the app's camera (FOV 45, authored `view.farPlane`). **That is not Metal evidence, says nothing about frame rate, and nobody has seen the live window yet.**

| Check | Result |
|---|---|
| Every view of the three Zones | drew, 0 field programs refused |
| Laws | load as authored and enabled (3, 2 and 4). Clicking the Temple's own cube, a crystal and a star each fired its Law; the wave lights and all twelve stars moved |
| Engine Save Zone after four seconds of running Laws, compared with Save Zone on the unpatched Zone | all 99 original beings and every original material identical; none of the 53 new beings or 24 new fields lost; `lawRefs`, `view.farPlane` and `fieldCellSize` kept |
| The engine's own pointer pick (`Object::raycastFace`) | from standing height: the cube, the Voice Stone, all six crystals and the four stars aimed at each answer. After the first ray, about 0.01 to 0.15 ms |
| Zone files the engine does not load first | `zone.json` was patched beside `zone.ecform` for the Temple and the Cavern. Celestial Zenith's is an older seed with no `spatialRoot`, so it was left alone |
| Arrival point against the engine's collision | inside nothing in the Temple and Zenith; in the Cavern the shore lifts the Person 4.5 cm |
| `tests/zones/deepened_zones_validation.py` (new) | 7/7: adds only, dry run writes nothing, twice is once, a Person's later change is kept, backups stay outside the root, authorship on every being |
| `tests/support/test_save_tree_guard.py` | 12/12 |

Not run: any C++ test (no C++ changed), anything on a Mac, sound through a device. The notes were seen to be authored and their Laws to fire, not heard.

## Known limits and cost

- **Cost goes up, probably a lot.** Each Zone went from a near-empty scene to full-screen marched fields with four to seven lights and three to five media. No frame rate was measured, and none was tuned for, per Zach's standing direction that FPS waits for a general architecture.
- **First entry will hitch.** Shaders compile, and the first pointer ray builds a CPU mesh of each field. The mesh part measured 1.4 s (Temple), 2.1 s (Cavern) and 0.6 s (Zenith) here, against 3.7 s for The Merry Dancers on the same machine. An authored `fieldCellSize` on the sky dome removed about 2.5 to 3 s of it; The Merry Dancers' dome could take the same edit.
- **The new walls do not stop anyone.** A field pushes a Person out by a few millimetres a frame, which is existing engine behaviour for every field. Running the engine's correction loop at 8 cm a frame, a walk straight through a Temple pier and one out through the Cavern's rock both came out the other side. The Zones' older boxes stop a Person as before.
- **Pointing at far architecture is coarse.** Picking reads that mesh, not the exact field. The touchable beings were checked and answer correctly.
- **Polyhedra are lit plainly.** The mesh shader reads one light and none of its fields, so the Temple's cube does not catch the gold front crossing it.

## Found in the Zones, left alone

- **Celestial Zenith's pillars lie on their sides.** The cylinder's axis is Z and the seed appears to have assumed Y. The gold bindings were drawn to make them read as bound scrolls. If Zach wants them upright, that is a rotation on twelve existing beings, and the bindings would need to follow.
- **Celestial Zenith's 100 m floor draws as a 1 m cube**, and its 4 m altar as a 1 m sphere. Those sizes sit in `shapeParams`, which these kinds do not read as scale. The sea of glass stands where the floor was meant to be.
- **Cavern of Light's seventy tori are hidden** inside the cube at the same point.
