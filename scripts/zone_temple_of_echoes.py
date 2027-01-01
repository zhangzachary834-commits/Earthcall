"""Temple of Echoes, deepened. "Deep calls to deep at the roar of your waterfalls; all your
breakers and your waves have gone over me" (Psalm 42:7).

The Zone held one white cube hanging in the dark. The cube is untouched, and everything here
is centred on it: it is the voice, and the architecture is what a voice does. Ring after ring
of arches stands around it, each 1.7 times the last, one authored bay repeated outward the
way an echo is. Light leaves the cube as a gold front, crosses each ring in turn, and comes
back blue. A still water lies at y = 0, so every arch stands on its own reflection.

The cube is a tessellated being. Until 2026-12-24 the engine lit one of those by the first light's
numbers and none of its fields, and this Zone leaned on that; when the engine learned to read every
light's fields, the cube went nearly black. Zach, 2026-12-31: "FIX THE TEMPLE CUBE". The light at
its heart now lights it on purpose: see cube_light().

Claude Code / session session_01XS3MrXotdYBaqrKqtcZUhm / 2026-12-23, 2026-12-31.
"""
from zone_deepening_math import *  # noqa: F401,F403
from zone_deepening_math import X, Y, Z, T, P, WHITE

ZONE = "Temple of Echoes"
CX, CY, CZ = 1.0404, 3.7, -4.8893      # where object-997, the cube, already hangs
SKY_R, FAR = 620.0, 1400.0
R1, RATIO = 11.0, 1.7
K = math.log(RATIO)
RINGS = 5                               # rings 0..5; the last stands 156 m out
SPEED, SPACING = 9.0, 36.0              # the call leaves at 9 m/s, a new one every 4 s


def ring_frame(body):
    """Bind k (which echo this is), s (its scale), and q, u, w: the point in that ring's own
    units. A ring's cell ends midway to the next ring's wall."""
    # floor(ln(a / R1) / K + 0.4344): the 0.4344 puts the cell edge at the arithmetic midpoint.
    return let("lna", {"op": 0, "scalarForm": {"terms": [
                {"c": 1 / K, "factors": {}, "trans": [{"kind": 3, "var": "am", "scale": 1.0, "shift": 0.0}]},
                {"c": 0.4344 - math.log(R1) / K, "factors": {}}]}},
           let("k", clamp(component(floor3(vec3(v("lna"), 0.0, 0.0)), "x"), 0.0, RINGS),
           let("s", exp_("k", K),
           let("q", div(v("a"), v("s")), let("u", div(v("b"), v("s")), let("w", div(v("yy"), v("s")), body))))))


def opening(half, spring, centre):
    """Signed distance to a pointed-arch opening: two straight jambs to the springline, then
    arcs struck from beyond the centreline. One hypot is both."""
    return sub(hyp(add(v("u"), centre), max_(sub(v("w"), spring), 0.0)), add(half, centre))


ARCH_HALF = poly((1.52, {}), (-0.11, {"k": 1}))     # each echo speaks through a narrower door
WALL, HEIGHT, SPRING = 0.42, 7.6, 3.5


def arcade_sdf():
    arch = opening(ARCH_HALF, SPRING, 1.45)
    slab = v("sl")                                     # |q - R1| - WALL
    wall = max_(max_(slab, sub(v("w"), HEIGHT)), sub(0.0, v("ar")))
    moulding = sub(hyp(slab, sub(v("ar"), 0.27)), 0.13)   # colonnette and archivolt in one line
    cornice = max_(sub(slab, 0.26), sub(abs_(sub(v("w"), HEIGHT)), 0.17))
    ring = min_(min_(wall, moulding), cornice)
    # Never step past the neighbouring ring: inside a cell, both walls are at least this far.
    guard = min_(poly((1, {"q": 1}), (-(R1 / RATIO + 0.8 / RATIO), {})), poly((R1 * RATIO - 0.8 * RATIO, {}), (-1, {"q": 1})))
    guard = max_(guard, 0.6)
    rings = mul(v("s"), min_(let("sl", sub(abs_(sub(v("q"), R1)), WALL), let("ar", arch, ring)), guard))
    return let("yy", abs_(Y), bays(16, 0.0, let("am", max_(v("a"), 1.0), ring_frame(rings))))


def crown_sdf():
    """Sixteen ribs springing from the first ring's piers to an open eye above the cube, and
    a pinnacle on every pier. The eye is left open to the sky."""
    rib_r = 15.2
    rib = sub(hyp(sub(hyp(add(v("a2"), 4.0), sub(v("yy"), 7.3)), rib_r), v("b2")), 0.17)
    rib = max_(max_(rib, sub(7.0, v("yy"))), sub(2.3, v("a2")))
    eye_y = 7.3 + math.sqrt(rib_r ** 2 - 6.3 ** 2)
    eye = sub(hyp(sub(v("rr"), 2.3), sub(v("yy"), eye_y)), 0.24)
    band_y = 7.3 + math.sqrt(rib_r ** 2 - 11.0 ** 2)
    band = sub(hyp(sub(v("rr"), 7.0), sub(v("yy"), band_y)), 0.13)
    pin = max_(add(mul(0.980, hyp(sub(v("a2"), 11.2), v("b2"))), poly((0.196, {"yy": 1}), (-0.196 * 10.7, {}))),
               sub(7.72, v("yy")))
    return let("yy", abs_(Y), bays(16, 11.25, let("rr", hyp(X, Z), min_(min_(rib, pin), min_(eye, band))), "a2", "b2"))


def stone(gilt_only=False):
    """Moonstone, gilded where the moulding runs. Below the water it is seen through depth."""
    grain = add(0.86, mul(0.30, noise(mul(X, 0.55), mul(Y, 0.9), mul(Z, 0.55))))
    water = add(0.55, mul(0.45, clamp(mul(add(Y, 0.02), 30.0))))
    if gilt_only:
        return mul(water, vec3(2.3, 1.55, 0.66))
    fade = exp_("k", -0.16)                              # an echo loses a little of itself each time
    course = smoothish(abs_(sub(sub(mul(v("w"), 1.25), component(floor3(vec3(mul(v("w"), 1.25), 0.0, 0.0)), "x")), 0.5)), 0.46, 0.49)
    gild = clamp(mul(sub(0.17, hyp(max_(v("sl"), 0.0), sub(v("ar"), 0.27))), 14.0))
    body = add(mul(sub(1.0, gild), sub(1.0, mul(0.35, course)), grain, vec3(0.64, 0.62, 0.74)),
               mul(gild, vec3(2.7, 1.75, 0.66)))
    return let("yy", abs_(Y), bays(16, 0.0, let("am", max_(v("a"), 1.0), ring_frame(
        let("sl", sub(abs_(sub(v("q"), R1)), WALL), let("ar", opening(ARCH_HALF, SPRING, 1.45), let("gild", gild,
            mul(water, fade, body))))))))


VOICE_AMBIENT = 0.07                    # how much of the Call's colour a being takes from standing in it


def cube_light():
    """What the Call gives the cube, and nothing but the cube: white, with a tone of its own for each
    face so they can be told apart and a bright line where two meet. It blushes gold as a call leaves
    it, and blue as an answer comes home. Reads r, c1 and c2, which fronts() binds. It is over by
    1.25 m, short of the nearest halo. (A piece of its own would cost the rest nothing, but a light's
    colour takes pieces cut by one coordinate only, and refuses one cut by a ball.)"""
    near = clamp(mul(4.0, sub(1.25, v("r"))))
    face = lambda axis, side, gives: mul(gives, clamp(poly((80.0 * side, {axis: 1}), (-80.0 * 0.4875, {}))))
    faces = add(poly((0.80, {}), (0.06, {"y": 1})), face("y", 1, 0.25), face("z", 1, 0.17), face("x", 1, 0.09),
                face("x", -1, 0.05), face("z", -1, 0.09))
    hue = add(vec3(0.97, 0.98, 1.0), mul(exp_("c1", -6.0), vec3(0.0, -0.24, -0.62)), mul(exp_("c2", -7.0), vec3(-0.52, -0.22, 0.0)))
    return mul(near, 1.0 / VOICE_AMBIENT, faces, hue)


def fronts(gate_sign, *more):
    """The call and the answer. A front is sharp ahead and long behind, so the phase behind it
    is what decays: exp(-6 * fraction since it passed)."""
    fract = lambda e, nm, inner: let(nm + "0", e, let(nm, sub(v(nm + "0"), component(floor3(vec3(v(nm + "0"), 0.0, 0.0)), "x")), inner))
    call = poly((SPEED / SPACING, {"t": 1}), (-1.0 / SPACING, {"r": 1}))
    answer = poly((SPEED / SPACING, {"t": 1}), (1.0 / SPACING, {"r": 1}), (0.5, {}))
    lit = add(vec3(0.090, 0.085, 0.120),
              mul(exp_("c1", -7.0), div(1.0, add(1.0, mul(v("r"), 0.018))), vec3(1.75, 1.04, 0.40)),
              mul(exp_("c2", -8.0), div(1.0, add(1.0, mul(v("r"), 0.030))), vec3(0.22, 0.56, 1.45)))
    gate = clamp(mul(add(mul(Y, gate_sign), CY), 20.0))
    return let("r", length_(P), fract(call, "c1", fract(answer, "c2", mul(gate, add(lit, *more) if more else lit))))


def sky():
    """Deep night, warm at the horizon, with the same call crossing it from the zenith out."""
    up = v("dy")
    ground = add(mul(pow_(sub(1.0, up), 5.0), vec3(0.34, 0.20, 0.22)), mul(pow_(sub(1.0, up), 1.6), vec3(0.030, 0.050, 0.130)),
                 vec3(0.006, 0.010, 0.034))
    # half-angle from the zenith, so rings leave the zenith evenly
    phase = poly((0.10, {"t": 1}), (-2.4, {"zen": 1}))
    ring = let("zen", sqrt_(mul(0.5, max_(sub(1.0, up), 0.0))), let("sp", phase,
           let("sf", sub(v("sp"), component(floor3(vec3(v("sp"), 0.0, 0.0)), "x")),
           mul(exp_("sf", -11.0), vec3(0.10, 0.085, 0.125)))))
    veil = mul(clamp(add(0.05, mul(1.5, noise(mul(v("dx"), 2.6), poly((3.4, {"dy": 1}), (0.02, {"t": 1})), mul(v("dz"), 2.6))))),
               vec3(0.055, 0.050, 0.150))
    return add(ground, ring, veil, wheel(stars(170.0, 0.00095, 0.25, 30.0), 28.0, 0.006))


def temple():
    gold = ("temple.echo.gold", 0.85, 0.55, 0.9, 60.0)
    beings, mats = [], []
    d, m = dome("temple.echo", SKY_R, "The Listening Sky"); beings.append(d); mats.append(m)
    beings.append(field_object("temple.echo.arcades", "The Echoing Arcades", "one bay repeated outward, each ring 1.7 times the last",
                               "material.temple.echo.stone", (CX, 0, CZ), (190.0, 126.0, 190.0), arcade_sdf()))
    beings.append(field_object("temple.echo.crown", "The Open Crown", "sixteen ribs gathering to an open eye above the voice",
                               "material.temple.echo.gold", (CX, 0, CZ), (12.6, 21.8, 12.6), crown_sdf()))
    mats.append(material("temple.echo.stone", 1.0, 0.85, 0.22, 34.0, stone()))
    mats.append(material(*gold, stone(gilt_only=True)))
    # a low round of stone at the water, under the cube
    rr = hyp(X, Z)
    disc = max_(sub(rr, 3.4), sub(abs_(Y), 0.04))
    inlay = let("rr", rr, let("tr", sub(mul(v("rr"), 1.6), component(floor3(vec3(mul(v("rr"), 1.6), 0.0, 0.0)), "x")),
                add(vec3(0.16, 0.16, 0.22), mul(smoothish(v("tr"), 0.80, 0.84), vec3(3.4, 2.2, 0.80)))))
    beings.append(field_object("temple.echo.voice-stone", "The Voice Stone", "touch it, or the cube, to call",
                               "material.temple.echo.voice-stone", (CX, 0, CZ), (3.45, 0.045, 3.45), disc,
                               {"templeVoice": pv("bool", True), "templeClock": pv("bool", True),
                                "calledAt": pv("float", -100.0), "acoustic.frequency": pv("float", 146.83),
                                "acoustic.fifth": pv("float", 220.0), "acoustic.octave": pv("float", 293.66),
                                "acoustic.amplitude": pv("float", 0.22), "acoustic.soft": pv("float", 0.10)}))
    mats.append(material("temple.echo.voice-stone", 1.0, 0.8, 0.5, 40.0, inlay))
    # three gold halos turning about the cube, and their reflections
    for i, (rad, tilt, rate) in enumerate(((1.45, 24.0, 11.0), (1.78, 62.0, -7.0), (2.12, 90.0, 4.5)), 1):
        for mirror in (1, -1):
            tail = "" if mirror > 0 else ".reflected"
            ring = sub(hyp(sub(hyp(X, Z), rad), Y), 0.036)
            beings.append(field_object(f"temple.echo.halo.{i}{tail}", f"Halo {i}" + (" in the water" if mirror < 0 else ""),
                          "a turning ring about the voice", "material.temple.echo.halo" + (".deep" if mirror < 0 else ""),
                          (CX, CY * mirror, CZ), (rad + 0.05,) * 3, ring,
                          {"templeHalo": pv("bool", True), "haloTilt": pv("float", tilt), "haloRate": pv("float", rate),
                           "haloSide": pv("float", float(mirror)), **({"templeVoice": pv("bool", True)} if mirror > 0 else {})}))
    mats.append(material("temple.echo.halo", 7.0, 0.8, 1.0, 50.0, vec3(1.0, 0.74, 0.34)))
    mats.append(material("temple.echo.halo.deep", 2.6, 0.3, 0.0, 50.0, vec3(0.9, 0.74, 0.50)))
    cube = max_(max_(sub(abs_(X), 0.5), sub(abs_(Y), 0.5)), sub(abs_(Z), 0.5))
    beings.append(field_object("temple.echo.voice.reflected", "The Voice in the Water", "the cube's reflection; the cube itself is untouched",
                               "material.temple.echo.voice.reflected", (CX, -CY, CZ), (0.55,) * 3, cube))
    mats.append(material("temple.echo.voice.reflected", 5.0, 0.3, 0.0, 1.0, vec3(0.62, 0.70, 0.90)))

    fields = [
        living_sky("temple.echo", SKY_R, "The Living Sky", "moving stars, and the call crossing the heavens", sky(),
                   inside=(0.105, 0.125, 0.225), mirrored=0.45, stand=(CX + 9.0, 13.0, CZ + 15.0), solids=0.34),
        light("temple.echo.voice", "The Call and the Answer", "gold fronts out from the cube, blue ones home to it",
              (CX, CY, CZ), (1.0, 0.8, 0.5), 1.0, VOICE_AMBIENT, 1.0, 0.5, chroma=fronts(1.0, cube_light()), reach=480.0),
        light("temple.echo.deep", "Deep", "the same call, heard from under the water",
              (CX, -CY, CZ), (0.5, 0.7, 1.0), 1.15, 0.07, 1.0, 0.0, chroma=fronts(-1.0), reach=480.0),
        # A Law writes this light's height: y = -20 * (seconds since the call). Its colour reads that
        # height back as the radius of the front, so one property carries the whole wave.
        light("temple.echo.called", "The Answered Touch", "a wave sent out when a Person calls",
              (CX, -2000.0, CZ), (1.0, 0.9, 0.8), 0.0, 1.0, 0.0, 0.0, radiance=0.0,
              chroma=let("behind", max_(sub(mul(0.8, Y), hyp(X, Z)), 0.0),  # held at 0 ahead of the front, or exp overflows
                         mul(clamp(mul(v("behind"), 1.6)), exp_("behind", -0.16), vec3(1.0, 0.78, 0.62)))),
    ]
    # the fall: a veil of light let down through the eye, around the cube, into the water
    th = let("rr", hyp(X, Z), mul(clamp(sub(1.0, div(abs_(sub(v("rr"), 2.62)), 0.16))),
             clamp(add(-0.10, mul(2.6, noise(mul(X, 2.6), poly((0.34, {"y": 1}), (1.5, {"t": 1})), mul(Z, 2.6)))))))
    fields.append(glow("temple.echo.fall", "The Fall", "light coming down through the eye of the crown",
                       (CX, 10.6, CZ), (2.85, 10.6, 2.85), clamp(mul(sub(0.2, abs_(sub(hyp(X, Z), 2.62))), 40.0)),
                       mul(th, add(0.45, mul(0.022, add(Y, 10.6))), vec3(0.62, 0.86, 1.35))))
    # the water's skin: seen edge-on it brightens by itself, because the path through it lengthens
    rip = let("r", hyp(X, Z), let("c1", poly((SPEED / SPACING, {"t": 1}), (-1.0 / SPACING, {"r": 1})),
          let("c2", sub(v("c1"), component(floor3(vec3(v("c1"), 0.0, 0.0)), "x")),
          let("near", poly((9.0, {"r": 1}), (-6.5, {"t": 1})),
          add(vec3(0.012, 0.020, 0.045),
              mul(exp_("c2", -30.0), div(1.0, add(1.0, mul(0.05, v("r")))), vec3(1.9, 1.15, 0.45)),
              mul(clamp(sin_("near")), exp_("r", -0.42), vec3(0.8, 1.1, 1.6)))))))
    fields.append(glow("temple.echo.water", "The Water's Skin", "ripples carrying the call over still water",
                       (CX, 0.0, CZ), (70.0, 0.05, 70.0), 1.0, rip))
    return beings, mats, fields


def laws(stamp):
    clock = {"called": "@temple.echo.voice-stone.calledAt", "t": "time"}
    since = clamp(poly((1, {"t": 1}), (-1, {"called": 1})), 0.0, 12.0)
    is_voice = {"kind": 4, "children": [cond("templeVoice", 0, True), {"kind": 8, "otherId": "object-997"}]}
    return [
        law("law-temple-echo-call", "Temple of Echoes: a touch on the voice sends a call through every ring", 0, 0, is_voice,
            sequence(map_("@temple.echo.voice-stone.calledAt", {"t": "time"}, v("t")),
                     *(sound(f"@temple.echo.voice-stone.acoustic.{f}", f"@temple.echo.voice-stone.acoustic.{a}")
                       for f, a in (("frequency", "amplitude"), ("fifth", "soft"), ("octave", "soft")))),
            ["object-clicked"], stamp),
        law("law-temple-echo-wave", "Temple of Echoes: the wave runs outward and is spent", 1, 1, cond("templeClock", 0, True),
            sequence(map_("@temple.echo.called.origin.y", clock, mul(-20.0, since)),
                     map_("@temple.echo.called.light.intensity", clock,
                          let("e", since, mul(1.05, exp_("e", -0.30), clamp(sub(12.0, v("e"))))))),
            [], stamp),
        law("law-temple-echo-halos", "Temple of Echoes: the halos turn about the voice", 1, 1, cond("templeHalo", 0, True),
            sequence(map_("rotation", {"tilt": "haloTilt", "rate": "haloRate", "side": "haloSide", "t": "time"},
                          vec3(poly((1, {"tilt": 1, "side": 1}), (1, {"rate": 1, "side": 1, "t": 1})),
                               poly((0.6, {"rate": 1, "t": 1})), 0.0))),
            [], stamp),
    ]


def build(stamp):
    beings, mats, fields = temple()
    voice = next(f for f in fields if f["id"] == "temple.echo.voice")
    return {"zone": ZONE, "objects": beings, "materials": mats, "spatialFields": fields,
            "rootProperties": {"view.farPlane": pv("float", FAR)}, "laws": laws(stamp),
            "mends": [{"kind": "spatialFields", "id": "temple.echo.voice", "why": "lights the cube again",
                       "keys": {"lightChroma": (was_print("f6e4a10f28fe2a98"), voice["lightChroma"])}}]}
