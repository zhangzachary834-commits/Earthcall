"""What stands under The Merry Dancers, and how each of it looks: the snow, the ice, the isles, the
house, the lantern, the spruces, the mist.

"Thy word is a lamp unto my feet, and a light unto my path" (Psalm 119:105): a lantern stands by the
footprints. "By the breath of God ice is given, and the broad waters are frozen fast" (Job 37:10).

THE ICE IS A MIRROR WITHOUT ONE. Nothing is drawn twice and nothing looks back. Every being here is
built in |y|, so it stands on its own image, and the ice is a clear sheet between the two. What lies
under it is as bright as ice at that angle would give back (fresnel): a little when one looks down,
nearly all of it at a glance along the surface. A see-through being dims what is behind it by its one
opacity, so the images are brighter by just that much.

LIGHT CARRIES THE NEWS. A Material cannot read the time, and an answer to light can read only what the
lights bring it. So the lights bring it: at the sky and the mountains, `merry.hour` comes on red as the seconds
themselves, `merry.touch` on green, and `merry.answer` on blue as the second of the last touch and a
thousand. On everything nearer they are light: the colour of the dance overhead in slow pools, the
window's gold, the lantern's flicker, and the ring that runs out from a touch.

WHAT AN ANSWER READS. p (and x, y, z) in the being's own frame, n, wo toward the eye,
environmentRadiance and surfaceColor, which need not be a colour (see ice_colour). told() binds
their numbers as er eg eb and s1 s2 s3, outside film(): a power of a vector may read numbers bound
outside it, never vectors.

Claude Code / session session_01XS3MrXotdYBaqrKqtcZUhm / 2026-12-31 and 2027-01-01.
"""
import zone_merry_dancers_mountains as hills
import zone_merry_dancers_sky as sky
from zone_deepening_math import *  # noqa: F401,F403
from zone_deepening_math import X, Y, Z, T, P, WHITE
from zone_merry_dancers_sky import film, lin, PALE

SKY_R, SHORE_R, SNOW, ICE = 3000.0, 957.0, -0.01, -0.05    # where the eye is stopped; how far the near shore goes; how high the snow lies, and the ice
ICE_Z, ICE_HALF = -150.0, (113.0, 160.0)       # the middle of the lake, and how far it goes each way
OPACITY = 0.30
LAKE = (105.0, 150.0)
ISLES = ((-15.0, -23.5, 6.0), (20.5, -31.0, 6.6), (13.5, -61.0, 8.5))                    # x, z, radius
STONES = (((4.6, 1.2, 1.15, 0.85), (3.4, 3.1, 0.62, 0.55), (-3.9, 3.0, 0.8, 0.5)),       # x, z, radius, height, about each isle
          ((-5.0, 2.0, 1.3, 1.0), (-3.6, 3.9, 0.7, 0.5), (4.4, 2.6, 0.9, 0.7)),
          ((-6.2, 3.4, 1.0, 0.7), (5.4, 4.6, 0.8, 0.5), (6.8, 1.0, 1.2, 0.9)))
HOUSE, LIFT = (13.5, -61.5), 0.60              # LIFT: two logs, by which the house stands clear of the snow
WINDOWS, SILL = (-1.25, 0.95), 1.32            # where they are along the front; how high their middles are
LAMP = (-1.75, -2.3)
TOUCH = (0.55, 1.0, 1.15)                      # the colour of a touch, on the ice
METRES_A_SECOND = 1e5                          # merry.touch stands this far down for every second: its height is an hour
WX, WY, WZ = v("wo.x"), v("wo.y"), v("wo.z")
E = vec3(v("er"), v("eg"), v("eb"))
UP = clamp(mul(1e3, Y))                        # 1 over the ice, 0 under it


def fresnel(cosine):
    """How much of what falls on ice it gives back, by the angle."""
    return add(0.16, mul(0.84, powr(sub(1.001, cosine), 3.4)))


def in_the_ice(cosine):
    """1 for what stands over the ice. For its image: what the ice gives back, and the dimming undone."""
    return add(UP, mul(sub(1.0, UP), 1 / (1 - OPACITY), fresnel(cosine)))


def told(x, colour=False):
    """The light that reaches this place as numbers, and with colour the being's own as well."""
    pairs = [(q, component(v("environmentRadiance"), a)) for q, a in (("er", "x"), ("eg", "y"), ("eb", "z"))]
    if colour:
        pairs += [(f"s{i}", component(v("surfaceColor"), a)) for i, a in ((1, "x"), (2, "y"), (3, "z"))]
    return lets(pairs, x)


def turned(fx, fz, degrees, c1, c2, c3, dz=0.0):
    """Noise drawn out along one direction: fx and fz are how fine it is along and across it. dz is
    where the being's own frame lies in the Zone, so that the pattern belongs to the Zone."""
    ca, sa = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    return noise(poly((fx * ca, {"x": 1}), (fx * sa, {"z": 1}), (c1 + fx * sa * dz, {})), c2, poly((-fz * sa, {"x": 1}), (fz * ca, {"z": 1}), (c3 + fz * ca * dz, {})))


# ---------------------------------------------------------------- the light that near things stand in
def pools():
    """The dance's own three slow fields, read over the ground: its light falls in pools of colour, and
    they drift as it moves."""
    at = lambda f, cx, cy, cz: noise(add(mul(f / 24.0, v("nr"), X), lin(*cx)), lin(*cy), add(mul(f / 24.0, v("nr"), Z), lin(*cz)))
    act = clamp(add(0.62, mul(1.05, at(*sky.BURNS))), 0.14, 1.6)
    # they grow wider with distance, as the spaces between the mountains do
    return let("nr", powr(add(1.0, poly((1 / 160 ** 2, {"x": 2}), (1 / 160 ** 2, {"z": 2}))), -0.45), mul(act, sky.leaning(at(0.62, *sky.ROSY[1:]), at(0.55, *sky.BLUES[1:]), sky.ON_THE_SNOW)))


def hearth():
    """The window's own light on what stands near it."""
    x, z = HOUSE
    q = lambda w, at, a: sq(poly((1 / a, {w: 1}), (-at / a, {})))
    d2 = add(q("x", x - 0.15, 2.6), sq(mul(1 / 2.0, sub(abs_(Y), 1.1 + LIFT))), q("z", z + 3.6, 2.6))
    return mul(powr(add(1.0, d2), -1.6), vec3(1.9, 0.62, 0.12))


def lamplight():
    """The lantern's flame on what stands near it. The flicker belongs to the light, so whatever it
    falls on flickers with it."""
    x, z = LAMP
    d2 = mul(1 / 0.95 ** 2, add(sq(poly((1, {"x": 1}), (-x, {}))), sq(sub(abs_(Y), 0.16)), sq(poly((1, {"z": 1}), (-z, {})))))
    flicker = add(0.90, mul(0.30, noise(mul(1.7, T), mul(0.6, T), 3.0)))
    return mul(flicker, powr(add(1.0, d2), -2.1), vec3(2.9, 1.02, 0.20))


FAR_OFF = clamp(mul(0.02, sub(length_(P), 400.0)))                # 1 at the mountains and the sky, 0 at everything near


def hour_light():
    """The seconds, at the mountains and the sky; nearer, the colour of the dance, the hearth and the lantern.
    The snow goes on past the feet of the mountains, and it is snow all the way: it lies lower than 0.3 m,
    and no lower does anything else read the hour."""
    hour = lambda near: let("fa", FAR_OFF, add(mul(v("fa"), vec3(T, 0, 0)), mul(sub(1.0, v("fa")), near)))
    high, here = vec3(0.03, 0.16, 0.11), add(pools(), hearth(), lamplight())
    return cut_on("y", (None, -45.12, hour(high)), (None, -0.3, hour(here)), (None, 0.3, here), (None, 45.12, hour(here)), (None, None, hour(high)))


def touch_light():
    """A ring of light running out over the ice from wherever it was touched, fifteen metres a second,
    and the land lit up when the sky blooms. The light stands at the place that was touched, and its
    height is the hour of it."""
    age, flat, radius = sub(T, mul(1 / METRES_A_SECOND, Y)), length_(vec3(X, 0.0, Z)), v("R")
    q = mul(sub(radius, flat), powr(add(0.24, mul(0.022, radius)), -1.0))
    ring = let("q", q, mul(clamp(add(1.0, mul(2.5, v("q")))), exp_of(-0.42, max_(v("q"), 0.0)), add(0.52, mul(0.48, cos_("q", 2.7)))))
    flash = mul(clamp(mul(0.9, sub(v("ag"), 6.3))), exp_of(-0.30, max_(sub(v("ag"), 7.2), 0.0)))
    near = mul(exp_of(-1.6, flat), exp_of(-0.45, max_(v("ag"), 0.0)), clamp(mul(20.0, v("ag"))))
    return let("ag", clamp(age, -5.0, 90.0), let("R", mul(15.0, max_(v("ag"), 0.0)),
               mul(add(mul(6.5, clamp(mul(8.0, v("ag"))), exp_of(-0.030, radius), ring), mul(1.7, flash), mul(2.2, near)), vec3(*TOUCH))))


def answer_light():
    """Tells the sky when. It reaches nothing but the mountains and the sky."""
    return mul(FAR_OFF, clamp(mul(100.0, sub(abs_(Y), 0.3))), vec3(0.0, 0.0, 1.0))


# ---------------------------------------------------------------- the sky
def news(what):
    """Binds what the lights tell whoever stands far off: t, the Zone's time, and ag, the seconds since the
    last touch. A touch is one fixed colour, so its red and its blue can be taken off by its green."""
    er, eg, eb = (component(v("environmentRadiance"), a) for a in "xyz")
    return let("t", sub(er, mul(TOUCH[0] / TOUCH[1], eg)), let("ag", clamp(sub(add(v("t"), 1000.0), sub(eb, mul(TOUCH[2] / TOUCH[1], eg))), -5.0, 90.0), what))


def sky_answer():
    """What stands along this line of sight, whatever the line of sight ends on. d is the way it goes, with its
    height folded up, so that the ice holds the same sky. k is the ground it stands over when it has come
    METRES high, in units of that height: where the eye itself stands is in it, so the curtains hang over
    places, and go by overhead as one walks or flies under them."""
    high = max_(mul(clamp(mul(-1e3, Y), -1.0, 1.0), WY), 0.0)                  # a line going down past the edge of the land is the horizon's
    steep = powr(max_(v("dy"), 0.02), -1.0)
    place = add(vec3(mul(1 / sky.METRES, X), 1.0, mul(1 / sky.METRES, Z)), mul(steep, add(mul(1 / sky.METRES, abs_(Y)), -1.0), vec3(WX, 0.0, WZ)))
    share = add(UP, mul(clamp(mul(-1e3, Y)), mul(1 / (1 - OPACITY), fresnel(v("dy")))))
    return let("dy", high, news(film(let("d", vec3(mul(-1.0, WX), v("dy"), mul(-1.0, WZ)), let("k", place, mul(share, sky.above()))))))


def mountain_answer(at):
    return news(told(film(mul(in_the_ice(abs_(WY)), hills.mountain_answer(at)), PALE), True))


# ---------------------------------------------------------------- the snow
def snow_light(strength, lean):
    """What snow gives back: a deep blue where it leans away, the dance's own colour where it leans to it."""
    return add(vec3(0.009, 0.019, 0.050), tint(E, add(vec3(0.10, 0.035, 0.10), mul(lean, vec3(*strength)))))


def outline():
    """Below 0 where snow lies: past the lake's edge, on the isles, and in long drifts the wind has left."""
    far_ = add(mul(-LAKE[1], sub(length_(vec3(poly((1 / LAKE[0], {"x": 1})), poly((1 / LAKE[1], {"z": 1}), (-ICE_Z / LAKE[1], {})), 0.0)), 1.0)),
               mul(-5.0, turned(0.045, 0.045, 0.0, 3.3, 1.7, 8.1)), 1.9)
    fringe = add(mul(1.3, turned(0.27, 0.27, 0.0, 1.3, 4.7, 2.1)), mul(0.40, turned(1.1, 1.1, 0.0, 5.3, 2.7, 3.1)), mul(0.12, turned(4.3, 4.3, 0.0, 7.3, 1.7, 2.1)))
    land = far_
    for x, z, r in ISLES:
        land = min_(land, sub(length_(vec3(poly((1, {"x": 1}), (-x, {})), 0.0, poly((1, {"z": 1}), (-z, {})))), r))
    return add(land, fringe)


SNOW_THICK = 0.05


def shore_sdf():
    """One sheet of snow with real edges, lying on the ice."""
    return max_(sub(Y, SNOW_THICK), mul(0.8, outline()))


def plain_sdf():
    """The same sheet, going on from where that one ends. They overlap by a metre."""
    return max_(sub(Y, SNOW_THICK), sub(SHORE_R - 1.0, max_(abs_(X), abs_(Z))))


def drifts(dx=0.0, dz=0.0):
    """Snow the wind has combed, read at a place moved by (dx, dz)."""
    ca, sa = math.cos(math.radians(35)), math.sin(math.radians(35))
    return lambda a, b, c1, c2, c3: noise(poly((a * ca, {"x": 1}), (a * sa, {"z": 1}), (c1 + a * (ca * dx + sa * dz), {})), c2,
                                          poly((-b * sa, {"x": 1}), (b * ca, {"z": 1}), (c3 + b * (-sa * dx + ca * dz), {})))


def trail():
    """Someone has walked down to the ice: prints left and right of a wandering line, 0.42 m apart. What
    each adds to the snow's lean: its near wall is turned from the light and its far wall to it."""
    way = add(poly((-0.045, {"z": 1}), (-0.55, {})), mul(0.55, sin_("z", 0.33, 0.4)), mul(0.18, sin_("z", 0.9)))
    half = mul(0.5, v("kf"))
    side = sub(mul(4.0, sub(v("kh"), component(floor3(vec3(v("kh"), 0.0, 0.0)), "x"))), 1.0)
    dx = mul(1 / 0.055, sub(sub(X, way), mul(0.115, side)))
    dz = poly((1 / 0.135, {"z": 1}), (-0.42 / 0.135, {"kf": 1}), (-0.21 / 0.135, {}))
    rim = mul(-0.85, exp_of(-1.0, sq(mul(3.0, sub(v("rh"), 1.0)))), poly((0.38, {"dx": 1}), (0.92, {"dz": 1})))
    print_ = let("rh", length_(vec3(v("dx"), 0.0, v("dz"))), mul(clamp(mul(4.0, add(Z, 0.6))), v("nr"), sub(rim, mul(0.50, clamp(mul(4.0, sub(1.0, v("rh"))))))))
    return let("kf", component(floor3(vec3(mul(1 / 0.42, Z), 0.0, 0.0)), "x"), let("kh", half, let("dx", dx, let("dz", dz, print_))))


def shore_colour():
    """Worked out once a pixel and handed to the answer: how far the snow leans to the light, and how near
    its own edge it lies. Fine relief is let go where it would only shimmer."""
    near = powr(add(1.0, poly((0.0030, {"x": 2}), (0.0030, {"z": 2}))), -1.0)
    tall = lambda g: add(mul(1.9, g(0.075, 0.13, 5.0, 2.0, 3.0)), mul(-0.26, abs_(g(0.31, 0.74, 1.0, 6.0, 3.0))),
                         mul(v("nr"), add(mul(-0.060, abs_(g(1.25, 2.9, 8.0, 1.0, 2.0))), mul(0.020, g(6.6, 10.3, 4.0, 3.0, 9.0)))))
    return let("nr", near, vec3(add(mul(6.0, sub(tall(drifts()), tall(drifts(0.035, 0.085)))), trail()), 0.0, clamp(mul(-2.2, outline()))))


def shore_answer():
    lean = clamp(add(0.46, v("s1")), 0.0, 1.5)
    # one grain in some thousands faces just so, and it is another as soon as one moves
    glint = clamp(add(-9.6, mul(13.5, noise(poly((170.0, {"x": 1}), (9.0, {"wo.x": 1})), poly((7.0, {"wo.y": 1}), (1.5, {})), poly((170.0, {"z": 1}), (9.0, {"wo.z": 1}))))))
    return told(film(let("ln", mul(lean, lean, add(0.35, mul(0.65, v("s3")))),
                         add(snow_light((1.35, 0.60, 0.90), v("ln")), mul(glint, clamp(mul(5.0, sub(WY, 0.10))), add(vec3(0.05, 0.08, 0.10), mul(3.0, E))))), PALE), True)


# ---------------------------------------------------------------- the ice
SPLITS = ((58, 0.0016), (-37, -0.0022))       # which way the two great families of cracks run, and how they bow


def ice_colour():
    """Not a colour. How far across each great family of cracks this place lies, in metres, bent a little and
    broken by the ice's own creases; and how much the ice has been through here. A Material's colour is
    worked out once a pixel and handed to its answer, which would write each of these out thirty times."""
    many = noise(poly((0.11, {"x": 1}), (4.0, {})), 2.0, poly((0.11, {"z": 1}), (1.0 + 0.11 * ICE_Z, {})))
    kink = abs_(noise(poly((0.62, {"x": 1}), (3.0, {})), 6.5, poly((0.62, {"z": 1}), (0.62 * ICE_Z, {}))))
    rough = noise(poly((3.7, {"x": 1}), (8.0, {})), 1.5, poly((3.7, {"z": 1}), (3.7 * ICE_Z, {})))

    def across(degrees, bow):
        ca, sa = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
        return poly((ca, {"x": 1}), (sa, {"z": 1}), (sa * ICE_Z, {}),
                    (bow * sa * sa, {"x": 2}), (bow * ca * ca, {"z": 2}), (-2 * bow * sa * ca, {"x": 1, "z": 1}), (1, {"bent": 1}))
    return let("many", many, let("bent", add(mul(0.55, kink), mul(0.16, v("many")), mul(0.022, rough)), vec3(across(*SPLITS[0]), across(*SPLITS[1]), v("many"))))


def fracture(across, degrees, apart, phase, deep, width, line, wall):
    """One family of long cracks, side by side but never evenly. A crack is a wall going down: its edge is a
    hair on the surface, and under it hangs the wall itself, pale and feathered like the curtains overhead,
    read from where the bent ray meets it on the way down to `deep` metres."""
    ca, sa, k = math.cos(math.radians(degrees)), math.sin(math.radians(degrees)), math.pi / apart
    off = lambda s: let("sq", s, mul(1 / k, let("ph", leaf((k, {"sq": 1}), (1.15, {}, ("sin", "sq", 0.43 * k, phase))), sin_("ph", 1.0, 0.0))))
    wide = add(width, mul(0.00034, powr(v("wy"), -1.0)))                        # never thinner than about a pixel
    hair = mul(line, clamp(mul(1.6, sub(1.3, mul(abs_(v("n0")), powr(wide, -1.0, "cv"))))))
    below = poly((1, {"ac": 1}), (-deep * 0.85 * ca, {"wo.x": 1}), (-deep * 0.85 * sa, {"wo.z": 1}))
    met = div(v("n0"), add(sub(v("n0"), v("n1")), 1e-5))                        # what share of the way down the ray meets the wall
    # torn as it opened: slow billows along the wall, and fine feathers down it
    torn = clamp(add(0.24, mul(1.2, noise(mul(1.1, v("al")), poly((1.6, {"cs": 1}), (phase, {})), 2.0)),
                     mul(0.85, noise(poly((9.0, {"al": 1}), (4.0, {"cs": 1})), mul(0.9, v("cs")), phase))), 0.03, 1.7)
    hung = let("cs", met, mul(wall, clamp(mul(60.0, v("cs"))), powr(clamp(sub(1.0, v("cs")), 0.001, 1.0), 1.4), torn))
    return lets([("al", poly((-sa, {"x": 1}), (ca, {"z": 1}))), ("ac", across), ("n0", off(v("ac"))), ("n1", off(below))], add(hair, hung))


def bubbles():
    """Breath of the lake caught as it froze: flat white discs, one above another in leaning columns, crowded
    in some places and absent in most. A disc is brightest at its rim, where the ice bends round it."""
    fine, out = 2.6, []
    cell = lambda ax, deep: [("g" + ax, poly((fine, {ax: 1}), (-deep * fine * 0.85, {"wo." + ax: 1}), (fine * ICE_Z if ax == "z" else 0.0, {}))),
                             ("b" + ax, component(floor3(vec3(v("g" + ax), 0.0, 0.0)), "x"))]
    key = poly((1.9898, {"bx": 1}), (7.233, {"bz": 1}), (0.5713, {"bx": 1, "bz": 1}), (1.1, {}))
    for j, (deep, gain) in enumerate(((0.03, 0.85), (0.10, 0.55), (0.19, 0.36), (0.31, 0.22))):
        off = lambda ax, f, c1: sub(sub(sub(v("g" + ax), v("b" + ax)), 0.5), add(mul(0.23, sin_("bk", f, c1)), mul(0.10, sin_("bk", 1.7 * f, c1 + 2.1 * j))))
        size = mul(0.30, powr(clamp(add(-0.62, mul(1.9, v("many")), mul(0.62, sin_("bk", 3.171, 0.37)), mul(0.30, sin_("bk", 5.7, 1.9 * j))), 0.001, 1.0), 1.5))
        disc = let("br", mul(length_(vec3(off("x", 4.3, 1.0), off("z", 6.1, 2.0), 0.0)), powr(add(v("bs"), 0.004), -1.0)),
                   mul(clamp(mul(7.0, sub(1.0, v("br")))), add(0.30, mul(0.70, v("br"), v("br"))), clamp(mul(30.0, v("bs")))))
        out.append(lets(cell("x", deep) + cell("z", deep) + [("bk", key), ("bs", size)], mul(gain, disc)))
    return mul(clamp(mul(14.0, sub(v("wy"), 0.045))), add(*out))


def powder():
    """Dry snow the wind has drawn out over the ice."""
    at = lambda fx, fz, c1, c2, c3: turned(fx, fz, 35, c1, c2, c3, ICE_Z)
    return clamp(mul(3.0, add(-0.33, mul(0.62, at(0.045, 0.11, 3.0, 1.0, 7.0)), mul(0.36, at(0.22, 0.55, 9.0, 4.0, 1.0)), mul(0.16, at(1.2, 3.1, 2.0, 8.0, 5.0)))))


def drawn_out(at, high, wide, long_, fall, colour):
    """A lamp's image drawn toward whoever looks, as ice draws out every lamp. high: how far over the ice
    it hangs."""
    lx, lz = poly((-1, {"x": 1}), (at[0], {})), poly((-1, {"z": 1}), (at[1] - ICE_Z, {}))
    flat = powr(length_(vec3(WX, 0.001, WZ)), -1.0)
    miss = mul(sub(mul(v("lx"), WZ), mul(v("lz"), WX)), flat)
    toward = clamp(mul(-40.0, add(mul(v("lx"), WX), mul(v("lz"), WZ))))
    rise = sub(mul(WY, flat), mul(high, powr(length_(vec3(v("lx"), 0.02, v("lz"))), -1.0, "pl")))
    return lets([("lx", lx), ("lz", lz), ("ms", mul(1 / wide, miss)), ("rs", mul(long_, abs_(rise)))],
                mul(toward, powr(add(1.0, mul(v("ms"), v("ms"))), -fall), powr(add(1.0, mul(v("rs"), v("rs"))), -0.9), colour))


def ice_answer():
    """Only what the ice adds to what is seen through it: cracks, bubbles, powder, and light that went in."""
    # a finer family between the two: bent wherever they are, half as far
    between = poly((0.390, {"s1": 1}), (0.349, {"s2": 1}), (0.485, {"x": 1}), (0.121, {"z": 1}), (0.121 * ICE_Z, {}))
    lines = add(fracture(v("s1"), SPLITS[0][0], 9.0, 4.5, 0.95, 0.0022, 1.3, 1.5), fracture(v("s2"), SPLITS[1][0], 7.0, 1.4, 0.70, 0.0016, 1.0, 1.15),
                fracture(between, 14, 3.1, 5.3, 0.38, 0.0008, 0.5, 0.75))
    white = lets([("wy", max_(WY, 0.004)), ("many", v("s3"))],
                 add(vec3(0.0006, 0.0024, 0.0040), mul(add(mul(lines, add(0.75, v("many"))), bubbles()), add(vec3(0.006, 0.012, 0.018), tint(E, vec3(0.34, 0.15, 0.24)))),
                     mul(powder(), add(vec3(0.004, 0.010, 0.022), tint(E, vec3(0.34, 0.13, 0.20))))))
    # Whatever light passes through black ice leaves a little of itself there. The sky's is too little to
    # see. A touch or a flame shows.
    grain = clamp(add(0.62, mul(1.5, noise(mul(1.9, X), 4.0, mul(1.9, Z))), mul(0.8, noise(mul(8.0, X), 7.0, mul(8.0, Z)))), 0.06, 2.0)
    touched = mul(0.085, max_(sub(v("eg"), 1.75), 0.0), grain, vec3(0.42, 1.0, 1.10))
    warmed = mul(sq(max_(sub(v("er"), 0.55), 0.0)), vec3(0.0145, 0.0050, 0.0011))
    lamps = (drawn_out((HOUSE[0], HOUSE[1] + 1.8), SILL + LIFT, 0.55, 26.0, 2.2, vec3(0.27, 0.085, 0.016)), drawn_out(LAMP, 0.17, 0.075, 7.0, 1.6, vec3(0.42, 0.15, 0.030)))
    return told(film(add(white, touched, warmed, *lamps), PALE), True)


# ---------------------------------------------------------------- the isles
def mound(radius, height, stones):
    """A low mound of snow and the stones under it, one rough grain through them all."""
    yy = abs_(Y)
    r2 = poly((1 / radius ** 2, {"x": 2}), (1 / radius ** 2, {"z": 2}))
    top = mul(height, pow_(clamp(sub(1.0, r2), 0.0001, 1.0), 0.7), add(1.0, mul(0.45, noise(mul(0.55, X), 1.0, mul(0.55, Z)))))
    # It ends at its rim. Past it the mound would lie a hair under the ice, and from far off a hair counts as a hit: its box's square floor
    body = max_(mul(0.75, sub(yy, sub(top, 0.02))), sub(length_(vec3(X, 0.0, Z)), radius))
    for x, z, q, k in stones:
        body = min_(body, mul(0.55 * min(q, k), sub(length_(vec3(poly((1 / q, {"x": 1}), (-x / q, {})), mul(1 / k, yy), poly((1 / q, {"z": 1}), (-z / q, {})))), v("gr"))))
    return let("gr", add(1.0, mul(0.34, noise(mul(1.25, X), mul(1.25, yy), mul(1.25, Z)))), body)


# ---------------------------------------------------------------- the house: logs, a deep roof of snow, a lit window
BESIDE = lambda x0: abs_(poly((1, {"x": 1}), (-x0, {})))
OVER_ICE = sub(abs_(Y), LIFT)


def house_sdf():
    ax, az, yy, slope = abs_(X), abs_(Z), OVER_ICE, 0.78
    under = sub(3.05, mul(slope, az))                                           # the roof's underside over this place
    logs = mul(0.045, abs_(sin_("y", math.pi / 0.30)))
    walls = max_(max_(sub(ax, add(2.32, logs)), sub(az, add(1.72, logs))), mul(0.79, sub(yy, under)))
    soft = mul(0.10, noise(mul(1.1, X), mul(1.1, yy), mul(1.1, Z)))
    roof = max_(max_(sub(ax, add(2.78, soft)), sub(az, add(2.30, soft))), sub(abs_(mul(0.79, sub(yy, add(under, 0.30, soft)))), 0.24))
    stack = max_(max_(sub(abs_(poly((1, {"x": 1}), (1.35, {}))), 0.30), sub(abs_(poly((1, {"z": 1}), (0.55, {}))), 0.30)), sub(yy, 3.85))
    cap = sub(length_(vec3(poly((1 / 0.40, {"x": 1}), (1.35 / 0.40, {})), mul(1 / 0.17, sub(yy, 3.86)), poly((1 / 0.40, {"z": 1}), (0.55 / 0.40, {})))), 1.0)
    door = max_(max_(sub(BESIDE(-0.15), 0.52), sub(abs_(poly((1, {"z": 1}), (-1.76, {}))), 0.05)), sub(yy, 2.0))
    return mul(0.85, min_(min_(min_(walls, roof), min_(stack, mul(0.16, cap))), door))


def house_answer():
    """Snow on whatever lies up, and under it old wood: logs with dark between them, planks in the door,
    and the windows' gold on the wall about them."""
    side, nz = clamp(mul(1e3, Y), -1.0, 1.0), component(v("n"), "z")
    lean = clamp(add(0.12, mul(0.72, v("ny")), mul(-0.30, nz), mul(0.14, noise(mul(1.7, X), mul(1.7, v("yy")), mul(1.7, Z)))), 0.0, 1.2)
    grain = add(0.72, mul(0.55, noise(mul(2.2, X), mul(31.0, v("yy")), mul(2.2, Z))), mul(0.30, noise(mul(7.0, X), mul(90.0, v("yy")), mul(7.0, Z))))
    seam = clamp(add(0.18, mul(1.5, abs_(sin_("yy", math.pi / 0.30)))))
    near = lambda x0: powr(add(1.0, mul(1 / 0.62 ** 2, add(sq(poly((1, {"x": 1}), (-x0, {}))), sq(sub(v("yy"), SILL))))), -2.2)
    gold = mul(clamp(mul(6.0, sub(Z, 1.5))), add(near(WINDOWS[0]), near(WINDOWS[1])), vec3(0.30, 0.105, 0.018))
    wood = mul(seam, clamp(grain, 0.15, 1.6), add(vec3(0.0050, 0.0036, 0.0034), mul(add(0.35, v("ln")), tint(E, vec3(0.105, 0.030, 0.018))), gold))
    snowy = clamp(mul(5.0, add(sub(v("ny"), 0.50), mul(0.20, noise(mul(3.0, X), mul(3.0, v("yy")), mul(3.0, Z))))))
    return told(film(lets([("yy", OVER_ICE), ("ny", mul(component(v("n"), "y"), side)), ("ln", lean)],
                          mul(in_the_ice(abs_(WY)), let("sn", snowy, add(mul(v("sn"), snow_light((1.05, 0.40, 0.62), mul(v("ln"), v("ln")))), mul(sub(1.0, v("sn")), wood)))))))


def panes_sdf():
    """Two windows in the front wall, each a sheet of light behind its bars."""
    one = lambda x0: max_(sub(BESIDE(x0), 0.46), sub(abs_(sub(OVER_ICE, SILL)), 0.42))
    return max_(min_(one(WINDOWS[0]), one(WINDOWS[1])), sub(abs_(Z), 0.02))


def panes_answer():
    bars = clamp(mul(60.0, sub(min_(min_(v("mx"), abs_(v("hi"))), min_(sub(0.46, v("mx")), sub(0.42, abs_(v("hi"))))), 0.028)))
    fire = add(0.80, mul(0.34, sub(0.35, v("hi"))), mul(0.22, noise(mul(2.3, X), mul(2.3, v("yy")), 1.0)))
    return film(lets([("yy", OVER_ICE), ("mx", min_(BESIDE(WINDOWS[0]), BESIDE(WINDOWS[1]))), ("hi", sub(v("yy"), SILL))],
                     mul(in_the_ice(abs_(WY)), add(vec3(0.004, 0.003, 0.002), mul(bars, fire, vec3(5.2, 1.75, 0.36))))))


# ---------------------------------------------------------------- the lantern, and what a touch leaves
def lantern_sdf():
    """A pail of ice turned out of its mould, open at the top, a candle in it."""
    r, yy = length_(vec3(X, 0.0001, Z)), abs_(Y)
    wall = add(0.112, mul(0.075, yy))
    whole = max_(sub(r, add(wall, mul(0.007, noise(mul(9.0, X), mul(9.0, yy), mul(9.0, Z))))), sub(yy, add(0.285, mul(0.012, noise(mul(14.0, X), 2.0, mul(14.0, Z))))))
    return mul(0.8, max_(whole, mul(-1.0, max_(sub(r, sub(wall, 0.030)), sub(0.05, yy)))))


def lantern_answer():
    """The flame is seen through the wall: brightest where the look passes near it, and all the ice about it
    steeped in its colour."""
    side = clamp(mul(1e3, Y), -1.0, 1.0)
    along = dot_(v("to"), v("ww"))
    miss = length_(vec3(*[sub(component(v("to"), a), mul(v("al"), component(v("ww"), a))) for a in "xyz"]))
    grain = add(0.72, mul(0.62, noise(mul(26.0, X), mul(17.0, abs_(Y)), mul(26.0, Z))), mul(0.25, noise(mul(70.0, X), mul(70.0, abs_(Y)), mul(70.0, Z))))
    flame = mul(powr(add(1.0, mul(1500.0, v("mi"), v("mi"))), -1.0), vec3(3.0, 1.70, 0.62))
    steep = mul(powr(add(1.0, mul(110.0, dot_(v("to"), v("to")))), -1.5, "ps"), vec3(1.50, 0.46, 0.070))
    cold = mul(clamp(add(0.15, mul(0.85, component(v("n"), "y"), side))), tint(E, vec3(0.012, 0.115, 0.150)))
    return told(film(lets([("to", vec3(X, sub(abs_(Y), 0.135), Z)), ("ww", vec3(WX, mul(side, WY), WZ)), ("al", along), ("mi", miss)],
                          mul(in_the_ice(abs_(WY)), add(mul(grain, mul(1 / 2.9, v("er")), add(flame, steep)), cold)))))


def crystal_sdf():
    """A snow crystal. The plane is folded into one half of one of its six arms, so all of it is drawn once."""
    fold = max_(add(mul(-0.5, abs_(X)), mul(0.8660254, abs_(Z))), 0.0)
    a_, b_ = add(abs_(X), fold), abs_(sub(abs_(Z), mul(1.7320508, fold)))
    line = lambda across, along, wide, long_: max_(sub(across, mul(wide, clamp(sub(1.25, mul(1 / long_, along))))), sub(along, long_))
    whole = line(b_, a_, 0.0075, 0.60)
    for at, long_ in ((0.105, 0.050), (0.185, 0.105), (0.285, 0.145), (0.385, 0.110), (0.470, 0.062)):          # the side arms, at sixty degrees
        up = sub(a_, at)
        whole = min_(whole, line(abs_(sub(mul(0.8660254, up), mul(0.5, b_))), add(mul(0.5, up), mul(0.8660254, b_)), 0.0055, long_))
    whole = min_(whole, sub(abs_(sub(add(mul(0.8660254, a_), mul(0.5, b_)), 0.058)), 0.0030))                   # the hexagon at its heart
    return mul(0.9, max_(whole, sub(abs_(Y), 0.002)))


def crystal_answer():
    fade, grain = clamp(sub(1.15, mul(1.5, length_(vec3(X, 0.0, Z))))), add(0.55, mul(0.9, noise(mul(19.0, X), 1.0, mul(19.0, Z))))
    return told(film(mul(fade, clamp(grain, 0.12, 1.6), add(vec3(0.05, 0.12, 0.14), tint(E, vec3(0.62, 0.50, 0.62)))), PALE))


# ---------------------------------------------------------------- the spruces
def spruce_sdf(height, reach, phase):
    """Boughs in drooping tiers. Tiers follow q = height + droop * r, so every bough hangs, and each thins
    toward its tip. There are no whole numbers in how far a bough reaches: one that jumped from tier to
    tier would read as a wall in the air."""
    tier_, droop = 0.30 + 0.022 * height, 0.50
    wide = mul(reach, powr(clamp(sub(1.0, mul(1 / height, v("yy"))), 0.01, 1.0), 0.80))
    around = lambda f, c1, c2, k: noise(poly((f, {"ux": 1}), (c1, {})), poly((k, {"qq": 1}), (c2, {})), poly((f, {"uz": 1}), (c1 * 0.7, {})))
    out = mul(v("wi"), add(0.80, mul(0.42, around(2.1, phase, 1.3, 0.83)), mul(0.34, around(6.3, phase * 2, 5.1, 0.71))))
    wander = mul(0.55 * tier_, noise(poly((1.6, {"ux": 1}), (phase * 3, {})), poly((0.9 / tier_, {"yy": 1})), poly((1.6, {"uz": 1}))))
    fill = sub(0.99, mul(0.86, clamp(mul(v("r"), powr(v("re"), -1.0)), 0.0, 1.0)))
    crown = max_(sub(v("r"), v("re")), mul(tier_, sub(abs_(sub(sub(v("qq"), v("ti")), 0.5)), mul(0.5, fill))))
    trunk = max_(sub(v("r"), 0.012 * height), sub(v("yy"), 0.6 * height))
    body = min_(max_(crown, sub(0.045 * height, v("yy"))), trunk)
    return lets([("yy", abs_(Y)), ("r", length_(vec3(X, 0.0001, Z))), ("ux", mul(X, powr(v("r"), -1.0))), ("uz", mul(Z, powr(v("r"), -1.0, "pz"))), ("wi", wide),
                 ("qq", mul(1 / tier_, add(v("yy"), mul(droop, v("r")), wander, phase))), ("ti", component(floor3(vec3(v("qq"), 0.0, 0.0)), "x")), ("re", out)],
                mul(0.60, max_(body, sub(v("yy"), height))))


def spruce_answer():
    """Snow where a bough can hold it, black green under it. The dance is overhead, and most of it to the
    north. The isles and their stones answer with this too. Where a being meets its own image the slope of
    the one cancels the other's and the surface would seem to stand upright: snow has drifted level there."""
    side, at = clamp(mul(1e3, Y), -1.0, 1.0), lambda f: noise(mul(f, X), mul(f, abs_(Y)), mul(f, Z))
    snowy = clamp(mul(3.6, add(sub(v("ny"), 0.16), mul(0.40, v("cu")), mul(0.20, v("fi")))))
    lean = clamp(add(0.10, mul(0.72, v("ny")), mul(-0.34, v("nz")), mul(0.16, v("cu"))), 0.0, 1.2)
    dark = mul(add(0.5, mul(0.5, v("fi"))), add(0.25, v("ln")), add(vec3(0.0016, 0.0034, 0.0056), tint(E, vec3(0.034, 0.034, 0.026))))
    level = clamp(sub(1.0, mul(25.0, abs_(Y))))
    return told(film(lets([("ny", max_(mul(component(v("n"), "y"), side), level)), ("nz", component(v("n"), "z")),
                           ("cu", at(3.1)), ("fi", at(11.0)), ("sn", snowy), ("ln", lean)],
                          mul(in_the_ice(abs_(WY)), add(mul(v("sn"), snow_light((1.05, 0.40, 0.62), mul(v("ln"), v("ln")))), mul(sub(1.0, v("sn")), dark)))), PALE))


# ---------------------------------------------------------------- the breath of the lake, and the smoke of the house: true volumes
def steam(shape, stops, colour):
    """A medium that gives out light in the same measure as it stops it, so that where it is deep it comes to
    `colour` and never past it. shape: 0 to 1, how much of it is here. stops: per metre where shape is 1.
    No extinction is authored for it, and the engine then takes half the density."""
    return {"volumeDensity": piecewise(mul(2.0 * stops, shape)), "volumeScattering": piecewise(n(0.0)), "volumeChroma": piecewise(WHITE),
            "volumeEmission": piecewise(mul(stops, shape, colour))}


MIST_AT, MIST_HALF = (0.0, 4.0, -190.0), (185.0, 4.0, 142.0)


def mist():
    """Lying on the ice and lit by the dance: the same tide of rose and green as on the snow, and gold about
    the lit window."""
    (ox, oy, oz), (hx, _, hz) = MIST_AT, MIST_HALF
    at = lambda fx, fy, fz, c1, c2, c3, tx, ty, tz: noise(poly((fx, {"x": 1}), (c1 + fx * ox, {}), (tx, {"t": 1})), poly((fy, {"y": 1}), (c2 + fy * oy, {}), (ty, {"t": 1})),
                                                          poly((fz, {"z": 1}), (c3 + fz * oz, {}), (tz, {"t": 1})))
    ends = mul(clamp(mul(0.04, sub(hz, abs_(Z)))), clamp(mul(0.05, sub(hx, abs_(X)))))
    tall = max_(add(0.9, mul(9.0, at(0.016, 0.0, 0.027, 2.0, 1.0, 5.0, 0.010, 0.004, 0.0)), poly((-0.006, {"z": 1}))), 0.45)
    body = let("up", clamp(sub(1.0, mul(v("yy"), powr(tall, -1.0)))),
               mul(v("up"), v("up"), clamp(add(0.30, mul(1.5, at(0.055, 0.34, 0.075, 7.0, 3.0, 1.0, 0.028, 0.012, 0.010))))))
    wx, wz = HOUSE[0] - ox, HOUSE[1] + 3.2 - oz
    warm = let("d2", add(sq(poly((1 / 3.6, {"x": 1}), (-wx / 3.6, {}))), sq(poly((1 / 2.4, {"y": 1}), ((oy - 1.7) / 2.4, {}))), sq(poly((1 / 3.4, {"z": 1}), (-wz / 3.4, {})))),
               mul(powr(add(1.0, v("d2")), -2.0), vec3(1.15, 0.46, 0.12)))
    tide = let("cr", at(0.62 / 24, 0.0, 0.62 / 24, 9.0, 4.0, 0.0, 0.009, 0.010, 0.0),
               vec3(leaf((0.10, {}, ("exp", "cr", 2.4, 0.0))), 0.36, leaf((0.34, {}, ("exp", "cr", -0.7, 0.0)))))
    return steam(let("yy", poly((1, {"y": 1}), (oy, {})), mul(ends, body)), 0.15, add(tide, warm))


SMOKE_FROM, SMOKE_TO = 3.95 + LIFT, 14.5
SMOKE_AT = (HOUSE[0] - 1.35, 0.5 * (SMOKE_FROM + SMOKE_TO), HOUSE[1] - 0.55)
SMOKE_HALF = (2.6, 0.5 * (SMOKE_TO - SMOKE_FROM), 2.6)


def smoke():
    """Going up in still air: thick and gold at the chimney's mouth, then pale, curling and drawn out until
    the night has it."""
    u, up = v("u"), poly((0.5 / SMOKE_HALF[1], {"y": 1}), (0.5, {}))
    curl = lambda c1: noise(poly((0.62, {"x": 1}), (0.10, {"t": 1}), (c1, {})), poly((0.50, {"y": 1}), (-0.42, {"t": 1})), poly((0.62, {"z": 1}), (c1 * 0.7, {})))
    wisp = noise(poly((2.3, {"x": 1}), (5.0, {})), poly((1.05, {"y": 1}), (-0.95, {"t": 1})), poly((2.3, {"z": 1})))
    # how far off its own wandering middle, as a share of its width there
    off = lambda e, drift, c1: sq(add(e, mul(-drift, u, u), mul(-1.5, powr(max_(u, 0.001), 1.2), curl(c1))))
    r2 = let("wd", poly((0.13, {}), (0.80, {"u": 1})), mul(add(off(X, 0.9, 0.0), off(Z, -0.5, 9.0)), powr(v("wd"), -2.0)))
    shape = let("u", up, let("r2", r2, mul(sq(clamp(sub(1.0, v("r2")))), clamp(add(0.70, mul(0.95, wisp))), powr(clamp(sub(1.0, u), 0.001, 1.0), 1.6),
                                           powr(poly((1.0, {}), (4.0, {"u": 1})), -1.0, "th"), clamp(mul(16.0, u)))))
    return steam(shape, 15.0, let("u", up, add(vec3(0.135, 0.250, 0.265), mul(powr(add(1.0, mul(150.0, u, u)), -1.0), vec3(0.60, 0.20, 0.0)))))
