"""Celestial Zenith, deepened. "When the morning stars sang together and all the sons of God
shouted for joy" (Job 38:7). "Before the throne there was as it were a sea of glass, like
crystal" (Revelation 4:6). "I am ... the bright morning star" (Revelation 22:16).

The Zone already had its liturgy laid out: an altar, a gold ring above it, twelve stones in a
circle and a coloured light over each. What it lacked was a heaven. The empty dark is now a
turning sky over a sea of glass, and each of the twelve lights sends a beam to one star
standing over the altar. Twelve small stars ring the altar at a Person's height, and each has
a note.

At Zach's word the stones now stand and the floor and altar have the size they were written
with; see mends(). The floor is obsidian, which is glass, so it is itself the sea of glass.

At Zach's word again on 2026-12-31 ("MAKE THEM LOOK EVEN BETTER") the Zone was given its light:
the hour before dawn, gold that reflects, an altar with steps, horns and twelve jewels. What each
being looks like is in zone_celestial_zenith_light.py; what is there, and what it does, is here.

Claude Code / session session_01XS3MrXotdYBaqrKqtcZUhm / 2026-12-23, 2026-12-31.
"""
import zone_celestial_zenith_light as lit
from zone_celestial_zenith_light import ORB_R, STAR_BLUE, STAR_ROSE, STAR_Y, STONE_TOP
from zone_deepening_math import *  # noqa: F401,F403
from zone_deepening_math import X, Y, Z, T, P, WHITE

ZONE = "Celestial Zenith"
SKY_R, FAR = 700.0, 1600.0
STAND = (0.0, 30.0, 14.0)                 # where the sky's light stands; near_light() works from there
LOOK = "NOW PICK ONE OF THE ZONES U WOKRED ON EARLIER AND MAKE THEM LOOK EVEN BETTER"
LATER = "2026-12-31T04:15:00Z"             # when what version 3 adds was written
BANDS = ((8.2, 24.0, 16.0, 5.0), (9.5, -29.0, 15.0, -3.6), (10.8, 26.0, 14.0, 2.4))          # radius, tilt, sway, rate


def bindings_sdf():
    """Gold on the twelve standing stones: a foot, a capital, two bands between, and a ring
    laid into the top under each light. |y| gives the glass its share. Every one of them is a ring
    about its stone's axis."""
    level = lambda at: abs_(sub(abs_(sub(v("yy"), 5.0)), at))
    return let("yy", abs_(Y), let("q", sqrt_(from_nearest(12, ORB_R)), sub(min_(
        length_(vec3(sub(v("q"), 2.03), min_(level(4.70), level(1.60)), 0.0)),    # foot and capital, and the two between
        length_(vec3(sub(v("q"), 1.25), sub(v("yy"), STONE_TOP + 0.02), 0.0))), 0.10)))            # the ring on top


def star_sdf(size):
    """A small eight-pointed star: two octahedra, one turned forty-five degrees and drawn thin."""
    octa = lambda a, b, cc, s: mul(0.577350269, sub(add(abs_(a), abs_(b), abs_(cc)), s))
    u, w = poly((0.70710678, {"x": 1}), (0.70710678, {"y": 1})), poly((-0.70710678, {"x": 1}), (0.70710678, {"y": 1}))
    spike = lambda a, b, cc: mul(0.40, sub(add(mul(1.0, abs_(a)), mul(2.3, abs_(b)), mul(2.3, abs_(cc))), size))
    tri = min_(min_(spike(X, Y, Z), spike(Y, X, Z)), mul(0.40, sub(add(mul(1.9, abs_(u)), mul(1.9, abs_(w)), mul(2.6, abs_(Z)), mul(0.9, abs_(u))), size * 0.8)))
    return min_(tri, octa(X, Y, Z, size * 0.52))


def answering(name, light_, colour, *legacy, **more):
    """A material whose look is its answer to the light. It answers direct light with nothing, which
    also spares it every shadow ray. legacy is ambient, diffuse, specular and shininess, which act
    only where there is no answer; they are as version 2 wrote them."""
    m = material(name, *legacy, lit.plainly(colour))
    m.update(answers(light_), **more)
    return m


def answers(light_):
    light_ = light_ if "pieces" in light_ else piecewise(light_)
    light_ = {**light_, "pieces": [{k: lit.plainly(x) if k in ("mathNode", "where") else x for k, x in piece.items()} for piece in light_["pieces"]]}
    return {"environmentResponseExpr": light_, "responseExpr": piecewise(vec3(0.0, 0.0, 0.0))}


def second(said):
    """What version 3 adds was asked for on another day, in other words."""
    said["commission"] = pv("string", f"{PERSON}, 2026-12-31: {LOOK}")
    return said


def zenith():
    beings, mats, fields = [], [], []
    d, _ = dome("zenith.heavens", SKY_R, "The Heavens")
    d["authoredProperties"].update({"deepening.role": pv("string", "the Milky Way and its stars, turning; the dawn over them does not"), "zenithDome": pv("bool", True)})
    beings.append(d)
    mats.append(answering("zenith.heavens.sky", lit.heavens_light(), lit.heavens(SKY_R), 1.0, 0.0, 0.0, 1.0))
    beings.append(field_object("zenith.heavens.reflection", "The Sea of Glass", "what the glass gives back of the beings already here",
                               "material.zenith.heavens.reflection", (0, 0, 0), (22.4, 15.0, 22.4), lit.mirrored_sdf()))
    mats.append(answering("zenith.heavens.reflection", lit.mirrored_light(), lit.mirrored_colour(), 5.0, 0.55, 0.0, 1.0))
    beings.append(field_object("zenith.heavens.bindings", "The Twelve Bindings", "gold about the twelve stones",
                               "material.zenith.heavens.bindings", (0, 0, 0), (22.4, 10.4, 22.4), bindings_sdf()))
    mats.append(answering("zenith.heavens.bindings", lit.bindings_light(), WHITE, 1.9, 1.1, 1.0, 50.0))
    # Three circles about the ring that was already over the altar. Each leans and slowly nods:
    # 40, 44 and 40 degrees at most, which is what clears the altar's top and the floor for a
    # circle of that size centred 8 m up.
    for i, (rad, tilt, sway, rate) in enumerate(BANDS, 1):
        for mirror in (1, -1):
            beings.append(field_object(f"zenith.heavens.band.{i}" + ("" if mirror > 0 else ".reflected"),
                          f"Armillary band {i}" + ("" if mirror > 0 else " in the glass"), "a slow circle of the heavens",
                          "material.zenith.heavens.band" + ("" if mirror > 0 else ".reflected"), (0, 8.0 * mirror, 0), (rad + 0.35, 0.35, rad + 0.35),
                          lit.band_sdf(rad),
                          {"zenithBand": pv("bool", True), "bandTilt": pv("float", tilt), "bandSway": pv("float", sway), "bandRate": pv("float", rate),
                           "bandSide": pv("float", float(mirror))}))
    mats.append(answering("zenith.heavens.band", lit.band_light(), lit.band_pattern([b[0] for b in BANDS]), 1.25, 0.9, 1.0, 60.0))
    mats.append(answering("zenith.heavens.band.reflected", lit.gold_light(gain=lit.IN_GLASS, side=-1.0, lamps=0.0), WHITE, 1.6, 0.4, 0.0, 60.0))
    # twelve singing stars, a pentatonic ladder so any two of them agree
    ladder = [261.63, 293.66, 329.63, 392.00, 440.00, 523.25, 587.33, 659.26, 783.99, 880.00, 1046.50, 1174.66]
    for i in range(12):
        a = math.radians(15.0 + 30.0 * i)
        blue = i % 2 == 0
        x, z = 6.4 * math.cos(a), 6.4 * math.sin(a)
        y = 1.55 + 0.35 * math.sin(3 * a)
        for mirror in (1, -1):
            beings.append(field_object(f"zenith.heavens.star.{i + 1}" + ("" if mirror > 0 else ".reflected"),
                          f"Morning star {i + 1}" + ("" if mirror > 0 else " in the glass"), "touch it: it sings, and the others answer",
                          f"material.zenith.heavens.star.{'blue' if blue else 'rose'}" + ("" if mirror > 0 else ".reflected"),
                          (x, y * mirror, z), (0.46, 0.46, 0.24), star_sdf(0.44),
                          {"zenithStar": pv("bool", True), "starBaseY": pv("float", y), "starPhase": pv("float", 0.9 * i),
                           "starSide": pv("float", float(mirror)), "starTurn": pv("float", 90.0 - math.degrees(a)),
                           "starDelay": pv("float", 0.11 * i),
                           **({"zenithSinger": pv("bool", True), "acoustic.frequency": pv("float", ladder[i]),
                               "acoustic.amplitude": pv("float", 0.17)} if mirror > 0 else {})}))
    for name, hue in (("blue", STAR_BLUE), ("rose", STAR_ROSE)):
        mats.append(answering(f"zenith.heavens.star.{name}", lit.crystal_light(hue), lit.crystal_pattern(), 1.55, 0.45, 0.5, 40.0))
        mats.append(answering(f"zenith.heavens.star.{name}.reflected", lit.crystal_in_glass(), vec3(*hue), 1.9 * 0.62, 0.2, 0.0, 40.0))
    mats.append(answering("zenith.altar", lit.altar_light(), lit.marble_colour(), 0.3, 0.8, 0.3, 16.0,
                          authoredProperties=second(provenance("The Altar's Stone", "marble, with gold worked into it and twelve jewels"))))
    mats.append(answering("zenith.floor", lit.floor_light(), vec3(0.020, 0.020, 0.034), 1.0, 0.35, 0.6, 90.0, opacity=0.35))

    fields += [
        light("zenith.heavens.sky-light", "The Turning Heavens", "dusk on everything, each lamp on what is near it, and the time, told to the glass", STAND,
              (1, 1, 1), 1.0, 0.8, 0.8, 0.3, radiance=0.0, chroma=lit.near_light(STAND, 500.0)),
        light("zenith.heavens.morning-light", "Morning Light", "what the star over the altar gives the bands and the stones",
              (0, STAR_Y, 0), (1.0, 0.94, 0.82), 1.0, 0.03, 1.1, 0.8, radiance=div(1500.0, add(900.0, dot_(P, P))), reach=300.0,
              chroma=vec3(1.0, 0.92, 0.78)),
        glow("zenith.heavens.beams", "The Twelve Beams", "each of the Zone's twelve lights answering one star", *lit.beams()),
        glow("zenith.heavens.morning-star", "The Morning Star", "one star standing over the altar", (0, STAR_Y, 0), (7.6, 7.6, 7.6), 1.0, lit.morning_star()),
    ]
    where, half, smoke = lit.incense()
    fields.append(glow("zenith.heavens.incense", "The Smoke of the Incense", "the star's light coming down on the altar, and smoke rising in it", where, half, 1.0, smoke))
    second(fields[-1]["authoredProperties"])
    # The song: a ring of light opened by a touched star. Its height is the time since the touch.
    fields.append(light("zenith.heavens.song", "The Song", "a wave across the bands when a star is touched", (0, -1000.0, 0),
                        (1, 1, 1), 0.0, 1.0, 0.0, 0.0, radiance=0.0,
                        chroma=let("behind", max_(sub(mul(0.8, Y), hyp(X, Z)), 0.0),
                                   mul(clamp(mul(v("behind"), 1.2)), exp_("behind", -0.26), vec3(1.0, 0.86, 1.0))),
                        props={"sungAt": pv("float", -100.0), "zenithSong": pv("bool", True)}))
    return beings, mats, fields


def laws(stamp):
    since = clamp(poly((1, {"t": 1}), (-1, {"sung": 1})), 0.0, 9.0)
    # one star is touched and all twelve answer, a little after one another round the circle
    late = clamp(poly((1, {"t": 1}), (-1, {"sung": 1}), (-1, {"delay": 1})), 0.0, 9.0)
    leap = let("e", late, mul(0.62, exp_("e", -1.3), abs_(sin_("e", 5.2))))
    return [
        law("law-zenith-star-sing", "Celestial Zenith: touch one star and it sings", 0, 0, cond("zenithSinger", 0, True),
            sequence(sound("acoustic.frequency", "acoustic.amplitude", "sine"),
                     map_("@zenith.heavens.song.sungAt", {"t": "time"}, v("t")),
                     map_("@zenith.heavens.song.origin.x", {"a": "position.x"}, v("a")),
                     map_("@zenith.heavens.song.origin.z", {"a": "position.z"}, v("a"))),
            ["object-clicked"], stamp),
        law("law-zenith-stars-breathe", "Celestial Zenith: the twelve stars breathe, and all answer the one that was touched", 1, 1, cond("zenithStar", 0, True),
            sequence(map_("position.y", {"base": "starBaseY", "ph": "starPhase", "side": "starSide", "delay": "starDelay",
                                         "sung": "@zenith.heavens.song.sungAt", "t": "time"},
                          mul(v("side"), add(v("base"), let("w", poly((0.8, {"t": 1}), (1, {"ph": 1})), sin_("w", 1.0, 0.0, 0.10)), leap))),
                     map_("rotation", {"turn": "starTurn", "ph": "starPhase", "t": "time"},
                          vec3(0.0, let("w", poly((0.5, {"t": 1}), (1, {"ph": 1})), add(v("turn"), sin_("w", 1.0, 0.0, 24.0))), 0.0))),
            [], stamp),
        law("law-zenith-bands-turn", "Celestial Zenith: the bands turn about the gold ring", 1, 1, cond("zenithBand", 0, True),
            sequence(map_("rotation", {"tilt": "bandTilt", "sway": "bandSway", "rate": "bandRate", "side": "bandSide", "t": "time"},
                          vec3(mul(v("side"), add(v("tilt"), mul(v("sway"), let("w", poly((0.021, {"rate": 1, "t": 1})), sin_("w", 1.0))))),
                               poly((1, {"rate": 1, "t": 1})), 0.0))),
            [], stamp),
        law("law-zenith-song", "Celestial Zenith: the song crosses the bands as light", 1, 1, cond("zenithClock", 0, True),
            sequence(map_("@zenith.heavens.song.origin.y", {"t": "time", "sung": "@zenith.heavens.song.sungAt"}, mul(-15.0, since)),
                     map_("@zenith.heavens.song.light.intensity", {"t": "time", "sung": "@zenith.heavens.song.sungAt"},
                          let("e", since, mul(0.55, exp_("e", -0.45), clamp(sub(9.0, v("e"))))))),
            [], stamp),
        # a fifth of a degree a second: once round in half an hour
        law("law-zenith-heavens-turn", "Celestial Zenith: the stars go round and the dawn stays", 1, 1, cond("zenithDome", 0, True),
            map_("rotation", {"t": "time"}, vec3(0.0, poly((0.2, {"t": 1})), 0.0)), [], LATER),
    ]


def floor_sdf():
    """The floor the seed asked for: 100 by 1 by 100 as half-sizes, in metres."""
    return max_(max_(sub(abs_(X), 100.0), sub(abs_(Z), 100.0)), sub(abs_(Y), 1.0))


# What versions 1 and 2 (both 2026-12-23) of this session's own beings held where version 3 holds
# something else, as fingerprint() gives it. "-" is absent.
_MARK = {
    "objects": {
        "zenith.heavens.sky": {"authoredProperties.deepening.role": "469c5768ef6c2623", "authoredProperties.zenithDome": "-"},
        "zenith.heavens.reflection": {"field": "08d42e7b8ef21f35 e6c307cc2ef97ddc", "fieldExtent": "832dd70c07b809a1 e003201aab3babfe"},
        "zenith.heavens.bindings": {"field": "e53dc20f234afce1 021c7ac0064d05c9", "fieldExtent": "380ee4d95189e539", "authoredProperties.deepening.role": "019437658b39365d"},
        **{f"zenith.heavens.band.{i}{tail}": {"field": field, "authoredProperties.bandTilt": tilt, "authoredProperties.bandSway": "-"}
           for i, field, tilt in ((1, "a97a724c00ad3dbe", "33b415e08f7ca476"), (2, "2272adea1c55cc4a", "2d8e511f29f39fe2"), (3, "e0b5dd8980d5efe6", "4cdf6718ebc0bb7b"))
           for tail in ("", ".reflected")}},
    "materials": {name: {"colorExpr": mark, "environmentResponseExpr": "-", "responseExpr": "-"} for name, mark in {
        "zenith.floor": "3af741a3d5868860", "zenith.heavens.sky": "c7482bd42db30fd4", "zenith.heavens.reflection": "4cde5ad015f81e0b cdbc9628185e6bee",
        "zenith.heavens.bindings": "8c4490ddf7b86491", "zenith.heavens.band": "4c3fd134262405f6", "zenith.heavens.band.reflected": "3a6cf276b52a52ed",
        "zenith.heavens.star.blue": "5a1ebd306f1e2799", "zenith.heavens.star.blue.reflected": "5a1ebd306f1e2799",
        "zenith.heavens.star.rose": "b074326e77ce0c33", "zenith.heavens.star.rose.reflected": "b074326e77ce0c33"}.items()},
    "spatialFields": {
        "zenith.heavens.sky-light": {"lightChroma": "28e982bdc578afdf 2c0532295d147423", "authoredProperties.deepening.role": "2721e34972ca2cab"},
        "zenith.heavens.beams": {"origin": "1c84cfaf12a030ca", "scale": "4664752d7701f146", "volumeDensity": "73e9bcbf4d401a18", "volumeEmission": "37f00183bb299de7"},
        "zenith.heavens.morning-star": {"volumeEmission": "193351f839a04688"}},
}


def mends(beings, mats, fields, law_list):
    """What changes about beings that were already in the Zone.

    THE SIZES. Zach, 2026-12-23: "YES STAND THE PILLARS UP AND FIX THE FLOOR AND ALTAR". The
    seed (scratch/generate_zenith.py) wrote half-sizes, and its own positions prove it: stones
    10 high centred at 5, an altar 2 high centred at 1, a floor 2 thick centred at -1. All three
    meet at y = 0, and each light hovers half a metre over its stone. Two engine facts hid that.
    A cylinder's length runs along z, so the stones lay down; and the box kinds are always one
    unit across, so the floor and altar ignored their sizes.

    THE LIGHT. Zach, 2026-12-31: "MAKE THEM LOOK EVEN BETTER". The altar's block becomes three
    steps and a smaller stone inside the same eight metres by eight by two. His gold, obsidian
    and two glows keep every number he gave them and gain an answer to light, which is all the
    engine now draws a shine from; whatever else he makes of them here answers the same way. The
    altar's answer knows the altar's shape, so it has a material of its own, as the floor does.

    A mend applies only while every key still holds a value named here as old, or already holds
    the new one. A being that a Person has since changed is left alone. Old values are literals
    for Zach's beings and fingerprints for this session's own.
    """
    said = f"{AGENT}, for {PERSON}, 2026-12-23: YES STAND THE PILLARS UP AND FIX THE FLOOR AND ALTAR. "
    new = {"objects": {b["objectID"]: b for b in beings}, "materials": {m["name"]: m for m in mats}, "spatialFields": {f["id"]: f for f in fields}}
    out = []
    for i in range(12):
        a = 2.0 * math.pi * i / 12
        at = [single(round(math.cos(a) * 20, 3)), 5.0, single(round(math.sin(a) * 20, 3)), 1.0]      # where it already is
        out.append({"kind": "objects", "id": f"zenith.pillar.{i}.base", "why": "stands upright",
                    "note": said + "It lay along z; it was turned 90 degrees about x.", "keys": {
            "transform": ([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0] + at, [1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, -1.0, 0.0, 0.0] + at),
            # without this the engine would ease the stone back to where it lay
            "targetRotation": ([0, 0, 0], [90.0, 0.0, 0.0])}})
    # A Field is exact in metres. A stretched unit box would stretch its rounding with it, and
    # its flat faces draw as plain meshes, which nothing behind them can show through. Save Zone
    # does not keep shapeParams on a Field, so the seed's own words go in the note.
    for oid, was, seed, more, sdf, half, field_was, dressed in (
            ("zenith.floor", 0, "Seed: Cube, r 100, ry 1, rz 100.", "", floor_sdf(), (100.5, 1.02, 100.5), ABSENT, ("material.zenith.obsidian", "material.zenith.floor")),
            ("zenith.altar.base", 9, "Seed: RoundedBox, r 4, ry 1, rz 4, fillet 0.5.", f" 2026-12-31: {LOOK}. Inside that size it is now three steps and a stone.",
             lit.altar_sdf(), (4.05, 1.02, 4.05), one_of(ABSENT, was_print("9f69e551f584e0dd")), ("material.zenith.marble", "material.zenith.altar"))):
        shaped = field_object(oid, "", "", "", (0, 0, 0), half, sdf)
        # The first click meshes a Field on the CPU, by default in 24 cells each way however flat it is.
        cells = {"fieldCellSize": (ABSENT, 0.27)} if more else {}
        out.append({"kind": "objects", "id": oid, "why": "takes the size it was written with" + (", as three steps and a stone" if more else ""),
                    "note": said + seed + " It was one unit across; it is now a Field of that size." + more, "keys": {
            "geometryType": (was, 10), "shapeKind": (was, 10), "shape.kind": (was, 10),
            "field": (field_was, shaped["field"]), "fieldExtent": (ABSENT, shaped["fieldExtent"]), "materialId": dressed, **cells}})
    for name, light_, pattern in (("gold", lit.ring_light(), lit.ring_pattern()), ("obsidian", lit.stone_light(), lit.stone_pattern()),
                                  ("glow_blue", lit.lamp_light(), None), ("glow_pink", lit.lamp_light(), None)):
        given = answers(light_)
        if pattern is not None:
            given["colorExpr"] = piecewise(lit.plainly(pattern))
        out.append({"kind": "materials", "id": f"zenith.{name}", "why": "answers the light",
                    "note": f"{AGENT}, for {PERSON}, 2026-12-31: {LOOK}. Its own numbers are as they were. It was given an answer to light"
                            + ("" if pattern is None else ", and the pattern that answer reads") + ".",
                    "keys": {k: (ABSENT, value) for k, value in given.items()}})
    held = lambda marks: one_of(*[ABSENT if q == "-" else was_print(q) for q in marks.split()])
    for kind, entries in _MARK.items():
        for oid, keys in entries.items():
            now = new[kind][oid]
            value = lambda k: now["authoredProperties"][k.split(".", 1)[1]] if k.startswith("authoredProperties.") else now[k]
            out.append({"kind": kind, "id": oid, "why": "brought up to date", "keys": {k: (held(marks), value(k)) for k, marks in keys.items()}})
    turn = next(one for one in law_list if one["identifier"] == "law-zenith-bands-turn")
    return {"mends": out,
            # Version 1 mirrored two of these below the glass, where the floor owns the depth. The third
            # was the glow laid on the floor by version 2; the floor now carries that figure itself.
            "retired": [("spatialFields", f"zenith.heavens.{oid}", {k: held(m) for k, m in zip(("volumeEmission", "volumeDensity", "origin", "scale"), marks)}) for oid, *marks in (
                ("beams.reflected", "5390541138f29bb1", "15df3449b9ee259e", "27274556e9911a50", "4664752d7701f146"),
                ("morning-star.reflected", "ea5dd56d4327d216", "94c02184f2109a8b", "00396c7d585f6f0e", "b85da8cec3d3a247"),
                ("sea", "99c9e614d10abf3c b025fe8d4f992808", "94c02184f2109a8b", "3f5ecfbd64bc1772 a078bb6768eb4e55", "35ac1014d3852dae"))],
            "retiredWhy": "goes: the floor does its work now",
            # see-through surfaces blend over what is drawn before them, so the floor goes last
            "last": ("zenith.floor", "zenith.heavens."),
            "lawMends": [(turn, "50fe5893134886a9")]}


def build(stamp):
    beings, mats, fields = zenith()
    for b in beings:
        if b["objectID"] == "zenith.heavens.reflection":
            b["authoredProperties"]["zenithClock"] = pv("bool", True)
    law_list = laws(stamp)
    return {"zone": ZONE, "objects": beings, "materials": mats, "spatialFields": fields,
            # Its look rests on environmentResponseExpr reaching the shaders (4ce237c15), with noise in it (c65cf891d),
            # and on meshes reading every light (74f9fdcd1, late on 2026-12-24).
            "needs": "an Earthcall built from 2026-12-25 or later. An older build draws it black or wrongly lit, or stops as you go in",
            "rootProperties": {"view.farPlane": pv("float", FAR)}, "laws": law_list,
            **mends(beings, mats, fields, law_list)}
