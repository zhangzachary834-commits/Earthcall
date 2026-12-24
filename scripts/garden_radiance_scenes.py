"""The rooms themselves: what surrounds each part of Astra's Garden Room.

Home stands at the edge of a garden at dawn. A river comes down from the light with trees on
either side of it, and the work on the plinth stands between that light and the Person.

All positions follow from the one camera these rooms have (garden_radiance_math.EYE), and every
number is in metres. Commissioned by Zach; see scripts/garden_radiance_math.py for his words.

Claude Code / session_01XS3MrXotdYBaqrKqtcZUhm / 2026-12-24.
"""
from __future__ import annotations

import math

import zone_deepening_math as deep
from garden_radiance_math import *      # noqa: F401,F403
from garden_radiance_math import EYE, FOCAL, NX, NY, NZ


def view_a(px):
    return (px - 640.0) / FOCAL


def view_b(py):
    return (360.0 - py) / FOCAL


FAR = 66.0                                # how far away the painted distance stands


def distance(handle, called, role, colour, author):
    """The far world: one flat wall of light behind everything. colour reads a and b, the tangent
    of the angle right of and above the eye's own line, so what is painted has true perspective."""
    half = (52.0, 31.0, 4.0)
    being = scenery(handle, called, role, (0.0, EYE[1], EYE[2] - FAR + 2.6), half,
                    box3(X, Y, add(Z, 2.9), 51.0, 30.0, 0.3), author)
    body = let("a", poly((1.0 / FAR, {"x": 1})), let("b", poly((1.0 / FAR, {"y": 1})), colour))
    return being, paint(handle, body)


def halo(handle, called, role, origin, radius, colour, author):
    """A ball of light, brightest in the middle and gone at its edge. radius is one number or three."""
    r = radius if isinstance(radius, tuple) else (radius,) * 3
    out = sqrt_(add(*[mul(sq(k), 1.0 / (q * q)) for k, q in zip((X, Y, Z), r)]))
    # emission is per metre of the way through, so divide by that way
    fall = mul(sq(clamp(sub(1.0, out))), 1.0 / r[2])
    return bloom(handle, called, role, origin, r, c(1.0), mul(fall, rgb(*colour)), author)


# ---------------------------------------------------------------- the garden at dawn
SUN = (view_a(864), view_b(318))


def dawn_sky(b="b", clouds=True):
    """Gold at the horizon, rose, lilac, then the last blue of the night."""
    h = v(b)
    sky = ramp(h, (0.0, rgb(1.00, 0.83, 0.56)), (0.045, rgb(1.00, 0.74, 0.53)), (0.12, rgb(0.93, 0.60, 0.57)),
               (0.22, rgb(0.66, 0.53, 0.70)), (0.42, rgb(0.27, 0.36, 0.62)))
    if clouds:
        veil = fbm(mul(v("a"), 5.0), add(mul(h, 30.0), mul(v("a"), 3.0)), 2.7, 3)
        sky = mix(sky, rgb(1.0, 0.80, 0.68), mul(0.75, ease(veil, 0.02, 0.50), ease(h, 0.03, 0.10), sub(1.0, ease(h, 0.22, 0.44))))
    return sky


def sun_light(b="b"):
    """The glow about the sun; the disc itself is bright enough to clip."""
    d2 = add(sq(sub(v("a"), SUN[0])), sq(sub(v(b), SUN[1])))
    return held(d2, lambda q: add(
        mul(decay(q, 60.0), rgb(0.40, 0.23, 0.08)),
        mul(div(0.0030, add(0.0030, q)), rgb(0.55, 0.42, 0.22)),
        mul(clamp(mul(sub(0.00115, q), 2600.0)), rgb(0.9, 0.9, 0.8))))


def ridge(base, amp, freq, seed, lift):
    """Height of a range of hills: it rises on either side of the valley the light comes down."""
    return add(base, mul(lift, abs_(sub(v("a"), SUN[0]))), mul(amp, noise(mul(v("a"), freq), seed, 0.5)),
               mul(0.35 * amp, noise(mul(v("a"), 3.1 * freq), seed, 4.5)))


def tree(px, foot, tall, seed, wide=0.30):
    """A leafy tree standing `foot` below the horizon (so its distance is 1/foot eye-heights) and
    `tall` eye-heights high. Its near side is dark; its edge catches the sun."""
    at, h = view_a(px), tall * foot
    u, w = poly((1.0 / h, {"a": 1}), (-at / h, {})), poly((1.0 / h, {"b": 1}), (foot / h, {}))
    leaves = lambda gain, f, more=0.0: mul(gain, noise(mul(u, f), add(mul(w, f), seed), 1.7 * seed + more))
    canopy = add(hyp(mul(u, 1.0 / wide), mul(sub(w, 0.62), 1.0 / 0.40)), leaves(0.34, 5.0), leaves(0.30, 14.0, 3.0), leaves(0.22, 34.0, 5.0), -1.0)
    trunk = max_(sub(abs_(add(u, mul(0.02, noise(mul(w, 9.0), seed, 0.0)))), 0.020), max_(sub(w, 0.55), sub(0.0, w)))
    sunward = 1.0 if at < SUN[0] else -1.0
    lit = clamp(add(0.42, mul(1.5 * sunward, u), mul(0.9, sub(w, 0.62)), leaves(0.55, 7.0, 9.0)))
    colour = held(canopy, lambda e: add(
        mix(rgb(0.075, 0.125, 0.095), rgb(0.36, 0.39, 0.15), mul(lit, clamp(add(0.55, leaves(1.1, 24.0, 5.0))))),
        mul(pow_(clamp(add(1.0, mul(1.15, e))), 7.0), add(0.25, mul(0.75, lit)), rgb(0.78, 0.55, 0.24)),
        mul(clamp(mul(sub(0.10, foot), 6.0)), rgb(0.16, 0.10, 0.07))))
    return where(min_(canopy, trunk), colour)


def dawn_garden():
    s = "s"                                # sideways, in heights of the eye above the ground
    ground = poly((-1.0, {"b": 1}))
    bend = let("reach", pow_(max_(ground, 0.004), 0.42), mul(1.15, sin_("reach", 9.0, 0.6), sub(1.0, v("reach"))))
    sky = add(dawn_sky(), sun_light())
    hills = [
        (ridge(0.030, 0.020, 7.0, 1.3, 0.10), mix(rgb(0.86, 0.60, 0.60), rgb(0.60, 0.47, 0.64), clamp(mul(v("b"), 9.0)))),
        (ridge(0.012, 0.016, 9.0, 5.1, 0.17), mix(rgb(0.78, 0.55, 0.50), rgb(0.40, 0.36, 0.52), clamp(mul(v("b"), 9.0)))),
        (ridge(-0.004, 0.010, 14.0, 9.7, 0.13), mix(rgb(0.62, 0.50, 0.36), rgb(0.22, 0.27, 0.32), clamp(add(0.25, mul(v("b"), 10.0))))),
    ]
    warm = held(add(sq(sub(v("a"), SUN[0])), sq(sub(v("b"), SUN[1]))), lambda q: mul(div(0.010, add(0.012, q)), rgb(0.42, 0.24, 0.08)))
    # the meadow, darker and greener as it comes near
    near = clamp(mul(ground, 2.6))
    mottle = fbm(mul(v(s), 3.0), div(1.0, add(ground, 0.02)), 1.0, 2)
    along = div(1.0, add(ground, 0.02))
    bloom = lambda f, seed, colour: mul(clamp(mul(sub(noise(mul(v(s), f), mul(along, f), seed), 0.40), 9.0)), clamp(mul(sub(ground, 0.045), 14.0)), colour)
    meadow = add(mix(rgb(0.70, 0.56, 0.30), rgb(0.15, 0.27, 0.15), pow_(near, 0.55)), mul(mottle, rgb(0.10, 0.10, 0.04)),
                 mul(0.6, warm), bloom(9.0, 2.0, rgb(0.62, 0.22, 0.24)), bloom(7.0, 6.0, rgb(0.55, 0.45, 0.42)))
    # the river gives back the sky, broken by its own small waves
    ripple = mul(0.05, noise(mul(v(s), 1.6), mul(6.0, ln_("g")), 0.2))
    water = let("g", add(ground, 0.0015), let("rb", max_(add(mul(ground, 0.85), mul(ripple, clamp(mul(ground, 9.0)))), 0.0),
                add(mul(0.90, dawn_sky("rb", clouds=False)),
                    mul(decay(sq(sub(v("a"), SUN[0])), 160.0), add(0.55, mul(0.45, noise(mul(v("a"), 60.0), mul(26.0, ln_("g")), 3.0))),
                        rgb(0.75, 0.55, 0.28)))))
    bank = sub(abs_(sub(v(s), bend)), add(0.42, mul(0.10, noise(mul(5.0, ln_("g2")), 0.0, 8.0))))
    land = let("g2", add(ground, 0.0015), held(bank, lambda e: mix(water, meadow, clamp(mul(e, 26.0)))))
    out = [tree(*at) for at in ((1204, 0.150, 2.7, 3.1, 0.36), (1000, 0.105, 3.1, 5.2), (724, 0.088, 3.3, 1.4), (1262, 0.062, 3.4, 8.3),
                                (948, 0.056, 3.3, 2.6), (1122, 0.050, 3.3, 6.5), (778, 0.044, 3.4, 4.4),
                                (917, 0.030, 3.4, 7.7), (816, 0.024, 3.5, 9.1))]
    out.append(where(sub(0.0, sub(v("b"), hills[0][0])), sky))
    for (h, colour), (nxt, _) in zip(hills, hills[1:] + [(c(0.0), None)]):
        out.append(where(sub(nxt, v("b")), add(colour, warm)))
    out.append(let(s, div(sub(v("a"), SUN[0]), add(ground, 0.0015)), land))
    # long rays through the leaves, and the mist that lies along the valley at that hour
    turn = div(sub(v("b"), SUN[1]), add(abs_(sub(v("a"), SUN[0])), 0.02))
    side = clamp(mul(sub(v("a"), SUN[0]), 30.0), -1.0, 1.0)
    spokes = ease(noise(mul(turn, 4.2), mul(side, 2.0), 5.0), -0.10, 0.55)
    haze = held(add(sq(sub(v("a"), SUN[0])), sq(sub(v("b"), SUN[1]))), lambda q: add(
        mul(spokes, div(0.020, add(0.030, q)), rgb(0.27, 0.17, 0.075)),
        mul(decay(mul(sq(sub(v("b"), 0.004)), 1.0), 900.0), decay(q, 7.0), rgb(0.26, 0.17, 0.12))))
    return [where(p["where"], add(p["mathNode"], haze)) if "mathNode" in p else add(p, haze) for p in out]


def scene_far(handle, called, role, painted, author):
    """distance(), for a colour given in pieces: each piece carries its own a and b."""
    being, m = distance(handle, called, role, c(0.0), author)
    m["colorExpr"] = under(lambda node: let("a", poly((1.0 / FAR, {"x": 1})), let("b", poly((1.0 / FAR, {"y": 1})), node)), pieces(*painted))
    return being, m


# ---------------------------------------------------------------- Home: the loggia
WALL, BACK, FLOOR = -2.20, -3.10, -1.46      # the wall's near face, its far face, and the floor
ARCH_R, SPRING = 1.55, 2.25                  # half the width of an arch, and where it starts to curve
ARCH_X, PIER_X = 2.12, 3.98                  # the arch behind the sculpture, and the pier right of it
PANEL = (-2.0757, 0.975)                     # the middle of Zach's painting, seen on that wall
PLINTH = (1.55, 0.0)


def arch(a="ar", y=Y):
    """Two arches, one either side of the pier: `a` is the sideways offset from the nearer one."""
    return sub(hyp(v(a), max_(sub(y, SPRING), 0.0)), ARCH_R)


def loggia_sdf():
    ax = sub(abs_(sub(X, PIER_X)), PIER_X - ARCH_X)
    near = sub(Z, WALL)
    def shape(e):
        wall = max_(sub(abs_(sub(Z, 0.5 * (WALL + BACK))), 0.5 * (WALL - BACK)), sub(0.0, e))
        archivolt = sub(max_(sub(abs_(sub(e, 0.125)), 0.095), sub(abs_(near), 0.05)), 0.018)
        # the sunk panel the painting hangs in, and the fillet round it
        sunk = max_(box2(sub(X, PANEL[0]), sub(Y, PANEL[1]), 2.46, 2.36), sub(abs_(near), 0.07))
        rim = sub(hyp(box2(sub(X, PANEL[0]), sub(Y, PANEL[1]), 2.46, 2.36), near), 0.028)
        # a round column carrying both arches
        drum = hyp(sub(X, PIER_X), sub(Z, WALL + 0.04))
        shaft = max_(sub(drum, sub(0.185, mul(0.012, sub(Y, FLOOR)))), sub(Y, SPRING - 0.30))
        capital = sub(max_(sub(drum, add(0.17, mul(0.20, ease(Y, SPRING - 0.34, SPRING - 0.08)))), sub(abs_(sub(Y, SPRING - 0.19)), 0.13)), 0.015)
        foot = sub(max_(sub(drum, 0.235), sub(Y, FLOOR + 0.16)), 0.02)
        skirting = sub(max_(sub(abs_(sub(Y, FLOOR + 0.11)), 0.11), max_(sub(abs_(near), 0.05), sub(0.10, e))), 0.012)
        cornice = sub(max_(sub(abs_(sub(Y, 4.13)), 0.075), sub(near, 0.13)), 0.02)
        cornice = max_(cornice, sub(BACK, Z))
        rail_z = sub(Z, 0.5 * (WALL + BACK))
        rail = sub(max_(sub(abs_(sub(Y, -0.52)), 0.045), sub(abs_(rail_z), 0.13)), 0.02)
        kerb = sub(max_(sub(abs_(sub(Y, -1.36)), 0.05), sub(abs_(rail_z), 0.12)), 0.02)
        waist = add(0.040, mul(0.050, sq(wave(sub(Y, -1.31), math.pi / 0.74))), mul(0.030, wave(sub(Y, -1.31), 2.0 * math.pi / 0.74)))
        baluster = max_(mul(0.75, sub(hyp(mod_centre(X, 0.31), rail_z), waist)), sub(abs_(sub(Y, -0.94)), 0.40))
        posts = max_(min_(min_(rail, kerb), baluster), sub(e, 0.02))
        solid = min_(max_(wall, sub(0.0, sunk)), archivolt)
        for other in (rim, shaft, capital, foot, skirting, cornice, posts):
            solid = min_(solid, other)
        return solid
    return let("ar", ax, held(arch(), shape))


def stone_colour():
    """Pale limestone in long courses, with its own clouding; the sunk panel is deep green plaster,
    and what a hand would gild is gold."""
    ax = sub(abs_(sub(X, PIER_X)), PIER_X - ARCH_X)
    cloud = fbm(mul(X, 0.9), mul(Y, 0.9), mul(Z, 0.9), 3)
    grain = noise(mul(X, 9.0), mul(Y, 14.0), mul(Z, 9.0))
    course = mod_centre(Y, 0.62)
    joint = clamp(sub(1.0, mul(abs_(course), 90.0)))
    stone = add(rgb(0.80, 0.735, 0.645), mul(cloud, rgb(0.13, 0.11, 0.09)), mul(grain, 0.045, WHITE), mul(joint, rgb(-0.10, -0.10, -0.09)))
    inside = box2(sub(X, PANEL[0]), sub(Y, PANEL[1]), 2.46, 2.36)
    plaster = add(rgb(0.175, 0.330, 0.335), mul(cloud, rgb(0.055, 0.085, 0.080)), mul(grain, 0.018, WHITE))
    gilt = rgb(1.18, 0.98, 0.60)
    near = sub(Z, WALL)
    e, i = v("open"), v("inset")
    return under(lambda node: let("ar", ax, let("open", arch(), let("inset", inside, node))), pieces(
        where(max_(sub(abs_(i), 0.034), sub(-0.05, near)), gilt),
        where(max_(sub(i, 0.0), sub(-0.12, near)), plaster),
        where(max_(sub(abs_(sub(Y, SPRING - 0.06)), 0.028), sub(hyp(sub(X, PIER_X), sub(Z, WALL + 0.04)), 0.55)), gilt),
        where(max_(sub(abs_(sub(Y, 4.13)), 0.024), sub(0.0, near)), gilt),
        where(max_(max_(sub(abs_(sub(e, 0.125)), 0.020), sub(0.045, near)), sub(SPRING, Y)), gilt),
        stone))


def loggia_answer():
    """The room is lit by its arches. Every reveal turned to the garden is gold with it; the wall
    that faces the Person has the cool of the room, warming as it nears the opening."""
    ax = sub(abs_(sub(X, PIER_X)), PIER_X - ARCH_X)
    through = smoothish(sub(WALL, Z), 0.0, WALL - BACK)
    return let("ar", ax, held(arch(), lambda e: had(had(v("surfaceColor"), v("environmentRadiance")), add(
        mix(rgb(0.56, 0.50, 0.53), rgb(0.80, 0.75, 0.78), add(0.5, mul(0.5, NY))),
        mul(clamp(add(0.10, mul(0.90, NZ))), decay(max_(e, 0.0), 1.25), rgb(0.40, 0.29, 0.17)),
        mul(add(0.25, mul(1.5, through)), clamp(sub(1.0, abs_(NZ))), rgb(0.95, 0.66, 0.40)),
        mul(clamp(sub(0.0, NZ)), rgb(1.3, 0.95, 0.60)),
        mul(-0.30, decay(sub(Y, FLOOR), 3.0), WHITE)))))


def floor_colour():
    """Polished stone laid on the diagonal, cream and green, with a gold line between."""
    p1, p2 = mul(0.7071, add(X, Z)), mul(0.7071, sub(X, Z))
    size = 0.92
    c1, c2 = mod_centre(p1, size), mod_centre(p2, size)
    parity = mod_centre(add(sub(p1, c1), sub(p2, c2)), 2.0 * size)
    edge = min_(sub(0.5 * size, abs_(c1)), sub(0.5 * size, abs_(c2)))
    vein = clamp(sub(1.0, mul(9.0, abs_(add(noise(mul(X, 1.3), 0.0, mul(Z, 1.3)), mul(0.4, noise(mul(X, 4.1), 2.0, mul(Z, 4.1))))))))
    pale = add(rgb(0.70, 0.65, 0.58), mul(vein, rgb(-0.12, -0.11, -0.08)))
    deep_ = add(rgb(0.13, 0.22, 0.22), mul(vein, rgb(0.14, 0.17, 0.14)))
    laid = mix(pale, deep_, clamp(mul(sub(abs_(parity), 0.25 * size), 40.0)))
    return mix(rgb(0.80, 0.58, 0.26), laid, clamp(mul(sub(edge, 0.010), 160.0)))


def floor_answer():
    """Polished: it gives back the arches and the morning beyond them, more as the eye grows low."""
    # follow the mirrored line of sight to the wall, and see whether it meets stone or sky
    reach = div(sub(Z, WALL), max_(sub(0.0, v("rz")), 0.05))
    mx, my = add(X, mul(v("rx"), v("reach"))), add(FLOOR, mul(v("ry"), v("reach")))
    ax = sub(abs_(sub(v("mx"), PIER_X)), PIER_X - ARCH_X)
    soft = add(0.05, mul(0.06, v("reach")))
    height = div(v("ry"), max_(sub(0.0, v("rz")), 0.05))
    sky = add(ramp(height, (0.02, rgb(0.62, 0.50, 0.34)), (0.08, rgb(1.00, 0.80, 0.55)), (0.22, rgb(0.92, 0.62, 0.60)), (0.45, rgb(0.42, 0.44, 0.66))),
              mul(decay(sq(sub(v("mx"), 2.35)), 0.9), decay(abs_(sub(height, 0.10)), 9.0), rgb(0.75, 0.52, 0.24)))
    wall = rgb(0.30, 0.27, 0.27)
    seen = let("ar", ax, mix(sky, wall, clamp(add(0.5, div(arch("ar", v("my")), mul(2.0, soft))))))
    # the sun comes in under the arches and lies on the floor between the shadows of the balusters
    run = sub(Z, 0.5 * (WALL + BACK))
    wx, wy = add(X, mul(0.2577, run)), add(FLOOR, mul(0.30, run))
    ways = sub(abs_(sub(v("wx"), PIER_X)), PIER_X - ARCH_X)
    bars = ease(abs_(mod_centre(v("wx"), 0.31)), 0.035, 0.105)
    over = ease(v("wy"), -0.50, -0.38)
    sun = mul(clamp(mul(sub(ARCH_R, abs_(ways)), 5.0)), max_(bars, over), sub(1.0, mul(sub(1.0, over), ease(v("wy"), -0.62, -0.55))))
    sun = let("wx", wx, let("wy", wy, sun))
    lit = had(v("surfaceColor"), add(rgb(0.42, 0.39, 0.44), mul(decay(sub(Z, WALL), 0.18), sun, rgb(1.10, 0.76, 0.43))))
    gloss = add(0.16, mul(0.62, grazing(3.0)))
    r = mirrored_eye()
    body = add(mul(sub(1.0, gloss), lit), mul(gloss, seen))
    return had(v("environmentRadiance"), let("rx", component(r, "x"), let("ry", component(r, "y"), let("rz", component(r, "z"),
               let("reach", reach, let("mx", mx, let("my", my, body)))))))


def frame_sdf(half, broad, deep_):
    """A moulded frame round an opening: `half` is the half-width it leaves clear."""
    ring = sub(max_(abs_(X), abs_(Y)), half)
    # the moulding is steep, so the step along a ray is shortened to match
    return held(ring, lambda e: mul(0.36, sub(max_(max_(sub(0.0, e), sub(e, broad)),
               sub(Z, add(-0.02, mul(deep_, add(0.55, mul(0.45, wave(e, 2.0 * math.pi / broad * 1.5, 0.9))))))), 0.012)))


def gilded(warm=(1.0, 0.70, 0.30)):
    """Old gold: it takes its brightness from what it reflects."""
    r = mirrored_eye()
    seen = let("ry", component(r, "y"), let("rx", component(r, "x"), add(
        mix(rgb(0.22, 0.17, 0.16), rgb(0.98, 0.90, 0.82), ease(v("ry"), -0.45, 0.70)),
        mul(clamp(sub(1.0, mul(5.0, abs_(sub(v("ry"), 0.32))))), 0.55, WHITE),
        mul(ease(v("rx"), 0.15, 0.8), rgb(0.55, 0.42, 0.30)))))
    return had(had(v("environmentRadiance"), v("surfaceColor")), add(seen, mul(0.35, grazing(3.0), WHITE)))


def plinth_sdf(top):
    """A fluted drum on a stepped foot. y is measured from the middle of the field."""
    r = hyp(X, Z)
    lo = -(top - FLOOR) / 2.0
    hi = -lo
    fluted = deep.bays(16, 0.0, max_(sub(r, 0.330), sub(0.052, hyp(sub(v("a"), 0.352), v("b")))))
    shaft = max_(fluted, max_(sub(Y, hi - 0.13), sub(lo + 0.17, Y)))
    slab = sub(max_(sub(r, 0.425), sub(abs_(sub(Y, hi - 0.045)), 0.034)), 0.011)
    neck = sub(hyp(sub(r, 0.350), sub(Y, hi - 0.115)), 0.026)
    foot = sub(max_(sub(r, 0.440), sub(abs_(sub(Y, lo + 0.055)), 0.055)), 0.012)
    ring = sub(hyp(sub(r, 0.370), sub(Y, lo + 0.14)), 0.034)
    return mul(0.8, min_(min_(min_(shaft, slab), min_(neck, foot)), ring))


ROOM = ((-8.6, -2.4, -4.0), (8.6, 5.0, 6.4))        # what stands about the Person, in the room's own metres


def ground_of(handle, called, role, colour, response, author):
    """The floor of a room: its top at FLOOR."""
    return place(handle, called, role, (0, 0, 0), (-8.6, FLOOR - 0.35, -4.0), (8.6, FLOOR + 0.05, 7.0),
                 sub(abs_(sub(Y, FLOOR - 0.125)), 0.125), colour, response, author)


def home(author):
    begin("home")
    beings, mats, fields = [], [], []
    def put(being, m):
        beings.append(being); mats.append(m)
    put(*scene_far("garden", "The River Garden", "dawn beyond the arches: a river out of the light, trees on either side",
                   dawn_garden(), author))
    put(*place("loggia", "The Loggia", "the wall Zach's painting hangs on, and the arches that open on the garden",
               (0, 0, 0), *ROOM, loggia_sdf(), stone_colour(), loggia_answer(), author))
    put(*ground_of("floor", "The Polished Floor", "cream and green stone that gives the morning back", floor_colour(), floor_answer(), author))
    put(*picture_frame("frame", "The Painting's Frame", "gilded moulding round the painting", author, rgb(0.98, 0.79, 0.45)))
    top = -0.30
    put(*place("plinth", "The Plinth", "where a work stands between the Person and the morning", (PLINTH[0], 0.5 * (top + FLOOR), PLINTH[1]),
               (-0.47, -0.60, -0.47), (0.47, 0.60, 0.47), plinth_sdf(top),
               add(rgb(0.84, 0.79, 0.72), mul(fbm(mul(X, 2.0), mul(Y, 2.0), mul(Z, 2.0), 3), rgb(0.10, 0.09, 0.08))),
               answer(rgb(0.98, 0.89, 0.84), rgb(0.46, 0.38, 0.37), rgb(0.95, 0.68, 0.42), (0.62, 0.25, -0.62)), author))
    fields.append(daylight("daylight", "Daylight", "what surrounds everything here, and the leaf-light that moves on the wall",
                           home_daylight(), author))
    fields.append(lamp("key", "The Room's Light", "from over the Person's left shoulder, so a work shows its form", (-6.0, 7.5, 6.0), (1.0, 0.95, 0.90), 0.95, author, 0.6))
    fields.append(lamp("rim", "The Morning on Its Edge", "the sun behind the work, drawing its outline", (7.5, 3.4, -7.0), (1.0, 0.66, 0.34), 1.6, author, 0.8))
    fields.append(halo("sunrise", "The Sunrise", "the light at the head of the river", (SUN[0] * 62.0, EYE[1] + SUN[1] * 62.0, EYE[2] - 62.0), 6.5, (0.85, 0.55, 0.24), author))
    return dict(objects=beings, materials=mats, spatialFields=fields)


def home_daylight():
    """The garden shimmers, the room breathes, and the shadow of leaves moves across the plaster."""
    drift = lambda k, rate, reach_: wave(T, rate, k, reach_)
    # beyond the arches: only the river and the light on it move
    down = clamp(mul(sub(EYE[1], Y), 0.14))
    glint = noise(mul(X, 1.1), add(mul(Y, 4.5), mul(T, 0.5)), mul(T, 0.55))
    outside = mul(add(1.0, mul(down, 0.16, glint)), WHITE)
    # the work's own air, so its colour stays its own
    work = max_(max_(sub(abs_(sub(X, PLINTH[0])), 1.62), sub(abs_(sub(Y, 1.45)), 1.55)), sub(abs_(Z), 1.62))
    sway_x, sway_y = drift(0.0, 0.55, 0.10), drift(1.3, 0.38, 0.06)
    slant = add(X, mul(0.55, Y))
    beam = mul(ease(slant, -4.6, -4.1), sub(1.0, ease(slant, -1.3, -0.7)))
    leaves = add(noise(mul(2.2, add(X, sway_x)), mul(2.2, add(Y, sway_y)), 4.0),
                 mul(0.8, noise(mul(5.3, add(X, mul(1.6, sway_x))), mul(5.3, add(Y, mul(1.5, sway_y))), 9.0)))
    bars = mul(ease(abs_(mod_centre(slant, 0.86)), 0.02, 0.075), ease(abs_(mod_centre(add(Y, 0.3), 1.02)), 0.02, 0.075))
    dapple = mul(beam, bars, ease(leaves, -0.42, 0.18), rgb(0.66, 0.47, 0.27))
    around = clamp(mul(work, 8.0))
    return beyond(-20.0, outside, mix(rgb(1.30, 1.15, 1.35), add(WHITE, dapple), around))


# ---------------------------------------------------------------- the Shape Garden: full morning
G_SUN = (0.42, 0.80)                        # which way the garden's sun stands: tangents right and up


def bank_of_cloud(a, b, seed, octaves=4):
    return fbm(a, b, seed, octaves, 0.52)


def morning_sky():
    """High lapis blue, brightening to the sea, with one great range of cloud lit from the right."""
    h = v("b")
    sky = ramp(h, (0.0, rgb(0.93, 0.93, 0.86)), (0.07, rgb(0.66, 0.83, 0.93)), (0.24, rgb(0.27, 0.56, 0.84)), (0.50, rgb(0.085, 0.27, 0.60)))
    ca, cb = mul(v("a"), 4.6), mul(h, 8.6)
    # towers that thin out as they climb, and a flat base above the sea
    body = lambda da, db: add(bank_of_cloud(add(ca, da), add(cb, db), 3.4), sub(0.24, mul(1.15, h)), mul(-0.9, sub(1.0, ease(h, 0.03, 0.10))),
                              mul(0.32, abs_(v("a"))))
    def lit(d):
        shade = clamp(add(0.62, mul(1.9, sub(d, body(0.20, 0.26)))))
        puff = mix(rgb(0.56, 0.64, 0.78), rgb(1.06, 1.01, 0.94), shade)
        return mix(sky, puff, ease(d, 0.02, 0.26))
    return add(held(body(0.0, 0.0), lit), mul(decay(add(sq(sub(v("a"), 0.75)), sq(sub(h, 0.45))), 5.0), rgb(0.30, 0.25, 0.14)))


def morning_garden():
    ground = poly((-1.0, {"b": 1}))
    peaks = add(0.028, mul(0.115, decay(sq(sub(v("a"), 0.34)), 7.0)), mul(0.075, decay(sq(add(v("a"), 0.52)), 16.0)),
                mul(0.042, noise(mul(v("a"), 9.0), 1.7, 0.5)), mul(0.020, noise(mul(v("a"), 27.0), 4.7, 0.5)), mul(0.008, noise(mul(v("a"), 80.0), 2.0, 1.5)))
    slope = noise(add(mul(v("a"), 26.0), mul(v("b"), 30.0)), mul(v("b"), 16.0), 2.0)
    snow = ease(add(v("b"), mul(0.030, slope)), 0.066, 0.082)
    rock = mix(rgb(0.40, 0.52, 0.70), rgb(0.60, 0.70, 0.84), clamp(add(0.5, mul(1.3, slope))))
    peak = mix(mix(rock, mix(rgb(0.70, 0.79, 0.92), rgb(1.05, 1.02, 0.98), clamp(add(0.55, mul(2.0, slope)))), snow), rgb(0.80, 0.88, 0.93), mul(0.75, sub(1.0, ease(v("b"), 0.0, 0.075))))
    hills = add(0.014, mul(0.050, abs_(v("a"))), mul(0.010, noise(mul(v("a"), 16.0), 6.0, 1.0)))
    leafy = fbm(mul(v("a"), 70.0), mul(v("b"), 90.0), 3.0, 2)
    hill = mix(rgb(0.42, 0.56, 0.47), rgb(0.24, 0.42, 0.27), clamp(add(0.45, mul(1.2, leafy), mul(0.6, abs_(v("a"))))))
    # the bay
    g = add(ground, 0.0015)
    waves = noise(mul(v("a"), 34.0), mul(26.0, ln_("g")), 3.0)
    bay = let("g", g, add(mix(rgb(0.60, 0.80, 0.86), rgb(0.075, 0.42, 0.52), ease(ground, 0.0, 0.05)), mul(clamp(sub(waves, 0.30)), 1.6, rgb(0.9, 0.95, 0.9)),
              mul(waves, 0.05, WHITE)))
    out = [cypress(*at) for at in ((214, 0.060, 5.6, 1.1), (300, 0.046, 6.0, 4.0), (1075, 0.058, 5.4, 2.2), (1150, 0.066, 6.2, 6.1), (1238, 0.050, 5.6, 3.4),
                                   (520, 0.030, 5.0, 7.0), (762, 0.030, 5.3, 8.1), (990, 0.040, 5.5, 9.4), (372, 0.036, 5.2, 5.5))]
    out += [where(sub(max_(peaks, hills), v("b")), morning_sky()), where(sub(hills, v("b")), peak), where(ground, hill), bay]
    return out


def cypress(px, foot, tall, seed):
    """A cypress: a slim dark flame, its right side in the sun."""
    at, h = view_a(px), tall * foot
    u, w = poly((1.0 / h, {"a": 1}), (-at / h, {})), poly((1.0 / h, {"b": 1}), (foot / h, {}))
    tuft = lambda gain, f, k=0.0: mul(gain, noise(mul(u, f), mul(w, 0.55 * f), seed + k))
    girth = mul(0.105, sqrt_(max_(mul(clamp(w), sub(1.0, clamp(w))), 0.0)), sub(1.9, mul(0.9, w)))
    flame = add(sub(abs_(u), girth), tuft(0.022, 26.0), tuft(0.016, 60.0, 3.0), mul(20.0, max_(max_(sub(0.0, w), sub(w, 0.985)), 0.0)))
    lit = clamp(add(0.40, mul(6.0, u), tuft(0.9, 40.0, 6.0)))
    return where(flame, mix(rgb(0.055, 0.15, 0.115), rgb(0.33, 0.45, 0.20), lit))


RING, RING_Z, RISE = 8.5, -1.5, 5.0          # the colonnade: its radius, its centre, the height of a column
PILLARS = 20


def colonnade_sdf():
    """A round temple with no roof but the sky. Written about the ring's own centre, y from the floor."""
    yy = Y
    r = hyp(X, Z)
    def one():
        d = hyp(sub(v("a"), RING), v("b"))
        shaft = max_(mul(0.96, sub(d, sub(0.345, mul(0.014, yy)))), max_(sub(yy, RISE - 0.40), sub(0.45, yy)))
        base = sub(max_(sub(d, 0.42), sub(abs_(sub(yy, 0.56)), 0.07)), 0.03)
        bell = max_(mul(0.86, sub(d, add(0.285, mul(0.17, ease(yy, RISE - 0.45, RISE - 0.12))))), sub(abs_(sub(yy, RISE - 0.28)), 0.19))
        abacus = sub(max_(max_(abs_(sub(v("a"), RING)), abs_(v("b"))), 0.0), 0.47)
        abacus = sub(max_(abacus, sub(abs_(sub(yy, RISE - 0.045)), 0.03)), 0.02)
        return min_(min_(shaft, base), min_(bell, abacus))
    pillars = deep.bays(PILLARS, 180.0 / PILLARS, one())
    off = abs_(sub(r, RING))
    beam = sub(max_(sub(off, 0.36), sub(abs_(sub(yy, RISE + 0.36)), 0.35)), 0.01)
    lip = sub(max_(sub(off, 0.56), sub(abs_(sub(yy, RISE + 0.82)), 0.075)), 0.03)
    band = sub(max_(sub(off, 0.42), sub(abs_(sub(yy, RISE + 0.34)), 0.022)), 0.012)
    step = sub(max_(sub(off, 0.62), sub(yy, 0.20)), 0.02)
    step2 = sub(max_(sub(off, 0.48), sub(yy, 0.40)), 0.02)
    body = min_(min_(min_(pillars, beam), min_(lip, band)), min_(step, step2))
    # open toward the Person: nothing stands nearer than the middle of the garden
    return max_(body, sub(Z, 3.4))


def marble(warm=0.0):
    cloud = fbm(mul(X, 0.8), mul(Y, 0.8), mul(Z, 0.8), 3)
    line = clamp(sub(1.0, mul(11.0, abs_(add(noise(mul(X, 0.7), mul(Y, 0.55), mul(Z, 0.7)), mul(0.45, cloud))))))
    return add(rgb(0.90 + warm, 0.885, 0.86 - warm), mul(cloud, rgb(0.05, 0.05, 0.05)), mul(line, rgb(-0.17, -0.155, -0.12)))


def colonnade_colour():
    r = hyp(X, Z)
    gold = max_(sub(abs_(sub(Y, RISE + 0.34)), 0.033), sub(0.40, abs_(sub(r, RING))))
    collar = max_(sub(abs_(sub(Y, RISE - 0.47)), 0.035), sub(0.0, 1.0))
    return pieces(where(min_(gold, collar), rgb(1.05, 0.80, 0.36)), marble(0.01))


def open_air(sun=(0.98, 0.86, 0.66), sky=(0.46, 0.56, 0.70), ground=(0.44, 0.42, 0.38)):
    """Full morning: blue from above, warmth off the paving, and the sun from the right."""
    return answer(rgb(*sky), rgb(*ground), rgb(*sun), (0.62, 0.62, 0.42))


def paving():
    """The floor as one great flower: petals of stone about the place where a solid is made."""
    r = v("r")
    def petals(count, body, turn=0.0):
        return deep.bays(count, turn, body, xv="fx", zv="fz")
    cream, green, rose, gold = rgb(0.86, 0.82, 0.74), rgb(0.23, 0.43, 0.38), rgb(0.74, 0.47, 0.42), rgb(0.95, 0.72, 0.32)
    veins = mul(clamp(sub(1.0, mul(8.0, abs_(add(noise(mul(X, 1.1), 0.0, mul(Z, 1.1)), mul(0.45, noise(mul(X, 3.6), 2.0, mul(Z, 3.6)))))))), rgb(-0.10, -0.09, -0.07))
    # a petal: where two circles overlap, reaching from lo to hi
    def petal(lo, hi, wide):
        mid, half = 0.5 * (lo + hi), 0.5 * (hi - lo)
        k = (half * half - wide * wide) / (2.0 * wide)
        return sub(hyp(sub(v("a"), mid), add(abs_(v("b")), k)), k + wide)
    def laid(base, d, inside):
        return held(d, lambda e: mix(mix(base, inside, clamp(mul(e, -45.0))), gold, clamp(sub(1.0, mul(55.0, abs_(sub(abs_(e), 0.022)))))))
    inner = petals(16, laid(cream, petal(0.62, 2.45, 0.235), rose))
    middle = petals(24, laid(cream, petal(2.95, 5.7, 0.36), green))
    outer = petals(32, laid(green, petal(6.05, 8.0, 0.40), cream))
    field = mix(mix(inner, middle, clamp(mul(sub(r, 2.70), 60.0))), outer, clamp(mul(sub(r, 5.87), 60.0)))
    far = mix(cream, rgb(0.62, 0.66, 0.62), clamp(mul(sub(abs_(mod_centre(mul(0.7071, add(X, Z)), 1.4)), 0.35), 40.0)))
    field = mix(field, far, clamp(mul(sub(r, 8.15), 60.0)))
    rings = max_(max_(clamp(sub(1.0, mul(45.0, abs_(sub(r, 2.70))))), clamp(sub(1.0, mul(35.0, abs_(sub(r, 5.87)))))), clamp(sub(1.0, mul(35.0, abs_(sub(r, 8.15))))))
    boss = mix(gold, field, clamp(mul(sub(r, 0.50), 60.0)))
    return let("fx", X, let("fz", sub(Z, 1.0), let("r", hyp(v("fx"), v("fz")), add(mix(boss, gold, rings), veins))))


def paving_answer():
    """Sun between the shadows of the columns, and the sky lying in the polish."""
    # walk from the paving toward the sun until the ring of columns; is there one in the way?
    sx, sz = 0.80, -0.60
    px, pz = v("gx"), v("gz")
    dot = add(mul(sx, px), mul(sz, pz))
    out_ = sub(sqrt_(max_(add(sq(dot), RING * RING, mul(-1.0, sq(px)), mul(-1.0, sq(pz))), 0.0)), dot)
    qx, qz = add(px, mul(sx, v("t0"))), add(pz, mul(sz, v("t0")))
    high = mul(0.55, v("t0"))
    soft = add(0.035, mul(0.010, v("t0")))
    slim = deep.bays(PILLARS, 180.0 / PILLARS, div(sub(0.36, abs_(v("b"))), v("soft")), xv="qx", zv="qz")
    column = mul(clamp(add(0.5, slim)), sub(1.0, ease(high, RISE, RISE + 0.1)))
    beam = sub(1.0, ease(abs_(sub(high, RISE + 0.45)), 0.35, 0.62))
    shadow = let("gx", X, let("gz", sub(Z, RING_Z), let("t0", out_, let("qx", qx, let("qz", qz, let("soft", soft, max_(column, beam)))))))
    inside = clamp(mul(sub(RING, hyp(X, sub(Z, RING_Z))), 4.0))
    r = mirrored_eye()
    seen = let("ry", component(r, "y"), ramp(v("ry"), (0.0, rgb(0.95, 0.95, 0.88)), (0.30, rgb(0.52, 0.73, 0.90)), (0.70, rgb(0.20, 0.42, 0.72))))
    gloss = add(0.05, mul(0.50, grazing(4.0)))
    lit = had(v("surfaceColor"), add(rgb(0.40, 0.48, 0.60), mul(sub(1.0, mul(shadow, inside)), rgb(0.60, 0.50, 0.36))))
    return had(v("environmentRadiance"), add(mul(sub(1.0, gloss), lit), mul(gloss, seen)))


FOUNT = (0.75, -6.6)


def fountain_sdf():
    """Three basins, and water going down from one to the next. y from the floor."""
    yy, r = Y, hyp(X, Z)
    def bowl(at, wide, deep_):
        # the shell between two spheres' caps, cut flat at the lip
        big = (wide * wide + deep_ * deep_) / (2.0 * deep_)
        ball = sub(hyp(r, sub(yy, at + big)), big)
        return max_(max_(ball, sub(0.0, add(ball, 0.07))), sub(yy, at + deep_))
    pool = sub(max_(sub(abs_(sub(r, 2.05)), 0.09), sub(yy, 0.55)), 0.03)
    lip = sub(hyp(sub(r, 2.05), sub(yy, 0.60)), 0.085)
    stem = sub(r, add(0.13, mul(0.06, wave(yy, 5.2, 0.4)), mul(0.20, decay(max_(yy, 0.0), 2.6))))
    stem = mul(0.8, max_(stem, sub(yy, 2.55)))
    stone_ = min_(min_(min_(pool, lip), stem), mul(0.8, min_(bowl(1.10, 1.16, 0.30), bowl(2.05, 0.64, 0.22))))
    veil = lambda lip_r, lo, hi, out: sub(max_(abs_(sub(r, add(lip_r, mul(out, sqrt_(clamp(mul(sub(hi, yy), 1.0 / (hi - lo)))))))), max_(sub(yy, hi), sub(lo, yy))), 0.016)
    level = max_(sub(r, 1.98), sub(abs_(sub(yy, 0.44)), 0.02))
    jet = max_(sub(r, add(0.012, mul(0.052, sub(3.25, yy)))), max_(sub(yy, 3.25), sub(2.2, yy)))
    water = min_(min_(veil(1.18, 0.44, 1.41, 0.30), veil(0.66, 1.30, 2.28, 0.22)), min_(level, jet))
    return min_(stone_, mul(0.6, water))


def fountain_colour():
    yy, r = Y, hyp(X, Z)
    falling = add(0.72, mul(0.34, noise(mul(9.0, X), mul(1.2, yy), mul(9.0, Z))))
    water = min_(min_(max_(sub(abs_(sub(r, 1.36)), 0.165), sub(abs_(sub(yy, 0.91)), 0.47)), max_(sub(abs_(sub(r, 0.80)), 0.13), sub(abs_(sub(yy, 1.86)), 0.40))),
                 min_(max_(sub(r, 1.95), sub(abs_(sub(yy, 0.44)), 0.05)), max_(sub(r, 0.12), sub(2.56, yy))))
    return pieces(where(water, mul(falling, rgb(0.86, 1.03, 1.10))), marble(0.0))


def garden(author):
    begin("garden")
    beings, mats, fields = [], [], []
    def put(being, m):
        beings.append(being); mats.append(m)
    put(*scene_far("bay", "The Bay and the Mountains", "full morning beyond the garden: cloud, snow, water", morning_garden(), author))
    put(*place("colonnade", "The Round Colonnade", "a ring of marble open to the sky, about the place where solids are made",
               (0.0, 0.0, RING_Z), (-RING - 0.7, -0.05, -RING - 0.7), (RING + 0.7, 6.1, 3.5), colonnade_sdf(), colonnade_colour(), open_air(), author))
    put(*place("paving", "The Great Flower", "petals of stone laid over the garden's floor, a finger's breadth above it",
               (0, 0, 0), (-12.0, -0.10, -12.0), (12.0, 0.03, 12.0), sub(abs_(add(Y, 0.02)), 0.026), paving(), paving_answer(), author))
    put(*place("fountain", "The Fountain", "living water at the far side of the ring", (FOUNT[0], 0.0, FOUNT[1]),
               (-2.25, -0.05, -2.25), (2.25, 3.4, 2.25), fountain_sdf(), fountain_colour(), open_air(), author))
    far = lambda: mul(add(1.0, mul(clamp(mul(sub(EYE[1], Y), 0.5)), 0.22, noise(mul(X, 0.9), add(mul(Y, 5.0), mul(T, 0.4)), mul(T, 0.6)))), WHITE)
    fall = max_(sub(hyp(sub(X, FOUNT[0]), sub(Z, FOUNT[1])), 1.9), sub(Y, 3.3))
    near = mix(WHITE, mul(add(1.05, mul(0.30, noise(mul(7.0, X), add(mul(2.4, Y), mul(T, 3.2)), mul(7.0, Z)))), WHITE), clamp(mul(fall, -6.0)))
    fields.append(daylight("daylight", "Morning", "what surrounds everything here; the water carries it", beyond(-20.0, far(), near), author))
    fields.append(lamp("sun", "The Morning Sun", "from high on the right, so a solid shows its form", (9.0, 9.5, 9.0), (1.0, 0.93, 0.80), 0.85, author, 0.5))
    fields.append(lamp("sky", "The Open Sky", "blue in the shadows", (-9.0, 5.0, 3.0), (0.62, 0.78, 1.0), 0.62, author, 0.1))
    fields.append(halo("spray", "The Spray", "fine water hanging over the fountain", (FOUNT[0], 1.9, FOUNT[1]), (1.9, 2.0, 1.9), (0.34, 0.42, 0.46), author))
    return dict(objects=beings, materials=mats, spatialFields=fields)


# ---------------------------------------------------------------- the Tide Studio: night on the water
MOON = (view_a(1140), view_b(150))
MOON_R = 0.050


def night_sky():
    h = v("b")
    sky = ramp(h, (0.0, rgb(0.20, 0.33, 0.44)), (0.06, rgb(0.105, 0.200, 0.335)), (0.22, rgb(0.040, 0.085, 0.200)), (0.45, rgb(0.016, 0.030, 0.095)))
    # the band of the galaxy, from the sea on the left up across the moon's own quarter
    along, across = add(mul(0.80, v("a")), mul(0.60, h)), sub(mul(0.80, h), add(mul(0.60, v("a")), 0.40))
    dust = fbm(mul(along, 7.0), mul(across, 13.0), 6.1, 4)
    band = mul(decay(sq(across), 26.0), clamp(add(0.55, mul(1.5, dust))))
    galaxy = add(mul(band, rgb(0.30, 0.30, 0.46)), mul(sq(band), rgb(0.26, 0.17, 0.20)))
    def star(cells, thin, gain, seed):
        cell = held(vec3(mul(v("a"), cells), mul(h, cells), seed), lambda q: q)
        ca, cb = mod_centre(mul(v("a"), cells), 1.0), mod_centre(mul(h, cells), 1.0)
        pick = noise(add(mul(sub(mul(v("a"), cells), ca), 0.73), 0.31), add(mul(sub(mul(h, cells), cb), 0.79), 0.17), seed)
        ox, oy = mul(0.30, wave(pick, 91.0)), mul(0.30, wave(pick, 57.0, 1.0))
        return held(add(sq(sub(ca, ox)), sq(sub(cb, oy))), lambda q: mul(gain, clamp(mul(sub(pick, thin), 5.0)), decay(q, 190.0)))
    starlight = add(mul(star(34.0, 0.10, 1.25, 2.3), rgb(0.95, 0.97, 1.0)), mul(star(75.0, 0.06, 0.85, 7.9), rgb(0.86, 0.90, 1.0)),
                    mul(star(17.0, 0.22, 2.4, 11.0), rgb(1.0, 0.92, 0.80)))
    starlight = mul(ease(h, 0.015, 0.14), starlight)
    cloud = fbm(mul(v("a"), 3.4), mul(h, 15.0), 9.2, 3)
    veil = mul(ease(cloud, 0.10, 0.52), ease(h, 0.01, 0.07), sub(1.0, ease(h, 0.20, 0.36)))
    def moon(q):
        near = div(0.012, add(0.012, q))
        maria = add(noise(mul(sub(v("a"), MOON[0]), 34.0), mul(sub(h, MOON[1]), 34.0), 1.0), mul(0.5, noise(mul(sub(v("a"), MOON[0]), 90.0), mul(sub(h, MOON[1]), 90.0), 5.0)))
        disc = clamp(mul(sub(MOON_R * MOON_R, q), 5200.0))
        face = add(rgb(1.02, 0.99, 0.90), mul(clamp(maria), rgb(-0.34, -0.30, -0.20)))
        glow = add(mul(decay(q, 11.0), rgb(0.115, 0.155, 0.215)), mul(sq(near), rgb(0.34, 0.38, 0.42)))
        silver = mul(veil, add(rgb(0.050, 0.075, 0.115), mul(decay(q, 6.0), rgb(0.42, 0.48, 0.55))))
        behind = add(mul(sub(1.0, mul(0.85, veil)), sub(1.0, mul(0.8, sq(near))), add(galaxy, starlight)), sky, glow, silver)
        return mix(behind, face, disc)
    return held(add(sq(sub(v("a"), MOON[0])), sq(sub(h, MOON[1]))), moon)


def night_sea():
    ground = poly((-1.0, {"b": 1}))
    head = add(sub(0.046, mul(0.38, abs_(add(v("a"), 0.62)))), mul(0.010, noise(mul(v("a"), 22.0), 2.0, 0.5)), mul(0.004, noise(mul(v("a"), 70.0), 5.0, 0.5)))
    isle = add(sub(0.020, mul(0.20, abs_(sub(v("a"), 0.24)))), mul(0.006, noise(mul(v("a"), 34.0), 8.0, 0.5)))
    land = max_(head, isle)
    # a lighthouse on the headland, with its lamp lit
    lx, ly = -0.565, 0.026
    tower = max_(sub(abs_(sub(v("a"), lx)), sub(0.0060, mul(0.05, sub(v("b"), ly)))), max_(sub(v("b"), ly + 0.052), sub(ly - 0.02, v("b"))))
    beacon = held(add(sq(sub(v("a"), lx)), sq(sub(v("b"), ly + 0.058))), lambda q: add(mul(div(0.00010, add(0.00010, q)), rgb(1.5, 1.05, 0.50)), mul(decay(q, 130.0), rgb(0.20, 0.13, 0.05))))
    g = add(ground, 0.0012)
    swell = add(noise(mul(div(v("a"), g), 0.55), mul(11.0, ln_("g")), 2.0), mul(0.6, noise(mul(div(v("a"), g), 1.7), mul(24.0, ln_("g")), 6.0)))
    path = decay(sq(div(sub(v("a"), MOON[0]), add(0.036, mul(0.42, ground)))), 1.0)
    glint = ease(noise(mul(v("a"), 46.0), mul(34.0, ln_("g")), 1.0), -0.15, 0.55)
    sea = let("g", g, add(ramp(ground, (0.0, rgb(0.120, 0.215, 0.300)), (0.05, rgb(0.040, 0.105, 0.180)), (0.40, rgb(0.012, 0.035, 0.080))),
                          mul(clamp(swell), rgb(0.045, 0.085, 0.115)), mul(path, add(0.18, mul(1.0, glint)), rgb(0.92, 0.90, 0.74)),
                          mul(decay(sq(div(sub(v("a"), lx), add(0.010, mul(0.20, ground)))), 1.0), clamp(glint), decay(ground, 9.0), rgb(0.42, 0.27, 0.10))))
    shore = add(rgb(0.030, 0.060, 0.095), mul(clamp(mul(sub(v("b"), 0.0), 12.0)), rgb(0.010, 0.022, 0.034)))
    return [where(tower, add(rgb(0.36, 0.42, 0.50), beacon)), where(max_(sub(0.0, v("b")), sub(land, v("b"))), add(night_sky(), beacon)), where(sub(0.0, v("b")), add(shore, beacon)), sea]


STELE = (-2.0757, 0.975)


def terrace_sdf():
    """A slab of dark stone for the tide to hang on, two columns, and a low rail over the water."""
    near = sub(Z, WALL)
    slab = sub(max_(box2(sub(X, STELE[0]), sub(Y, 1.10), 2.56, 2.62), sub(abs_(add(near, 0.16)), 0.14)), 0.02)
    cap = sub(max_(box2(sub(X, STELE[0]), sub(Y, 3.80), 2.74, 0.055), sub(abs_(add(near, 0.12)), 0.26)), 0.025)
    rim = sub(hyp(box2(sub(X, STELE[0]), sub(Y, STELE[1]), 2.38, 2.34), near), 0.022)
    def column(cx):
        d = hyp(sub(X, cx), add(near, 0.45))
        shaft = max_(sub(d, sub(0.215, mul(0.012, sub(Y, FLOOR)))), sub(FLOOR + 0.2, Y))
        foot = sub(max_(sub(d, 0.29), sub(Y, FLOOR + 0.16)), 0.025)
        ring = sub(hyp(sub(d, 0.225), sub(Y, FLOOR + 0.235)), 0.040)
        return min_(shaft, min_(foot, ring))
    rail_z = add(near, 0.45)
    rail = sub(max_(sub(abs_(sub(Y, -0.52)), 0.045), sub(abs_(rail_z), 0.13)), 0.02)
    kerb = sub(max_(sub(abs_(sub(Y, -1.36)), 0.05), sub(abs_(rail_z), 0.12)), 0.02)
    waist = add(0.040, mul(0.050, sq(wave(sub(Y, -1.31), math.pi / 0.74))), mul(0.030, wave(sub(Y, -1.31), 2.0 * math.pi / 0.74)))
    baluster = max_(mul(0.75, sub(hyp(mod_centre(X, 0.31), rail_z), waist)), sub(abs_(sub(Y, -0.94)), 0.40))
    posts = max_(min_(min_(rail, kerb), baluster), sub(0.62, X))
    solid = min_(min_(slab, cap), min_(rim, posts))
    return min_(solid, min_(column(0.92), column(5.75)))


LANTERN = (4.55, -0.30, WALL - 0.45)


def terrace_colour():
    near = sub(Z, WALL)
    cloud = fbm(mul(X, 1.0), mul(Y, 1.0), mul(Z, 1.0), 3)
    vein = clamp(sub(1.0, mul(12.0, abs_(add(noise(mul(X, 0.8), mul(Y, 0.9), mul(Z, 0.8)), mul(0.4, cloud))))))
    lapis = add(rgb(0.115, 0.185, 0.330), mul(cloud, rgb(0.06, 0.09, 0.14)), mul(sq(vein), rgb(0.42, 0.33, 0.16)))
    pale = add(rgb(0.62, 0.68, 0.76), mul(cloud, 0.10, WHITE), mul(vein, rgb(-0.12, -0.11, -0.10)))
    gilt = rgb(1.55, 1.18, 0.62)
    i = box2(sub(X, STELE[0]), sub(Y, STELE[1]), 2.38, 2.34)
    return pieces(where(max_(sub(abs_(i), 0.030), sub(-0.04, near)), gilt),
                  where(max_(box2(sub(X, STELE[0]), sub(Y, 1.10), 2.60, 2.66), sub(abs_(add(near, 0.16)), 0.17)), lapis), pale)


def lantern_glow():
    """How much of the lantern reaches a place: a warm pool, small and close."""
    d2 = add(sq(sub(X, LANTERN[0])), sq(sub(Y, LANTERN[1])), sq(sub(Z, LANTERN[2] + 0.25)))
    return div(0.55, add(0.35, d2))


def moonlit():
    """Silver from the moon beyond the rail, the night's own blue, and the lantern."""
    moon = clamp(dot_(v("n"), unit(vec3(0.62, 0.42, -0.72))))
    toward = unit(sub(vec3(*LANTERN), vec3(X, Y, Z)))
    warm = mul(lantern_glow(), add(0.45, mul(0.55, clamp(dot_(v("n"), toward)))))
    return had(had(v("surfaceColor"), v("environmentRadiance")), add(
        mix(rgb(0.30, 0.36, 0.52), rgb(0.42, 0.54, 0.78), add(0.5, mul(0.5, NY))), mul(moon, rgb(0.85, 0.95, 1.05)),
        mul(grazing(3.0), 0.30, rgb(0.5, 0.7, 1.0)), mul(warm, rgb(1.5, 0.82, 0.32))))


def wet_floor_colour():
    size = 1.15
    c1, c2 = mod_centre(X, size), mod_centre(Z, size)
    edge = min_(sub(0.5 * size, abs_(c1)), sub(0.5 * size, abs_(c2)))
    cloud = fbm(mul(X, 0.8), 0.0, mul(Z, 0.8), 3)
    return mix(rgb(0.10, 0.14, 0.20), add(rgb(0.26, 0.33, 0.43), mul(cloud, rgb(0.08, 0.09, 0.10))), clamp(mul(sub(edge, 0.012), 90.0)))


def wet_floor_answer():
    """Rain has just gone. The floor holds the moon, the lantern and the dark stone."""
    r = mirrored_eye()
    rip = mul(0.05, fbm(mul(X, 2.2), 1.0, mul(Z, 2.2), 2))
    reach = div(sub(Z, WALL), max_(sub(0.0, v("rz")), 0.05))
    mx = add(X, mul(v("rx"), v("reach")))
    height = div(v("ry"), max_(sub(0.0, v("rz")), 0.05))
    slant = div(v("rx"), max_(sub(0.0, v("rz")), 0.05))
    moon = decay(sq(sub(slant, add(MOON[0], rip))), 90.0)
    sky = add(ramp(height, (0.0, rgb(0.20, 0.30, 0.40)), (0.15, rgb(0.08, 0.15, 0.27)), (0.45, rgb(0.03, 0.055, 0.14))), mul(moon, rgb(0.80, 0.84, 0.80)))
    dark = rgb(0.045, 0.075, 0.130)
    seen = mix(dark, sky, ease(add(v("mx"), rip), 0.48, 0.56))
    near = lantern_glow()
    lit = had(v("surfaceColor"), add(rgb(0.30, 0.38, 0.55), mul(near, rgb(1.6, 0.88, 0.34))))
    gloss = add(0.22, mul(0.66, grazing(2.5)))
    body = add(mul(sub(1.0, gloss), lit), mul(gloss, seen), mul(gloss, decay(sq(sub(v("mx"), add(LANTERN[0], mul(4.0, rip)))), 5.0), rgb(0.55, 0.30, 0.10)))
    return had(v("environmentRadiance"), let("rx", component(r, "x"), let("ry", component(r, "y"), let("rz", component(r, "z"),
               let("reach", reach, let("mx", mx, body))))))


def lantern_sdf():
    """A six-sided lantern: bronze posts, a cap and a ring, and the flame's own light in the middle."""
    r = hyp(X, Z)
    side = max_(abs_(X), add(mul(0.5, abs_(X)), mul(0.8660, abs_(Z))))
    foot = sub(max_(sub(side, 0.125), sub(abs_(add(Y, 0.225)), 0.018)), 0.006)
    head = max_(sub(side, sub(0.150, mul(0.85, max_(sub(Y, 0.13), 0.0)))), sub(abs_(sub(Y, 0.205)), 0.075))
    post = max_(sub(hyp(sub(abs_(X), 0.103), sub(abs_(Z), 0.0595)), 0.010), sub(abs_(Y), 0.215))
    post = min_(post, max_(sub(hyp(X, sub(abs_(Z), 0.119)), 0.010), sub(abs_(Y), 0.215)))
    ring = sub(hyp(sub(hyp(X, sub(Y, 0.325)), 0.042), Z), 0.008)
    flame = sub(hyp(r, mul(0.55, add(Y, 0.06))), 0.060)
    return mul(0.85, min_(min_(foot, head), min_(min_(post, ring), flame)))


def tide(author):
    begin("tide")
    beings, mats, fields = [], [], []
    def put(being, m):
        beings.append(being); mats.append(m)
    put(*scene_far("night", "The Night Sea", "moon, stars and moving water; a lamp is lit on the headland", night_sea(), author))
    put(*place("terrace", "The Terrace", "dark stone for the tide to hang on, and a rail over the water",
               (0, 0, 0), *ROOM, terrace_sdf(), terrace_colour(), moonlit(), author))
    put(*ground_of("floor", "The Wet Stone", "it holds the moon and the lantern", wet_floor_colour(), wet_floor_answer(), author))
    put(*picture_frame("frame", "The Tide's Frame", "gilded moulding round the window on the tide", author, rgb(1.15, 0.92, 0.55)))
    put(*place("lantern", "The Lantern", "left alight on the rail", (LANTERN[0], LANTERN[1] + 0.06, LANTERN[2]), (-0.18, -0.26, -0.18), (0.18, 0.39, 0.18), lantern_sdf(),
               pieces(where(sub(hyp(hyp(X, Z), mul(0.55, add(Y, 0.06))), 0.066), rgb(3.2, 2.3, 1.0)), rgb(0.42, 0.30, 0.17)),
               had(had(v("surfaceColor"), v("environmentRadiance")), add(rgb(0.62, 0.60, 0.62), mul(0.6, grazing(2.0), WHITE))), author))
    down = clamp(mul(sub(EYE[1], Y), 0.20))
    near_moon = decay(sq(mul(sub(mul(X, 1.0 / FAR), MOON[0]), div(1.0, add(0.05, mul(0.42 / FAR, max_(sub(EYE[1], Y), 0.0)))))), 1.0)
    roll = noise(mul(X, 0.55), add(mul(Y, 2.6), mul(T, 0.55)), mul(T, 0.40))
    glitter = noise(mul(X, 1.5), add(mul(Y, 7.0), mul(T, 1.0)), mul(T, 0.9))
    sky = mul(ease(Y, 4.0, 9.0), 0.16, noise(mul(X, 1.7), mul(Y, 1.7), mul(T, 1.4)))
    far = mul(add(1.0, mul(down, add(mul(0.34, roll), mul(near_moon, 0.85, glitter))), sky), WHITE)
    flicker = add(1.0, mul(0.06, noise(mul(T, 2.6), 0.0, 0.0)), mul(0.04, noise(mul(T, 6.1), 3.0, 0.0)))
    near = mul(add(1.0, mul(sub(flicker, 1.0), clamp(mul(sub(1.6, hyp(sub(X, LANTERN[0]), sub(Y, LANTERN[1]))), 1.5)))), WHITE)
    fields.append(daylight("daylight", "Moonlight", "what surrounds everything here; the sea moves with it", beyond(-20.0, far, near), author))
    fields.append(halo("lamplight", "Lamplight", "the air about the lantern", (LANTERN[0], LANTERN[1] + 0.02, LANTERN[2] + 0.1), 0.62, (1.7, 0.95, 0.36), author))
    return dict(objects=beings, materials=mats, spatialFields=fields)


def picture_frame(handle, called, role, author, metal, broad=0.20, clear_px=224.0, centre=(420.0, 352.0), wood=None):
    front = WALL + 0.16
    clear = clear_px / FOCAL * (EYE[2] - front) - 0.015
    x, y = (centre[0] - 640.0) / FOCAL * (EYE[2] - front), EYE[1] + (360.0 - centre[1]) / FOCAL * (EYE[2] - front)
    reach = clear + broad + 0.16
    return place(handle, called, role, (x, y, WALL + 0.02), (-reach, -reach, -0.20), (reach, reach, 0.20), frame_sdf(clear, broad, 0.15),
                 add(metal, mul(noise(mul(X, 5.0), mul(Y, 5.0), 0.0), rgb(0.08, 0.07, 0.05))), wood or gilded(), author)


# ---------------------------------------------------------------- the Pixel Atelier: afternoon in the studio
def studio_sdf():
    """One quiet wall: a plaster field over a low panelled dado, and the shelf above the work."""
    near = sub(Z, WALL)
    wall = near
    dado = sub(max_(sub(Y, -0.42), sub(near, 0.045)), 0.0)
    rail = sub(max_(sub(abs_(sub(Y, -0.40)), 0.035), sub(near, 0.085)), 0.015)
    px = mod_centre(X, 1.18)
    sunk = max_(box2(px, sub(Y, -0.88), 0.46, 0.27), sub(abs_(sub(near, 0.045)), 0.022))
    skirt = sub(max_(sub(Y, FLOOR + 0.16), sub(near, 0.075)), 0.01)
    crown = sub(max_(sub(abs_(sub(Y, 4.02)), 0.10), sub(near, add(0.10, mul(0.9, max_(sub(Y, 3.96), 0.0))))), 0.01)
    return min_(min_(max_(min_(wall, dado), sub(0.0, sunk)), rail), min_(skirt, crown))


def studio_colour():
    cloud = fbm(mul(X, 0.7), mul(Y, 0.7), 1.0, 3)
    trowel = noise(add(mul(X, 7.0), mul(Y, 3.0)), mul(Y, 9.0), 2.0)
    plaster = add(rgb(0.800, 0.750, 0.690), mul(cloud, rgb(0.075, 0.070, 0.062)), mul(trowel, 0.018, WHITE))
    paint_ = add(rgb(0.350, 0.500, 0.465), mul(cloud, 0.035, WHITE), mul(noise(mul(X, 40.0), mul(Y, 2.0), 3.0), 0.012, WHITE))
    return pieces(where(sub(Y, -0.352), paint_), where(sub(3.90, Y), rgb(0.86, 0.81, 0.73)), plaster)


def window_light(x="X"):
    """The light of one tall arched window, thrown long across the wall, with a tree moving in it."""
    # unshear the patch, then read it as the window it came through
    u, w = sub(add(X, mul(0.42, Y)), 2.35), sub(Y, mul(0.10, X))
    sway = wave(T, 0.42, 0.0, 0.07)
    def seen(u_, w_):
        opening = sub(hyp(u_, max_(sub(w_, 1.55), 0.0)), 1.62)
        bars = mul(ease(abs_(mod_centre(add(u_, 0.405), 0.81)), 0.022, 0.085), ease(abs_(mod_centre(add(w_, 0.12), 0.94)), 0.022, 0.085))
        boughs = add(noise(mul(1.7, add(u_, sway)), mul(1.7, add(w_, mul(0.5, sway))), mul(T, 0.10)),
                     mul(0.75, noise(mul(4.4, add(u_, mul(1.8, sway))), mul(4.4, add(w_, mul(1.1, sway))), add(5.0, mul(T, 0.14)))))
        lace = ease(add(boughs, mul(0.30, sub(w_, 0.4))), -0.60, 0.16)
        return mul(clamp(sub(0.5, mul(6.0, opening))), bars, lace)
    return held(u, lambda a: held(w, lambda b: seen(a, b)))


def studio_answer():
    return answer(rgb(1.00, 0.95, 0.92), rgb(0.70, 0.63, 0.58), rgb(0.12, 0.10, 0.08), (0.75, 0.45, 0.50))


def boards():
    plank = mod_centre(X, 0.34)
    k = sub(X, plank)
    shade = noise(mul(k, 3.7), 0.0, 2.0)
    end = mod_centre(add(Z, mul(5.0, shade)), 3.1)
    grain = noise(add(mul(X, 26.0), mul(k, 9.0)), 0.0, mul(Z, 1.3))
    seam = min_(clamp(mul(sub(0.17, abs_(plank)), 110.0)), clamp(mul(abs_(end), 90.0)))
    return mul(add(0.35, mul(0.65, seam)), add(rgb(0.545, 0.360, 0.215), mul(shade, rgb(0.14, 0.105, 0.075)), mul(grain, rgb(0.07, 0.05, 0.035))))


def boards_answer():
    gloss = add(0.05, mul(0.35, grazing(4.0)))
    return had(v("environmentRadiance"), add(mul(sub(1.0, gloss), had(v("surfaceColor"), rgb(0.72, 0.66, 0.64))), mul(gloss, rgb(0.92, 0.80, 0.66))))


def easel_sdf():
    """An oak easel behind the canvas: two legs, a mast, and the ledge the canvas stands on."""
    def bar(ax, ay, az, bx, by, bz, half):
        ex, ey, ez = bx - ax, by - ay, bz - az
        ll = ex * ex + ey * ey + ez * ez
        qx, qy, qz = sub(v("mx"), ax), sub(Y, ay), sub(Z, az)
        t = clamp(mul(1.0 / ll, add(mul(ex, qx), mul(ey, qy), mul(ez, qz))))
        return held(t, lambda k: sub(max_(max_(abs_(sub(qx, mul(ex, k))), mul(0.75, abs_(sub(qz, mul(ez, k))))), mul(0.7, abs_(sub(qy, mul(ey, k))))), half))
    legs = bar(1.42, FLOOR, WALL + 0.95, 0.20, 3.62, WALL + 0.10, 0.050)
    mast = max_(max_(sub(v("mx"), 0.062), sub(abs_(sub(Z, WALL + 0.08)), 0.035)), max_(sub(Y, 3.86), sub(FLOOR + 0.5, Y)))
    ledge = sub(max_(max_(sub(v("mx"), 2.18), sub(abs_(sub(Y, -1.235)), 0.040)), sub(abs_(sub(Z, WALL + 0.17)), 0.13)), 0.012)
    clip = sub(max_(max_(sub(v("mx"), 0.16), sub(abs_(sub(Y, 3.215)), 0.055)), sub(abs_(sub(Z, WALL + 0.14)), 0.075)), 0.012)
    return let("mx", abs_(X), min_(min_(legs, mast), min_(ledge, clip)))


def oak(light=(0.60, 0.415, 0.245)):
    grain = noise(mul(X, 14.0), mul(Y, 1.8), mul(Z, 14.0))
    return add(rgb(*light), mul(grain, rgb(0.13, 0.095, 0.060)), mul(noise(mul(X, 44.0), mul(Y, 3.0), 1.0), rgb(0.05, 0.036, 0.024)))


def atelier(author):
    begin("atelier")
    beings, mats, fields = [], [], []
    def put(being, m):
        beings.append(being); mats.append(m)
    put(*place("wall", "The Studio Wall", "plaster, a painted dado, and the afternoon crossing them", (0, 0, 0), (-8.6, -2.4, -3.0), (8.6, 5.0, 6.4),
               max_(studio_sdf(), sub(-2.9, Z)), studio_colour(), studio_answer(), author))
    put(*ground_of("floor", "The Studio Floor", "wide oak boards", boards(), boards_answer(), author))
    put(*place("easel", "The Easel", "it holds the canvas where the hand can reach it", (STELE[0] + 0.036, 0.0, 0.0), (-2.30, -1.56, WALL - 0.05), (2.30, 4.0, WALL + 1.25),
               easel_sdf(), oak(), answer(rgb(0.80, 0.74, 0.70), rgb(0.40, 0.34, 0.32), rgb(0.55, 0.42, 0.28), (0.8, 0.5, 0.4)), author))
    put(*picture_frame("frame", "The Canvas Edge", "a slim oak stretcher round the canvas", author, rgb(0.80, 0.60, 0.38), broad=0.075,
                       wood=answer(rgb(0.86, 0.80, 0.74), rgb(0.42, 0.36, 0.32), rgb(0.50, 0.40, 0.28), (0.8, 0.5, 0.4))))
    fall = mul(ease(X, -7.0, 2.5), 0.22)
    fields.append(daylight("daylight", "Afternoon", "the light of one tall window, and the tree outside it",
                           add(rgb(0.98, 0.94, 0.95), mul(fall, rgb(1.0, 0.86, 0.66)), mul(window_light(), rgb(0.58, 0.44, 0.25))), author))
    fields.append(halo("dust", "Gold Dust", "motes where the sun comes in", (view_a(1052) * 7.4, EYE[1] + view_b(300) * 7.4, EYE[2] - 7.4), (0.9, 1.5, 0.5), (0.24, 0.17, 0.09), author))
    return dict(objects=beings, materials=mats, spatialFields=fields)


# ---------------------------------------------------------------- the Ink studio: ink on moving water
INK_PANELS = ((18, 20, 120, 680), (152, 38, 528, 44), (152, 92, 528, 528), (152, 630, 528, 34), (690, 20, 570, 680), (1040, 526, 190, 116))


def ink(author):
    """Marbling: ink laid on water and drawn into rings. The tool's own panels are painted here as
    dark glass over it, so their edges are mathematics at any size and the ink moves behind them."""
    begin("ink")
    sx, sy = add(mul(X, FOCAL / FAR), 640.0), sub(360.0, mul(sub(Y, EYE[1]), FOCAL / FAR))
    qa, qb = mul(X, 2.7 / FAR), mul(Y, 2.7 / FAR)
    drift = mul(T, 0.035)
    w1, w2 = noise(mul(1.25, qa), mul(1.25, qb), drift), noise(add(mul(1.25, qa), 5.2), add(mul(1.25, qb), 1.3), add(drift, 3.1))
    drawn = add(noise(add(qa, mul(1.55, w1)), add(qb, mul(1.55, w2)), mul(T, 0.028)), mul(0.16, noise(mul(6.0, add(qa, mul(0.9, w1))), mul(6.0, qb), 7.0)))
    def marble_(f):
        rings = wave(f, 46.0)
        pool = ramp(f, (-0.62, rgb(0.012, 0.022, 0.085)), (-0.18, rgb(0.030, 0.085, 0.260)), (0.10, rgb(0.045, 0.250, 0.360)), (0.38, rgb(0.240, 0.480, 0.500)), (0.72, rgb(0.66, 0.60, 0.48)))
        return add(mul(pool, add(0.72, mul(0.28, rings))), mul(pow_(clamp(sub(1.0, abs_(wave(f, 23.0, 0.5)))), 14.0), rgb(0.80, 0.56, 0.24)))
    def panel(x, y, w, h):
        return sub(box2(sub(v("sx"), x + 0.5 * w), sub(v("sy"), y + 0.5 * h), 0.5 * w - 9.0, 0.5 * h - 9.0), 9.0)
    edge = panel(*INK_PANELS[0])
    for p in INK_PANELS[1:-1]:
        edge = min_(edge, panel(*p))
    card, easel_ = panel(*INK_PANELS[-1]), panel(152, 92, 528, 528)
    def laid(water):
        glass = add(rgb(0.040, 0.055, 0.092), mul(0.13, water))
        def over(d):
            shadow = sub(1.0, mul(0.55, sub(1.0, ease(d, 0.0, 26.0))))
            body = mix(mul(water, shadow), glass, clamp(sub(0.5, d)))
            return add(body, mul(clamp(sub(1.35, abs_(add(d, 0.6)))), add(0.55, mul(0.45, wave(add(v("sx"), v("sy")), 0.011, 0.6))), rgb(0.78, 0.60, 0.32)))
        return held(edge, over)
    page = held(drawn, lambda f: laid(marble_(f)))
    page = add(page, held(card, lambda d: add(mul(clamp(sub(0.5, d)), rgb(0.022, 0.030, 0.048)), mul(clamp(sub(1.1, abs_(add(d, 0.6)))), rgb(0.30, 0.24, 0.14)))))
    # the canvas's own gilt border: eight points wide, lit from above
    gilt = held(easel_, lambda d: mul(clamp(sub(0.5, d)), add(rgb(0.50, 0.355, 0.150), mul(clamp(sub(1.0, abs_(mul(0.45, add(d, 3.2))))), rgb(0.62, 0.50, 0.28)),
                                                             mul(sub(1.0, ease(v("sy"), 92.0, 620.0)), rgb(0.16, 0.12, 0.06)))))
    inner = clamp(sub(0.5, panel(152, 92, 528, 528)))
    page = add(mul(sub(1.0, inner), page), gilt)
    being, m = distance("ink", "Ink on Water", "marbling that never stops moving, behind the glass of the tool", WHITE, author)
    light = daylight("daylight", "The Ink", "the marbling itself: a light may read the time", let("sx", sx, let("sy", sy, page)), author)
    drop = halo("drop", "A Drop of Gold", "one drop of gold ink on the water", (view_a(684) * 62.0, EYE[1] + view_b(690) * 62.0, EYE[2] - 62.0), 2.2, (1.0, 0.72, 0.30), author)
    return dict(objects=[being], materials=[m], spatialFields=[light, drop])
