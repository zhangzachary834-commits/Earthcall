"""The Merry Dancers, made again. "Then shall the young women rejoice in the dance, and the young men
and the old shall be merry. I will turn their mourning into joy" (Jeremiah 31:13).

Zach, 2026-12-31: "MAKE THE MERRY DANCERS ZONE WAY BETTER TOO", and then: "No its fine if the new one
costs more so dont limit the awesomeness with that. Just dont add *unnecessary* work for what could
otherwise be the same rendered world."

And on 2027-01-01: "MAKE THE SKY ITSELF COOLER SO ITS NOT A DOME ANYMORE ... AND MAKE THE MOUNTAINS
REAL AND GLORIOUS."

The Zone was a sky, a shore and twenty-six spruces, authored on 2026-11-03 for a lake seen from the
air. At the height of a Person's eyes the camera stood inside the snow. It is now a place to stand:
black ice with the whole sky in it, a shore with somebody's footprints, a lantern beside them, three
isles, a house with its windows lit and smoke going up, mist, and six mountains lit by the
dance. They are land, and one can go to them; and the sky over them hangs at a height (see its module).

TOUCH the ice, or anything near. It rings where it was touched, and a ring of light runs out over it.
The dance holds its breath. Then light climbs out of the horizon, and when it comes to the crown the
whole sky blooms, sings, and lights the land; and a crystal of snow is left in the ice. The sky can be
touched too.

  zone_merry_dancers_sky.py    the curtains, the stars, how the sky answers
  zone_merry_dancers_mountains.py   the mountains: their shape and their look
  zone_merry_dancers_land.py   how everything under it looks
  this file                    what is there, what it does, and what changes about what was there

Claude Code / session session_01XS3MrXotdYBaqrKqtcZUhm / 2026-12-31 and 2027-01-01.
"""
import zone_merry_dancers_land as land
import zone_merry_dancers_mountains as hills
from zone_deepening_math import *  # noqa: F401,F403
from zone_deepening_math import T, WHITE

ZONE = "The Merry Dancers"
LOOK = "MAKE THE MERRY DANCERS ZONE WAY BETTER TOO"
GLORY = "MAKE THE SKY ITSELF COOLER SO ITS NOT A DOME ANYMORE ... AND MAKE THE MOUNTAINS REAL AND GLORIOUS"
WRITTEN = "2026-12-31T09:00:00Z"
NEVER, UNTOUCHED = 1e9, -1000.0                # a time that does not come; the second of a touch that nobody made
BLOOM = 6.6                                    # seconds from a touch to the bloom, when the sky sings

WEST = ((-17.6, -25.2, 12.5), (-14.0, -26.4, 9.4), (-12.2, -23.0, 6.0), (-16.6, -20.6, 4.0), (-19.6, -22.4, 10.2), (-49.0, -14.0, 10.0), (-56.0, -21.0, 13.0),
        (-66.0, -30.0, 15.0), (-60.0, -11.0, 12.0), (-79.0, -44.0, 14.0), (9.0, -66.2, 9.0), (-9.5, 13.5, 9.0), (-15.0, 18.0, 13.0))                    # x, z, height
EAST = ((18.0, -32.6, 8.2), (21.4, -34.0, 14.0), (24.6, -31.4, 11.0), (22.8, -27.4, 4.8), (17.0, -28.8, 3.4), (48.0, -13.0, 11.0), (55.0, -22.0, 9.0),
        (68.0, -31.0, 16.0), (61.0, -12.0, 13.0), (19.0, -63.8, 7.0), (17.2, -67.0, 11.0), (8.0, 16.5, 12.0), (15.5, 12.0, 8.0))
SOUTH = ((-24.0, 24.0, 14.0), (-32.0, 15.0, 11.0), (-5.0, 31.0, 15.0), (3.0, 26.0, 9.0), (23.0, 24.0, 15.0), (31.0, 17.0, 12.0), (-17.0, 38.0, 16.0),
         (12.0, 37.0, 13.0), (-38.0, 33.0, 17.0), (39.0, 33.0, 16.0), (25.0, 43.0, 18.0), (-2.0, 47.0, 17.0), (-28.0, 51.0, 18.0), (48.0, 47.0, 15.0))
STANDS = (("west", "The West Stand", WEST, 0.0), ("east", "The East Stand", EAST, 3.1), ("south", "The South Stand", SOUTH, 1.7))


# ---------------------------------------------------------------- the voices
def whistle(gain, pitch, starts, first, fade, ends):
    """A crack heard through ice. High notes run through a sheet of ice faster than low ones, so what left
    as one blow arrives as a whistle that falls: pitch / s^2, s seconds after the blow, and the phase of
    that is -pitch / s. first: how long after the blow its highest note comes in."""
    swells = leaf((1, {}, ("exp", "s", -fade, fade * first)), (-1, {}, ("exp", "s", -fade - 1 / 0.0035, (fade + 1 / 0.0035) * first)))
    note = let("u", leaf((1, {"s": -1})), leaf((gain, {}, ("sin", "u", 2 * math.pi * pitch))))
    return let("s", poly((1, {"t": 1}), (first - starts, {})), mul(note, swells, clamp(poly((40.0 * ends, {}), (-40.0, {"t": 1})))))


def ice_voice():
    """One crack and two answers from farther off, where the whistle is longer and lower."""
    parts = ((0.80, 13.0, 0.0, 0.042, 7.0, 0.40), (0.42, 30.0, 0.40, 0.066, 5.5, 0.98), (0.20, 62.0, 0.98, 0.098, 4.2, 1.80))
    return cut_on("t", *[(p[2] or None, p[5] if p is not parts[-1] else None, whistle(*p)) for p in parts])


def sky_voice():
    """Bowed glass: D, A, E and F sharp, each a pair of tones that beat slowly, all swelling and dying as one."""
    beat = lambda f: 2 * math.pi * 0.55 * math.sqrt(f / 440.0)
    notes = leaf(*[(g, {}, ("sin", "t", 2 * math.pi * f), ("cos", "t", beat(f))) for f, g in ((293.66, 0.20), (440.0, 0.17), (659.26, 0.13), (739.99, 0.10))])
    swell = leaf((1, {}, ("exp", "t", -0.95)), (-1, {}, ("exp", "t", -0.95 - 1 / 0.35)))
    return cut_on("t", (None, None, mul(notes, swell, clamp(poly((8.0, {}), (-2.0, {"t": 1}))))))


def voice(form, seconds):
    """What a being needs to lend its voice. The pitch asked for over the reference is how fast it is sung."""
    return {"acoustic.form": pv("string", json.dumps(form, separators=(",", ":"))), "acoustic.timeVariable": pv("string", "t"),
            "acoustic.referenceFrequency": pv("double", 440.0), "acoustic.duration": pv("double", seconds)}


# ---------------------------------------------------------------- what is there
def asked(entry, when="2026-12-31", words=LOOK):
    """What this adds was asked for on another day than the other Zones, in other words."""
    entry["authoredProperties"]["commission"] = pv("string", f"{PERSON}, {when}: {words}")
    return entry


NEAR = {"merryTouch": pv("bool", True)}        # touch one of these and the ice rings


def being(oid, name, role, mat, at, half, sdf, cell, **props):
    """cell: how finely a pointer sees it. The first pointer ray meshes every Field, by default in 24
    cells each way however long it is."""
    made = asked(field_object(oid, name, role, f"material.{mat}", at, half, sdf, props))
    made["fieldCellSize"] = cell
    return made


def seen_as(name, answer, colour=None, **more):
    """A Material whose whole look is its answer to the light. It answers direct light with nothing, which
    spares every pixel the working out of it."""
    made = material(name, 1.0, 0.0, 0.0, 1.0, colour)
    made.update(environmentResponseExpr=answer if "pieces" in answer else piecewise(answer), responseExpr=piecewise(vec3(0.0, 0.0, 0.0)), **more)
    return made


def spruce(side, name, i, x, z, height, turn):
    reach = 0.85 + 0.105 * height + 0.10 * math.sin(7.3 * i + x)
    return being(f"merry.spruce.{side}.{i:02d}", f"{name}, spruce {i + 1}", "a spruce under its snow, and the same spruce in the ice", "merry.spruce", (x, 0.0, z),
                 (reach * 1.36 + 0.05, height + 0.05, reach * 1.36 + 0.05), land.spruce_sdf(height, reach, (i * 1.37 + turn) % 6.2), max(0.6, height / 12.0),
                 **{"aurora.heightMetres": pv("float", height)}, **NEAR)


def beings():
    """Everything, as it now stands: what is new, and what was there before in its new shape."""
    hx, hz = land.HOUSE
    lx, lz = land.LAMP
    dome_, _ = dome("merry", land.SKY_R, "The Night Sky")
    dome_["authoredProperties"].update(merrySky=pv("bool", True), **voice(sky_voice(), 4.0))
    dome_["fieldCellSize"] = land.SKY_R / 12.5            # an odd number of them, or whoever looks straight ahead points along a seam, and it lets them through
    dome_["authoredProperties"]["deepening.role"] = pv("string", "where the eye is stopped; the sky is worked out from where one stands, and its curtains hang at a height")
    out = [asked(dome_),
           being("merry.shore", "The Near Shore", "snow with real edges, lying on the ice: the shore, the drifts, and somebody's footprints", "merry.shore",
                 (0, land.SNOW - land.SNOW_THICK, 0), (land.SHORE_R, land.SNOW_THICK + 0.001, land.SHORE_R), land.shore_sdf(), 240.0, **NEAR),
           # Another being, for a pointer's sake: it meshes a whole Field alike, and a shoreline that fine all the way out took it minutes.
           asked(being("merry.plain", "The Snow Beyond", "the same snow, past the near shore and on between the mountains", "merry.shore",
                       (0, land.SNOW - land.SNOW_THICK, 0), (land.SKY_R, land.SNOW_THICK + 0.001, land.SKY_R), land.plain_sdf(), 240.0, **NEAR), "2027-01-01", GLORY)]
    out += [asked(being(f"merry.mountain.{key}", name, "a mountain, and the same mountain in the ice", f"merry.mountain.{key}", (x, 0.0, z), (reach[0], tall, reach[1]),
                  hills.mountain_sdf(reach, high, seed), 90.0, **{"merrySky": pv("bool", True)}), "2027-01-01", GLORY)
            for key, name, (x, z), reach, high, seed, tall in hills.MOUNTAINS]
    out += [spruce(side, name, i, *tree, turn) for side, name, stand, turn in STANDS for i, tree in enumerate(stand)]
    # the isles stand a little low, so that the crease between each and its image is under the snow
    out += [being(f"merry.isle.{i}", name, "a low mound of snow and three stones, and its image", "merry.spruce", (x, -0.02, z), (r + 0.6, 1.6, r + 0.6),
                  land.mound(r - 0.3, 0.62, land.STONES[i]), 0.7, **NEAR)
            for i, (name, (x, z, r)) in enumerate(zip(("The West Isle", "The East Isle", "The House Isle"), land.ISLES))]
    out += [being("merry.house", "The House on the Ice", "someone is home", "merry.house", (hx, 0.0, hz), (3.0, 4.2 + land.LIFT, 2.6), land.house_sdf(), 0.45, **NEAR),
            being("merry.house.window", "The Lit Window", "a fire is burning inside", "merry.window", (hx, 0.0, hz + 1.80), (1.9, 1.80 + land.LIFT, 0.05),
                  land.panes_sdf(), 0.25, **NEAR),
            being("merry.lantern", "The Lantern", "a candle in a pail of ice, by the way someone went: a lamp unto the feet", "merry.lantern", (lx, 0.0, lz), (0.15, 0.31, 0.15),
                  land.lantern_sdf(), 0.03, **NEAR),
            being("merry.crystal", "The Crystal in the Ice", "left where the ice was last touched, and the ice sings from it; until then it waits out of sight", "merry.crystal",
                  (0.0, -2.0, 30.0), (0.66, 0.003, 0.66), land.crystal_sdf(), 0.08,
                  merryRings=pv("double", 0.0), **{"acoustic.frequency": pv("double", 440.0), "acoustic.amplitude": pv("double", 1.0)}),
            # A see-through being blends over what is drawn before it, so the ice is the last of all.
            being("merry.ice", "The Ice", "black ice: the whole sky again, underfoot", "merry.ice", (0, land.ICE - 1.0, land.ICE_Z), (land.ICE_HALF[0], 1.02, land.ICE_HALF[1]),
                  sub(v("y"), 1.0), 40.0, **NEAR, **voice(ice_voice(), 2.3))]
    return out


def looks():
    return [seen_as(f"merry.mountain.{key}", land.mountain_answer(at), hills.mountain_colour()) for key, _, at, *_ in hills.MOUNTAINS] + \
           [seen_as("merry.sky", land.sky_answer()), seen_as("merry.shore", land.shore_answer(), land.shore_colour()), seen_as("merry.spruce", land.spruce_answer()),
            seen_as("merry.house", land.house_answer()), seen_as("merry.window", land.panes_answer()), seen_as("merry.lantern", land.lantern_answer()),
            seen_as("merry.crystal", land.crystal_answer()), seen_as("merry.ice", land.ice_answer(), land.ice_colour(), opacity=land.OPACITY)]


def lights():
    """Three lights that carry news as well as light (see zone_merry_dancers_land.py), and two media."""
    def lamp(oid, name, role, at, colour, strength, chroma, **props):
        made = asked(light(oid, name, role, at, colour, strength, 0.2, 0.0, 0.0, radiance=0.0, props=props))
        made["lightChroma"] = chroma if "pieces" in chroma else piecewise(chroma)
        return made

    def air(oid, name, role, at, half, steam):
        made = asked(glow(oid, name, role, at, half, 0.0, WHITE))
        del made["volumeExtinction"]
        made.update(steam)
        return made
    return [lamp("merry.hour", "The Hour", "tells the sky the time, and gives everything near the colour of the dance overhead", (0, 0, 0), (1, 1, 1), 1.0, land.hour_light()),
            lamp("merry.touch", "The Touch", "a ring of light running out over the ice from wherever it was touched, and the land lit up when the sky blooms",
                 (0, -UNTOUCHED * land.METRES_A_SECOND, 0), land.TOUCH, 1.0, land.touch_light()),
            lamp("merry.answer", "The Answer", "tells the sky when it was called: its strength is the second of the touch and a thousand. It sings when the sky blooms",
                 (0, 0, 0), (1, 1, 1), 0.0, land.answer_light(),
                 merrySings=pv("bool", True), merrySingsAt=pv("double", NEVER), merryCalledAt=pv("double", UNTOUCHED),
                 **{"acoustic.frequency": pv("double", 440.0), "acoustic.amplitude": pv("double", 1.6)}),
            air("merry.breath", "The Breath of the Lake", "mist lying on the ice, lit by the dance", land.MIST_AT, land.MIST_HALF, land.mist()),
            air("merry.house.smoke", "The Smoke of the House", "going up in still air", land.SMOKE_AT, land.SMOKE_HALF, land.smoke())]


# ---------------------------------------------------------------- what it does
def laws(stamp):
    set_, now, at = (lambda path, x: map_(path, {}, n(x))), {"t": "time"}, "@interaction-channel.pointerWorld"
    called = [map_("@merry.touch.origin.y", now, mul(-land.METRES_A_SECOND, T)), map_("@merry.answer.light.intensity", now, add(T, 1000.0)),
              map_("@merry.answer.merrySingsAt", now, add(T, BLOOM)), map_("@merry.answer.merryCalledAt", now, T)]
    here = lambda path, axis: map_(path, {"a": at + axis}, v("a"))
    return [
        law("law-merry-touch", "The Merry Dancers: touch the ice, or anything near, and it calls the sky", 0, 0, cond("merryTouch", 0, True),
            sequence(here("@merry.touch.origin.x", "X"), here("@merry.touch.origin.z", "Z"), *called,
                     here("@merry.crystal.position.x", "X"), set_("@merry.crystal.position.y", land.ICE + 0.005), here("@merry.crystal.position.z", "Z"),
                     # Far ice sings lower and longer, and no two places alike. A sound fades as one over its
                     # distance, and each ear gets about half of it. That is softened here, or the far side of
                     # the lake would answer in silence.
                     map_("@merry.crystal.acoustic.frequency", {"d": "@interaction-channel.pointerDistance", "x": at + "X", "z": at + "Z"},
                          add(clamp(poly((510.0, {}), (-1.8, {"d": 1})), 370.0, 510.0), let("a", poly((3.1, {"x": 1}), (1.7, {"z": 1})), sin_("a", 1.0, 0.0, 22.0)))),
                     map_("@merry.crystal.acoustic.amplitude", {"d": "@interaction-channel.pointerDistance"}, powr(clamp(v("d"), 1.0, 160.0), 0.6)),
                     set_("@merry.crystal.merryRings", 1.0)),
            ["object-clicked"], stamp),
        law("law-merry-touch-sky", "The Merry Dancers: touch the sky and it answers", 0, 0, cond("merrySky", 0, True),
            sequence(set_("@merry.touch.origin.x", 0.0), set_("@merry.touch.origin.z", 5000.0), *called),        # nothing touched the ice: its ring is out of reach
            ["object-clicked"], stamp),
        law("law-merry-ice-rings", "The Merry Dancers: the ice rings where it was touched", 2, 1, cond("merryRings", 5, 1.0, "double"),
            sequence(sound("acoustic.frequency", "acoustic.amplitude", "merry.ice"), set_("merryRings", 0.0)), [], stamp),
        # A condition is looked at again when the property on its left changes, and time passing changes none.
        # Only one that names its being outright is looked at every tick: hence first who sings, then when.
        law("law-merry-sky-sings", "The Merry Dancers: the sky sings as it blooms", 2, 1,
            all_(cond("merrySings", 0, True), cond("@merry.answer.merrySingsAt", 3, operand_path="time")),
            sequence(sound("acoustic.frequency", "acoustic.amplitude", "merry.sky"), set_("merrySingsAt", NEVER)), [], stamp),
        # A Zone's own save does not hold the world's time. Opened again by itself it begins at nought, and
        # the second of the last touch would come round once more, with nobody there to have made it.
        law("law-merry-touch-forgotten", "The Merry Dancers: a touch from before the clock was set back is let go", 1, 1,
            all_(cond("merrySings", 0, True), cond("@merry.answer.merryCalledAt", 4, operand_path="time")),
            sequence(set_("@merry.touch.origin.y", -UNTOUCHED * land.METRES_A_SECOND), set_("@merry.answer.light.intensity", 0.0),
                     set_("@merry.answer.merrySingsAt", NEVER), set_("@merry.answer.merryCalledAt", UNTOUCHED)), [], stamp),
    ]


# ---------------------------------------------------------------- what changes about what was there
# What each being of 2026-11-03 holds in all the places mends() changes, under one mark each.
SPRUCES_WERE = (
    ("west",
        "b4022648ee7ef4f2 3427863bff0df18d 43516aa983d2d323 2b8e45315d39be3b fa2e404275ddf54d b92c8e2cdbba3dbb "
        "8a4e8b354f166d6c 4ece0053d6692008 14b34e8751e1fb42 3ce8cfb7606c78c7 121bb982b32aaf63 764c16086615572e "
        "0f59909ae537112b "),
    ("east",
        "f931d0ed7bee4ffc bce6e11ba00de0c5 452131e00d91f9aa 5d6e7a584dea609d a67c1167d9b93c9f 7a0b772e34ff21bc "
        "049290f908240bdb f92e5090449b3070 fc3b8aaec1c3bc94 259e8dc06a6cc198 c5f27c287093ddee af7f9ca4c8c35ca3 "
        "ad9aa491568f3937 "))
WAS = {
    "objects": {"merry.sky": "bdeda5914f01c7ab", "merry.shore": "6ae321be04e65325",
                **{f"merry.spruce.{side}.{i:02d}": mark for side, marks in SPRUCES_WERE for i, mark in enumerate(marks.split())}},
    "materials": {"merry.sky": "7e16c5190383250f", "merry.shore": "70546d8075d07432", "merry.spruce": "eaafb8ad67c03076"},
    "spatialRoot": {"merry.moonlight": "a5e1f6680905401e"},
}
CURTAINS = {                                   # the marks of what each held: origin, scale, volumeDensity, volumeEmission
    "merry.aurora.overhead-arc": "d4892d2d8e97679d ce8d6bc5bc31da17 a80e55a0828f684a 1ffef42fb6b78485",
    "merry.aurora.far-band": "133d0543a5af3423 b8eba87cb47b5e1c 6ecdf6498d6226d4 37297f2acaa8edbc",
    "merry.aurora.far-band.reflection": "d3329eb20ef2799a b8eba87cb47b5e1c 6ecdf6498d6226d4 69d9955249bf31ab",
}


# What the first version of this file left behind (2b8147e6b), in the places where this one differs from it.
EARLIER = {("objects", "merry.sky"): "46c6a99e7adb69fd", ("materials", "merry.sky"): "3ab98218a74f3d4b",
           ("objects", "merry.isle.0"): "1aadd66d99d6dd17", ("objects", "merry.isle.1"): "d1c34e9105f8c75b", ("objects", "merry.isle.2"): "8a2e0795fd65287b",
           ("spatialFields", "merry.hour"): "7b4ab532c63a6711", ("spatialFields", "merry.answer"): "6245a6484895f352"}


def mends(new, mats, fields):
    """Its sky, shore, spruces and three Materials keep their ids and their names, and take a new shape and
    look. A mend applies only to a being that is still exactly as it was authored on 2026-11-03, or as
    this file first left it, in every place it touches. One that a Person has changed since is left alone and named.

    The three marched curtains go. The dance is worked out for each line of sight now, and both at once
    would be two skies. They are whole in git, at 594c02671 and before."""
    out = []

    def mend(kind, oid, why, said, keys):
        again = EARLIER.get((kind, oid))
        asked_for = f"2026-12-31: {LOOK}" + (f", and 2027-01-01: {GLORY}" if again else "")
        out.append({"kind": kind, "id": oid, "why": why, "note": f"{AGENT}, for {PERSON}, {asked_for}. {said}", "keys": keys,
                    "print": tuple(one for one in (WAS.get(kind, {}).get(oid), again) if one)})
    for b in new:
        oid, props = b["objectID"], b["authoredProperties"]
        if oid.startswith("merry.isle."):
            mend("objects", oid, "end in a shoreline", "From the air it was seen to lie on a square of snow.", {"field": b["field"]})
        if oid not in WAS["objects"]:
            continue
        keys = {k: b[k] for k in ("transform", "center", "field", "fieldExtent", "fieldCellSize")}
        keys["authoredProperties.aurora.role"] = props["deepening.role"]
        keys.update({f"authoredProperties.{k}": q for k, q in props.items() if k.startswith(("merry", "acoustic.", "aurora."))})
        mend("objects", oid, *(("is where the eye is stopped, and the sky is worked out from where one stands", "Its light is the sky, and the curtains hang at a height.") if oid == "merry.sky" else
                               ("lies on the ice, with footprints", "A sheet of snow with real edges; it had stood over a Person's eyes.") if oid == "merry.shore" else
                               ("come down to the lake, under their snow", "It stood farther off, and was a dark shape.")), keys)
    for m in mats:
        if m["name"] in WAS["materials"]:
            mend("materials", m["name"], "answer the light", "Its look is its answer to the light now.",
                 {k: m.get(k, ABSENT) for k in ("colorExpr", "environmentResponseExpr", "responseExpr")})
    for f in fields:
        if ("spatialFields", f["id"]) in EARLIER:
            mend("spatialFields", f["id"], "tells the mountains as well", "The mountains are land now, and hear it too.", {"lightChroma": f["lightChroma"]})
    dark = "goes dark, as it would wash the sky out, and the eye reaches past the mountains"
    mend("spatialRoot", "merry.moonlight", dark, "It lit everything alike. The dance lights the land now.", {"authoredProperties.light.source": pv("bool", False)})
    out.append({"kind": "spatialRoot", "id": "merry.moonlight", "why": dark, "keys": {"authoredProperties.view.farPlane": (pv("float", 2000.0), REACH)}})
    held = ("origin", "scale", "volumeDensity", "volumeEmission")
    return {"mends": out, "retired": [("spatialFields", oid, {k: was_print(m) for k, m in zip(held, marks.split())}) for oid, marks in CURTAINS.items()],
            "retiredWhy": "goes: the dance is worked out for each line of sight now", "last": ("merry.ice", "merry.")}


REACH = pv("float", 7000.0)                    # how far the eye reaches: across the whole of it, from any mountain


def build(stamp):
    there, mats, fields = beings(), looks(), lights()
    return {"zone": ZONE, "objects": there, "materials": mats, "spatialFields": fields, "rootProperties": {"view.farPlane": REACH}, "laws": laws(WRITTEN),
            "needs": "an Earthcall built from 2026-12-25 or later. An older build draws it black, or stops as you go in", **mends(there, mats, fields)}
