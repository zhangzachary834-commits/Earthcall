"""Cavern of Light, deepened. "The light shines in the darkness, and the darkness has not
overcome it" (John 1:5). "In your light do we see light" (Psalm 36:9).

The Zone was named for light and held none: a cube and seventy rings inside it, all standing in one
place. They are untouched. A cavern now surrounds them, and one shaft of daylight comes down
through its roof and rests on them. Everything else a Person can see by, crystals, glow-worms
and the moving caustics overhead, is thrown by that light and by the still lake under it.

Claude Code / session session_01XS3MrXotdYBaqrKqtcZUhm / 2026-12-23.
"""
from zone_deepening_math import *  # noqa: F401,F403
from zone_deepening_math import X, Y, Z, T, P, WHITE

ZONE = "Cavern of Light"
SKY_R, FAR = 260.0, 640.0
RX, RY = 46.0, 23.0                     # the hall: 92 m across, 23 m to the crown
HOLE = 3.4                              # the opening in the roof
CELL = 5.6                              # one stalactite per cell
CLUSTERS = [                            # x, z, scale, turn, colour name
    (-8.5, -10.5, 1.35, 0.3, "aqua"), (9.8, -13.0, 1.75, 1.1, "violet"), (-17.5, 3.0, 1.55, 2.2, "rose"),
    (16.0, 5.0, 1.30, 0.8, "aqua"), (-3.5, -27.0, 2.60, 1.9, "gold"), (4.0, 17.0, 1.60, 2.7, "violet"),
]
COLOURS = {"aqua": (0.12, 0.95, 1.10), "violet": (0.62, 0.26, 1.25), "rose": (1.20, 0.26, 0.66), "gold": (1.25, 0.80, 0.24)}


def frac1(name):
    return sub(v(name), component(floor3(vec3(v(name), 0.0, 0.0)), "x"))


def cave_sdf():
    """Free space is an ellipsoid roughened by noise. Two lower bounds on the distance are
    combined: far from the wall the plain ellipsoid less the most the noise can bite, and near
    it the noisy surface at a safe step."""
    unit = sqrt_(poly((1 / RX ** 2, {"x": 2}), (1 / RX ** 2, {"z": 2}), (1 / RY ** 2, {"yy": 2})))
    rough = add(mul(3.4, noise(mul(X, 0.13), mul(v("yy"), 0.16), mul(Z, 0.13))),
                mul(0.75, noise(mul(X, 0.52), mul(v("yy"), 0.30), mul(Z, 0.52))))
    wall = max_(sub(v("base"), 3.4), mul(0.62, add(v("base"), rough)))
    # one stalactite per cell, hanging from the local roof; the lowest ones reach the lake
    cx = lambda q: component(floor3(vec3(mul(q, 1 / CELL), 0.0, 0.0)), "x")
    hang = let("cx", cx(X), let("cz", cx(Z), let("k", poly((12.9898, {"cx": 1}), (78.233, {"cz": 1}), (0.7, {})),
           let("h", abs_(sin_("k", 1.0)), let("g", abs_(sin_("k", 1.7, 0.9)),
           let("qx", poly((CELL, {"cx": 1}), (CELL / 2, {}), (1.3, {"h": 1}), (-0.65, {})),
           let("qz", poly((CELL, {"cz": 1}), (CELL / 2, {}), (1.3, {"g": 1}), (-0.65, {})),
           let("far2", poly((1, {"qx": 2}), (1, {"qz": 2})),
           # height of the point above this one's tip. Nothing hangs near the shaft or the shore.
           let("tip", add(mul(RY, sqrt_(max_(sub(1.0, mul(v("far2"), 1 / RX ** 2)), 0.0)), poly((0.18, {}), (0.95, {"g": 1}))),
                          mul(200.0, clamp(sub(1.0, mul(v("far2"), 1 / 150.0)))), -2.2),
           let("up", sub(v("yy"), v("tip")),
           let("q", hyp(sub(X, v("qx")), sub(Z, v("qz"))),
           mul(0.94, min_(sub(v("q"), add(poly((0.03, {}), (0.115, {"up": 1})), mul(0.07, sin_("up", 3.6)))),
                         1.35)))))))))))))
    chimney = max_(sub(hyp(X, Z), HOLE), sub(10.0, v("yy")))           # < 0 inside the shaft of open air
    solid = min_(wall, hang)
    return let("yy", abs_(Y), let("base", mul(RY, sub(1.0, unit)), max_(solid, sub(0.0, chimney))))


def rock():
    """Wet limestone in bands, veined with something that keeps the light it is given."""
    band = noise(mul(X, 0.20), mul(Y, 0.85), mul(Z, 0.20))
    fine = noise(mul(X, 1.7), mul(Y, 1.1), mul(Z, 1.7))
    vein = pow_(clamp(sub(1.0, mul(7.0, abs_(noise(mul(X, 0.31), mul(Y, 0.36), mul(Z, 0.31)))))), 3.0)
    water = add(0.50, mul(0.50, clamp(mul(add(Y, 0.02), 30.0))))
    body = add(vec3(0.42, 0.40, 0.46), mul(band, vec3(0.34, 0.24, 0.16)), mul(fine, vec3(0.16, 0.16, 0.18)),
               mul(vein, vec3(0.03, 0.30, 0.40)))
    return mul(water, body)


def cluster_sdf(seed, scale):
    """Seven hexagonal crystals leaning out of one root. Each is a rotated prism with a
    six-sided point: three |.| folds and a max."""
    out = []
    for i in range(7):
        a = seed + i * 2.399963
        lean = 0.0 if i == 0 else 0.34 + 0.13 * (i % 3)
        ln = (3.5 if i == 0 else 2.7 - 0.24 * i) * scale
        rad = (0.44 if i == 0 else 0.33 - 0.022 * i) * scale
        root = (0.0 if i == 0 else 0.42 * scale)
        bx, bz = root * math.cos(a), root * math.sin(a)
        w = (math.sin(lean) * math.cos(a), math.cos(lean), math.sin(lean) * math.sin(a))
        u = (-math.sin(a), 0.0, math.cos(a))
        s = (w[1] * u[2] - w[2] * u[1], w[2] * u[0] - w[0] * u[2], w[0] * u[1] - w[1] * u[0])
        ax = lambda d: poly((d[0], {"x": 1}), (d[1], {"yy": 1}), (d[2], {"z": 1}), (-(d[0] * bx + d[2] * bz), {}))
        hexa = max_(abs_(v("cu")), add(mul(0.5, abs_(v("cu"))), mul(0.8660254, abs_(v("cs")))))
        point = add(mul(0.86, v("hx")), poly((0.51, {"cw": 1}), (-0.51 * ln, {})))
        out.append(let("cu", ax(u), let("cs", ax(s), let("cw", ax(w), let("hx", hexa,
                   max_(max_(sub(v("hx"), rad), sub(point, 0.0)), sub(-0.6, v("cw"))))))))
    while len(out) > 1:
        out = [min_(out[i], out[i + 1]) if i + 1 < len(out) else out[i] for i in range(0, len(out), 2)]
    return let("yy", abs_(Y), out[0])


def crystal_colour(rgb3, scale):
    """Brightest at the point, deep at the root, with growth bands."""
    r, g, b = rgb3
    water = add(0.42, mul(0.58, clamp(mul(add(Y, 0.02), 30.0))))
    rise = clamp(mul(abs_(Y), 1 / (3.4 * scale)))
    bands = add(0.86, mul(0.22, noise(mul(X, 1.1), mul(Y, 3.4), mul(Z, 1.1))))
    return mul(water, bands, let("h", rise, add(mul(add(0.24, mul(0.95, v("h"))), vec3(r, g, b)),
                                                mul(pow_(v("h"), 3.0), vec3(0.75, 0.75, 0.75)))))


def stones_sdf():
    """The shore: a low flat island round the rings, and stepping stones going out from it.
    Tops at y = 0.04, so a Person walks on them where the floor of the world already is."""
    slabs = [(0.0, 0.0, 4.6), (0.4, 6.4, 1.25), (-1.6, 9.6, 1.05), (0.9, 12.6, 1.2), (-5.7, -4.0, 1.2), (-8.0, -6.4, 1.0),
             (5.9, -4.4, 1.25), (8.1, -7.6, 1.05), (9.4, -10.6, 1.15), (1.0, -7.2, 1.15), (-0.6, -10.6, 1.3), (-1.8, -14.2, 1.1),
             (-2.4, -18.0, 1.3), (-3.0, -22.0, 1.2)]
    ds = [sub(hyp(sub(X, a), sub(Z, b)), r) for a, b, r in slabs]
    while len(ds) > 1:
        ds = [min_(ds[i], ds[i + 1]) if i + 1 < len(ds) else ds[i] for i in range(0, len(ds), 2)]
    edge = mul(0.34, noise(mul(X, 0.95), 0.3, mul(Z, 0.95)))
    return mul(0.8, max_(add(ds[0], edge), sub(abs_(Y), 0.04)))


def cave_light():
    """What the rock and the water do with the light: a breathing caustic net thrown up from
    the lake, and glow-worms on the roof, each keeping its own slow time."""
    warp = lambda a, b, f, rate: poly((f, {a: 1}), (0.35 * f, {b: 1}), (rate, {"t": 1}))
    c1 = let("n1", warp("x", "z", 0.62, 0.55), sin_("n1"))
    c2 = let("n2", warp("z", "x", -0.71, 0.43), sin_("n2"))
    swirl = noise(mul(X, 0.22), poly((0.16, {"y": 1}), (0.11, {"t": 1})), mul(Z, 0.22))
    line = lambda e: pow_(clamp(sub(1.0, abs_(e))), 8.0)
    caustic = add(line(add(c1, mul(2.2, swirl))), line(add(c2, mul(-2.2, swirl))))
    rise = clamp(sub(1.0, mul(abs_(Y), 1 / 19.0)))
    # glow-worms: small spheres of light set through the rock, one to a 1.1 m cell, seen where
    # the surface passes through them and only high up
    cell = lambda q: component(floor3(vec3(mul(q, 0.9), 0.0, 0.0)), "x")
    worm = let("wx", cell(X), let("wz", cell(Z), let("wy", cell(abs_(Y)), let("k", poly((12.9898, {"wx": 1}), (78.233, {"wz": 1}), (37.719, {"wy": 1})),
           let("h", abs_(sin_("k", 1.0, 0.4)), let("g", abs_(sin_("k", 1.37, 1.9)),
           let("d2", add(sq(sub(sub(mul(X, 0.9), v("wx")), poly((0.2, {}), (0.6, {"h": 1})))),
                         sq(sub(sub(mul(Z, 0.9), v("wz")), poly((0.2, {}), (0.6, {"g": 1})))),
                         sq(sub(sub(mul(abs_(Y), 0.9), v("wy")), 0.5))),
           let("beat", poly((0.7, {"t": 1}), (40.0, {"g": 1})),
           mul(sq(clamp(sub(1.0, mul(42.0, v("d2"))))), clamp(mul(4.0, sub(v("h"), 0.10))),
               add(0.62, sin_("beat", 1.0, 0.0, 0.38)), clamp(mul(0.16, sub(abs_(Y), 6.5))))))))))))
    pools = []
    for x, z, sc, _, name in CLUSTERS:
        r, g, b = COLOURS[name]
        d2 = add(sq(sub(X, x)), sq(sub(Z, z)), sq(sub(abs_(Y), 2.0)))
        pools.append(mul(div(4.2 * sc, add(6.0, d2)), vec3(r, g, b)))
    gate = clamp(mul(sub(120.0, length_(P)), 0.1))
    return mul(gate, add(vec3(0.034, 0.044, 0.070), mul(rise, caustic, vec3(0.020, 0.095, 0.120)),
                         mul(worm, vec3(1.1, 5.2, 5.6)), *pools))


def sky():
    """Daylight above the roof, seen only through the opening: a deep morning blue brightening
    toward the sun, with cloud drifting over."""
    up = v("dy")
    cloud = clamp(mul(1.8, add(0.10, noise(poly((3.0, {"dx": 1}), (0.03, {"t": 1})), mul(up, 3.0), mul(v("dz"), 3.0)))))
    return add(mul(up, vec3(0.42, 0.66, 1.05)), mul(pow_(up, 40.0), vec3(1.2, 1.0, 0.7)), mul(cloud, vec3(0.55, 0.50, 0.44)))


def cavern():
    beings, mats = [], []
    d, m = dome("cavern.light", SKY_R, "The Day Above"); beings.append(d); mats.append(m)
    beings.append(field_object("cavern.light.hall", "The Hall", "the cavern itself, and its reflection in the lake",
                               "material.cavern.light.rock", (0, 0, 0), (50.0, 29.0, 50.0), cave_sdf()))
    mats.append(material("cavern.light.rock", 1.0, 0.95, 0.35, 28.0, rock()))
    beings.append(field_object("cavern.light.shore", "The Shore", "flat stones to stand on, at the height of the floor",
                               "material.cavern.light.shore", (0, 0, -4.7), (14.0, 0.045, 19.2),
                               stones_sdf_centred()))
    mats.append(material("cavern.light.shore", 1.0, 0.95, 0.45, 30.0,
                         add(vec3(0.24, 0.23, 0.27), mul(noise(mul(X, 1.9), 0.0, mul(Z, 1.9)), vec3(0.26, 0.24, 0.22)))))
    notes = {"aqua": 220.0, "violet": 261.63, "rose": 329.63, "gold": 164.81}
    for i, (x, z, sc, turn, name) in enumerate(CLUSTERS, 1):
        beings.append(field_object(f"cavern.light.crystal.{i}", f"Crystal {i}", "light the rock has kept; touch it and it sounds",
                                   f"material.cavern.light.crystal.{i}", (x, 0, z), (2.7 * sc, 3.75 * sc, 2.7 * sc), cluster_sdf(turn, sc),
                                   {"cavernCrystal": pv("bool", True), "rungAt": pv("float", -100.0),
                                    "acoustic.frequency": pv("float", notes[name] * (2.0 if i > 3 and name != "gold" else 1.0)),
                                    "acoustic.amplitude": pv("float", 0.18)}))
        mats.append(material(f"cavern.light.crystal.{i}", 1.0, 0.6, 0.9, 70.0, crystal_colour(COLOURS[name], sc)))
    return beings, mats


def stones_sdf_centred():
    """stones_sdf is written about the Zone's centre; the being that carries it sits at z = -4.7."""
    return shift_z(stones_sdf(), -4.7)


def shift_z(node, dz):
    """Rebind z so an expression written about the origin reads right on a being centred at dz."""
    def walk(e):
        if isinstance(e, dict):
            if e.get("op") == 1 and e.get("var") == "z":
                return poly((1.0, {"z": 1}), (dz, {}))
            return {k: walk(x) for k, x in e.items()}
        return [walk(x) for x in e] if isinstance(e, list) else e
    return walk(node)


def lights():
    # The shaft: the first light, so the cube at the centre is lit by it too.
    cone = clamp(mul(sub(add(HOLE, mul(0.055, sub(0.0, Y))), hyp(X, Z)), 1.3))
    shaft = light("cavern.light.shaft", "The Shaft", "daylight through the roof, resting on the rings", (0.0, 60.0, 0.0),
                  (1.0, 0.93, 0.78), 1.0, 0.30, 0.90, 0.5, radiance=cone, reach=150.0, chroma=vec3(0.012, 0.011, 0.010))
    shaft["lightChroma"] = piecewise(mul(clamp(mul(sub(150.0, length_(P)), 0.02)), add(0.02, mul(0.98, cone)), vec3(0.75, 0.67, 0.54)))
    glow_ = light("cavern.light.kept", "Kept Light", "caustics from the lake, glow-worms, and the crystals' own colour", (0, 0, 0),
                  (0.4, 0.9, 1.0), 1.0, 0.2, 0.0, 0.0, radiance=0.0, chroma=cave_light())
    out = [shaft, glow_,
           living_sky("cavern.light", SKY_R, "The Day", "drifting cloud over the opening", sky())]
    for i, k in ((1, 1), (2, 2), (5, 5)):
        x, z, sc, _, name = CLUSTERS[k - 1]
        r, g, b = COLOURS[name]
        out.append(light(f"cavern.light.crystal.{k}.glow", f"Crystal {k}'s light", "coloured light thrown on the rock", (x, 3.0 * sc, z),
                         (r, g, b), 1.0, 0.0, 1.0, 0.7, radiance=div(26.0 * sc, add(26.0, dot_(P, P))), reach=90.0, chroma=vec3(r, g, b)))
    return out


def media():
    """The shaft seen from the side: dust drifting down through one column of day."""
    rr = hyp(X, Z)
    edge = sub(add(HOLE, mul(0.055, sub(12.0, Y))), rr)
    dust = add(0.80, mul(0.55, noise(mul(X, 0.55), poly((0.16, {"y": 1}), (0.16, {"t": 1})), poly((0.55, {"z": 1}), (0.05, {"t": 1})))))
    mote = pow_(clamp(mul(1.5, noise(poly((1.25, {"x": 1}), (0.06, {"t": 1})), poly((1.25, {"y": 1}), (0.22, {"t": 1})), mul(Z, 1.25)))), 5.0)
    body = clamp(mul(edge, 0.55))
    beam = mul(body, add(mul(0.058, dust), mul(0.14, mote)), vec3(1.0, 0.88, 0.64))
    out = [glow("cavern.light.beam", "The Beam", "one column of day, and the dust that shows it", (0, 12.0, 0), (4.8, 12.0, 4.8),
                clamp(mul(edge, 20.0)), beam)]
    refl = mul(clamp(mul(sub(add(HOLE, mul(0.055, add(12.0, Y))), rr), 0.55)), mul(0.013, dust), vec3(0.62, 0.86, 1.0))
    out.append(glow("cavern.light.beam.reflected", "The Beam in the Lake", "the same column going down", (0, -12.0, 0), (4.8, 12.0, 4.8),
                    clamp(mul(sub(add(HOLE, mul(0.055, add(12.0, Y))), rr), 20.0)), refl))
    # mist on the lake: seen edge-on it thickens by itself
    mist = clamp(add(0.10, mul(1.2, noise(poly((0.11, {"x": 1}), (0.05, {"t": 1})), mul(Y, 0.3), poly((0.11, {"z": 1}), (0.03, {"t": 1}))))))
    out.append(glow("cavern.light.mist", "Lake Mist", "a low breath over still water", (0, 0.45, 0), (42.0, 0.45, 42.0), 1.0,
                    mul(mist, clamp(sub(1.0, mul(add(Y, 0.45), 1.1))), vec3(0.0035, 0.0120, 0.0170))))
    return out


def laws(stamp):
    since = clamp(poly((1, {"t": 1}), (-1, {"rung": 1})), 0.0, 8.0)
    return [
        law("law-cavern-crystal-ring", "Cavern of Light: a crystal touched gives back a tone", 0, 0, cond("cavernCrystal", 0, True),
            sequence(map_("rungAt", {"t": "time"}, v("t")), sound("acoustic.frequency", "acoustic.amplitude", "sine"),
                     map_("@cavern.light.touched.origin.x", {"a": "position.x"}, v("a")),
                     map_("@cavern.light.touched.origin.z", {"a": "position.z"}, v("a")),
                     map_("@cavern.light.touched.rungAt", {"t": "time"}, v("t"))),
            ["object-clicked"], stamp),
        law("law-cavern-crystal-bloom", "Cavern of Light: the tone opens as light across the hall, and settles", 1, 1,
            cond("cavernBloom", 0, True),
            sequence(map_("@cavern.light.touched.origin.y", {"t": "time", "rung": "@cavern.light.touched.rungAt"}, mul(-10.0, since)),
                     map_("@cavern.light.touched.light.intensity", {"t": "time", "rung": "@cavern.light.touched.rungAt"},
                          let("e", since, mul(1.8, exp_("e", -0.55), clamp(sub(8.0, v("e"))))))),
            [], stamp),
    ]


def build(stamp):
    beings, mats = cavern()
    ls = lights()
    # The touched light reads its own height as time since the touch, as in the Temple.
    ls.append(light("cavern.light.touched", "The Bloom", "a ring of light opening from a touched crystal", (0, -1000.0, 0), (0.7, 1.0, 1.0),
                    0.0, 1.0, 0.0, 0.0, radiance=0.0,
                    chroma=let("behind", max_(sub(mul(0.8, Y), hyp(X, Z)), 0.0),  # held at 0 ahead of the front, or exp overflows
                               mul(clamp(mul(v("behind"), 1.4)), exp_("behind", -0.30), vec3(0.45, 1.0, 1.0))),
                    props={"rungAt": pv("float", -100.0)}))
    for b in beings:
        if b["objectID"] == "cavern.light.shore":
            b["authoredProperties"]["cavernBloom"] = pv("bool", True)
    return {"zone": ZONE, "objects": beings, "materials": mats, "spatialFields": ls + media(),
            "rootProperties": {"view.farPlane": pv("float", FAR)}, "laws": laws(stamp)}
