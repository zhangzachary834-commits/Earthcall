"""The sky over The Merry Dancers: the curtains, the stars, the mountains, and how all of it answers a touch.

"Then shall the young women rejoice in the dance" (Jeremiah 31:13). "Out of the north comes golden
splendor; God is clothed with awesome majesty" (Job 37:22).

THE CURTAINS ARE A LINE INTEGRAL. An aurora is many thin sheets of light standing in the air, and what
an eye gets from one direction is all the light met along that line of sight. The Zone's first version
walked that line through three boxes, 96 steps to a box. This one works it out from the ground plan.
At height h the line of sight stands over one place on the ground, crown + h (k - crown), where k is the
direction divided by its own height. So dance() takes 26 heights and asks of each one thing only: how
near is that place to a curtain? The light found there takes its colour from the height, as the real
one does: a thin magenta hem, then oxygen's green, then violet and magenta at the top.

  * The curtains are one winding line on the ground, `arcs` times over. Two broad noises and a finer one
    push it about, and the push is slow, so the folds travel. They are the sheets of one dance.
  * Between two heights the line of sight moves sideways over the ground. ss is how many curtains it
    crosses on the way, and a curtain is widened by it. That is what an integral does and a sum of
    samples does not; without it every curtain would break into 26 lines.
  * Straight up the magnetic field, at the crown, the needles run toward the eye and seem to burst from
    one point. That costs nothing: it is where k - crown is nought, and the needles are noise of the
    way from there. A curtain has the same needles from its hem to its crown, and the next curtain has
    others, so where two of them hang one behind the other the eye can still tell them apart.
  * Zach on the first version (docs/Art and Wonder/, November 2026): "needle-fan structures rather than
    quills", "the more continuous, tapestry-like form real auroras have", "varied more visible horizontal
    *thickness*", "Make the curtains illuminate the air and sky around them". Hence VEIL, light with no
    needles in it that holds the fans together in one cloth; WIDTH_VARIES; NEAR_AIR; and the fog in
    below(). He also wrote that the contrast "against a dark background does wonders", so VEIL is weak:
    four times as much fills the gaps.
  * powr(high, -low) is the longer way through the air at a slant. Low curtains are brighter for it.

It is a function of direction and of t, so it can be read a second time in the ice, and it moves.

WHAT IT READS. d, the direction (its height folded up, so that the ice holds the same sky); t, the
Zone's time; ag, seconds since the last touch. zone_merry_dancers.py binds them.

LETS. The engine writes a bound name out again wherever it is read. So a value used twice inside
something used twice is written four times, and one careless smooth step once made this shader too big to
load. Every fold and constant here is written once, and a power is powr().

Claude Code / session session_01XS3MrXotdYBaqrKqtcZUhm / 2026-12-31.
"""
from zone_deepening_math import *  # noqa: F401,F403
from zone_deepening_math import WHITE

# Purer than they look. film() ends in a square root, which lifts a weak colour far more than a strong
# one: green light of (0.035, 1, 0.34) comes out of it as mint.
GREEN, PINK, VIOLET = (0.0, 1.2, 0.19), (0.9, 0.05, 0.9), (0.83, 0.02, 0.89)
AXIS, CROWN = -58.0, (0.0, -0.32)              # which way the curtains run, degrees; where the needles meet, over height
HEIGHTS, TOP = 26, 1.55                        # from h = 1 to 1 + TOP, closer together near the hem
SCALE, FOLD, FINE, CROSS = 1.5, 0.40, 1.45, 0.42   # of the whole plan; how close the broad folds and the fine ones are; FINE's share across
PUSH, PUSH_FINE, SWEEP = 1.30, 0.34, 1.1       # how far each pushes a curtain
ARCS, FAR_PLAN, OFF = 4.1, 4.5, 0.12           # how many curtains; how soon they crowd together with distance
WIDTH, WIDTH_VARIES, EDGE = 0.060, 0.70, 3.2   # a curtain's half width; how unevenly; how sharp its edge
SMEAR = 1.3 * 0.9
HEM, GREEN_LOW, GREEN_HIGH, VIOLET_HIGH, VIOLET_GAIN = 1.0, 0.13, 0.17, 0.60, 1.9
VIOLET_FROM = (0.22, 2.2)                      # how slowly the violet comes in above the hem, so that the green under it stays green
DEEPER, PALE, BLEED = 0.6, 0.2, 0.02           # the film: how far it moves a colour away from grey, and how far on snow and ice; how much of each layer runs into the others
REST, CRISP = 0.55, 3.0                        # the needles: the level they rise and fall about, and the power that sharpens them
COMB = ((9, 42, 150), (13, 57, 190))           # how fine they are, three times over, for one curtain and for the next
COMBED = ((2.2, 0.0, 0.85), (0.9, 0.12, 0.42), (0.6, 0.3, 0.42))    # and for each: how soon it comes in away from the crown, from where, and how strong it gets
SOFT, EVEN, VEIL, NEEDLED = 0.018, 0.42, 0.11, 2.20    # how soft the hem is; the light without needles, low down and higher up, and with them
CALM = 3.5                                     # how soon the fine folds are let go toward the horizon
RATE, SHIMMER, SEED = 1.5, 2.1, 10.4
SWELL, GAIN, REACH, LOW = 0.52, 16.0, 10.0, 0.6
AIR = (0.00007, 0.0010, 0.0009)                # what the air gives back everywhere
NEAR_AIR, NEAR_AT, NEAR_WIDTH = (0.0010, 0.0060, 0.0040), 12, 0.20  # and round a curtain; at which of the heights that is worked out; how far it reaches
ROSE = (1.5, 0.10, 0.75)                       # what a touch adds to every colour of the sky

dx_, dy_, dz_ = (component(v("d"), a) for a in "xyz")


def lin(k0, kt):
    """k0 + kt * t"""
    return poly((k0, {}), (kt, {"t": 1}))


def smooth_sign(a, b=1.0):
    """a / sqrt(a^2 + b^2): from -1 to 1, with a written once. It never comes to a stop, so small things
    still show where it is nearly full."""
    return component(unit(vec3(a, b, 0.0)), "x")


# ---------------------------------------------------------------- the curtains
def dance():
    """The light of the curtains. Reads k and t."""
    a_ = math.radians(AXIS)
    ax, az = math.cos(a_), math.sin(a_)                                        # along the curtains
    nx, nz = az, -ax                                                            # across them
    f1, f2, (bx, bz), last = FOLD / SCALE, FINE / SCALE, CROWN, HEIGHTS - 1
    over = [TOP * (j / last) ** 2 for j in range(HEIGHTS)]
    each = [over[1] / 2] + [(over[j + 1] - over[j - 1]) / 2 for j in range(1, last)] + [over[-1] - over[-2]]
    ba, bn = bx * ax + bz * az, bx * nx + bz * nz
    shared = [
        ("r", sub(v("k"), vec3(bx, 1.0, bz))),
        ("d1", vec3(lin(f1 * bx, 0.0036 * RATE * ax), lin(3.1 + SEED, 0.0034 * RATE), lin(f1 * bz, 0.0036 * RATE * az))),
        ("d2", vec3(lin(f1 * bx + 31.4, -0.003 * RATE * nx), lin(8.7 + SEED, 0.0040 * RATE), lin(f1 * bz + 5.0, -0.003 * RATE * nz))),
        ("r3", matrix_on(matrix([[f2 * ax, 0.0, f2 * az], [CROSS * f2 * nx, 0.0, CROSS * f2 * nz], [0.0, 0.0, 0.0]]), v("r"))),
        ("d3", vec3(lin(f2 * ba, -0.0075 * RATE), CROSS * f2 * bn, lin(5.5 + SEED, 0.0063 * RATE))),
        ("w3", vec3(FINE * SWEEP, CROSS * FINE * 0.6, 0.0)),
        ("lr", dot_(v("r"), vec3(nx / SCALE, 0.0, nz / SCALE))), ("l0", c(bn / SCALE - OFF)),
        ("kA", c(PUSH)), ("k2", mul(PUSH_FINE, component(unit(vec3(component(v("r"), "x"), CALM, component(v("r"), "z"))), "y"))), ("kf", c(FAR_PLAN)),
        ("ss", mul(ARCS / FAR_PLAN * SMEAR / SCALE,
                   mul(length_(v("r")), powr(component(unit(vec3(mul(1.2, v("lr")), FAR_PLAN, 0.0)), "y"), 3.0)))),
        ("q1", add(dot_(v("r"), vec3((0.7 * ax - 0.5 * nx) / SCALE, 0.0, (0.7 * az - 0.5 * nz) / SCALE)), lin(1.3, 0.006 * RATE))),
        ("ww", leaf((WIDTH, {}), (WIDTH * WIDTH_VARIES, {}, ("sin", "q1", 1.0)))),
        ("pa", c(math.pi * ARCS))]
    # The two broad folds change so slowly along a line of sight that every other height is a straight
    # line between its neighbours: the same picture for 26 noises fewer.
    broad = set(range(0, HEIGHTS, 2)) | {last}
    for j in sorted(broad):
        shared += [(f"a{j}", noise_at(add(v("d1"), mul(f1 * (1.0 + over[j]), v("r"))))),
                   (f"b{j}", noise_at(add(v("d2"), mul(f1 * (1.0 + over[j]), v("r")))))]

    def between(kind, j):
        if j in broad:
            return v(f"{kind}{j}")
        w = ((1.0 + over[j]) - (1.0 + over[j - 1])) / ((1.0 + over[j + 1]) - (1.0 + over[j - 1]))
        return add(mul(1 - w, v(f"{kind}{j - 1}")), mul(w, v(f"{kind}{j + 1}")))

    layers = []
    phase_of = lambda place: mul(v("pa"), component(unit(vec3(place, v("kf"), 0.0)), "x"))
    for j, (x, dx) in enumerate(zip(over, each)):
        h = 1.0 + x
        fine = noise_at(add(v("d3"), mul(h, v("r3")), mul(between("b", j), v("w3"))))
        about = lambda broad_: add(v("l0"), mul(h, v("lr")), mul(v("kA"), broad_))
        phase = phase_of(add(about(between("a", j)), mul(v("k2"), fine)))
        # how nearly it stands in a curtain: 1 in the middle of one, whatever was crossed on the way
        near = component(unit(vec3(let("ph", phase, leaf((1 / math.pi, {}, ("sin", "ph", 1.0)))), mul(dx, v("ss")), v("ww"))), "z")
        # 1 at every other curtain and 0 at the ones between: the fine push, and half a step in height, hardly matter to that
        other = let("ph", phase_of(about(v(f"a{j if j in broad else j - 1}"))), leaf((0.5, {}), (0.5, {}, ("cos", "ph", 1.0))))
        lit = dx * (1 - math.exp(-(x + 0.004) / SOFT))
        # it is gone by the last height, or the end of the sum would show as an edge
        violet = VIOLET_GAIN * (1 - math.exp(-x / VIOLET_FROM[0])) ** VIOLET_FROM[1] * math.exp(-x / VIOLET_HIGH) * (1 - (x / TOP) ** 3)
        plain = [lit * (EVEN * (PINK[i] * HEM * math.exp(-x / 0.03) + GREEN[i] * math.exp(-x / GREEN_LOW)) + VEIL * VIOLET[i] * violet) for i in range(3)]
        rayed = [lit * NEEDLED * (GREEN[i] * 0.9 * math.exp(-x / GREEN_HIGH) + VIOLET[i] * violet) for i in range(3)]
        layers.append(matrix_times(powr(near, EDGE), matrix_product(matrix([[plain[i], rayed[i], rayed[i]] for i in range(3)]),
                                                                    matrix([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, other]]))))

    # The needles: noise of the way from the crown, at three finenesses, and twice over, so that a curtain
    # and the next one behind it do not have the same. All rest at the crown, where every way meets. The
    # finest are the slowest for their size, or they would twinkle where they should sway.
    rays = lambda ks, moves: powr(clamp(add(REST, *[mul(v(f"g{i}"), noise_at(add(mul(k, v("e")), a))) for i, (k, a) in enumerate(zip(ks, moves), 1)]), 0.0001, 1.6), CRISP, "ry")
    q = lambda a: leaf((a * 0.045 * RATE * SHIMMER, {"t": 1}))
    one = rays(COMB[0], (vec3(q(0.5), q(0.8), 0.0), vec3(q(-0.9), q(1.9), 3.0), vec3(q(0.8), q(1.4), 17.0)))
    two = rays(COMB[1], (vec3(q(-0.4), add(q(0.7), 5.0), 7.0), vec3(q(1.1), q(1.7), 11.0), vec3(q(-0.9), q(1.3), 23.0)))
    needles = lets([("e", unit(vec3(component(v("r"), "x"), 0.01, component(v("r"), "z")))), ("lo", length_(v("r")))]
                   + [(f"g{i}", clamp(mul(rise, sub(v("lo"), from_)), 0.0, most)) for i, (rise, from_, most) in enumerate(COMBED, 1)],
                   let("n1", one, vec3(1.0, v("n1"), sub(two, v("n1")))))
    # the air round a curtain is lit by it
    h = 1.0 + over[NEAR_AT]
    place = add(v("l0"), mul(h, v("lr")), mul(v("kA"), v(f"a{NEAR_AT}")))
    lit_air = powr(component(unit(vec3(let("ph", phase_of(place), leaf((1 / math.pi, {}, ("sin", "ph", 1.0)))), mul(0.10, v("ss")), NEAR_WIDTH)), "z"), 3.0)
    return lets(shared, add(matrix_on(matrix_sum(layers), needles), mul(lit_air, vec3(*NEAR_AIR))))


# ---------------------------------------------------------------- how the sky answers a touch
def climb():
    """How high the climbing light has come, as a sine of the elevation."""
    return mul(1.08 / 4.8, sub(v("ag"), 1.9))


def hush(high):
    """For a moment after a touch the dance is held back, and above the climbing light it stays so."""
    return sub(1.0, mul(0.68, clamp(mul(2.6, v("ag"))), clamp(mul(1.6, sub(7.0, v("ag")))), clamp(mul(9.0, sub(high, climb())))))


def answer(high):
    """The light a touch adds, as a share of what is there. A front climbs out of the horizon, everything
    behind it stays quickened, and when it comes to the crown the whole sky blooms and settles."""
    front = let("q", mul(9.0, sub(high, climb())), mul(clamp(mul(2.0, sub(v("ag"), 1.7))), clamp(mul(1.2, sub(7.6, v("ag")))), exp_of(-1.0, mul(v("q"), v("q")))))
    wake = mul(clamp(mul(5.0, sub(climb(), high))), clamp(sub(v("ag"), 1.8)), exp_of(-0.15, max_(sub(v("ag"), 6.5), 0.0)))
    bloom = mul(clamp(mul(1.4, sub(v("ag"), 6.3))), exp_of(-0.30, max_(sub(v("ag"), 7.0), 0.0)))
    return add(mul(3.2, front), mul(1.15, wake), mul(bloom, add(0.40, mul(1.25, powr(max_(high, 0.001), 7.0)))))


# Where the dance burns and where it rests, and how far it leans to rose or to blue: three slow fields
# over the whole of it. The mountains, the snow and the mist read the same three, so the land always
# has the colour of the sky over it. (scale, x, y, z), each (at t = 0, a second)
BURNS = (0.30, (2.7, 0.006), (1.0, 0.012), (0.0, -0.005))
ROSY = (0.33, (9.0, 0.009), (4.0, 0.010), (0.0, 0.0))
BLUES = (0.47, (0.0, 0.0), (14.0, 0.008), (3.0, 0.007))
# What the leaning does to red, green and blue: (how much of it there is, how strongly it follows). Then
# how much of the blue comes along wherever it leans to rose, and how much of the green comes back blue:
# snow is a little blue, and under green light without any blue in it, it would look like a lawn.
IN_THE_SKY = ((1.0, 1.15), (1.0, -0.80), (1.0, 1.5), 0.95, 0.0)
ON_THE_RANGE = ((0.18, 2.2), (1.0, -0.8), (0.72, 1.3), 1.15, 0.20)
ON_THE_SNOW = ((0.20, 2.4), (1.0, -1.0), (0.80, 1.2), 1.15, 0.28)


def leaning(rosy, blue, how):
    """The colour of the dance where two of its slow fields stand at `rosy` and `blue`. Red light over green
    is yellow, and there is no yellow in an aurora like this one. So where it turns to rose the green gives
    way and the blue comes with the red, and where the two cross they are white."""
    red, green, blue_, along, icy = how
    each = lambda name, q: leaf((q[0], {}, ("exp", name, q[1], 0.0)))
    colour = lets([("hr", rosy), ("hb", add(blue, mul(along, v("hr"))))], vec3(each("hr", red), each("hr", green), each("hb", blue_)))
    return matrix_on(matrix([[1.0, 0.2 * icy, 0.0], [0.0, 1.0, 0.0], [0.0, icy, 1.0]]), colour) if icy else colour


def aurora():
    """The curtains with their light and colour, and the air they light. Reads d, t, ag."""
    high, r = dy_, v("r0")
    drift = lambda along: [lin(*q) if q[1] else q[0] for q in along]
    field = lambda one: noise_at(add(mul(one[0], r), vec3(*drift(one[1:]))))
    act = clamp(add(0.55, mul(1.25, field(BURNS))), 0.06, 1.9)
    far_ = clamp(sub(1.3, mul(1.0 / REACH, length_(r))))
    hue = mul(hush(high), sub(mul(add(1.0, answer(high)), add(leaning(field(ROSY), field(BLUES), IN_THE_SKY), vec3(*ROSE))), vec3(*ROSE)))
    # Light running through the needles: a slow swell that travels along the curtains and crosses the
    # whole sky in about a quarter of a minute.
    a_ = math.radians(AXIS)
    ax, az = math.cos(a_), math.sin(a_)
    swell = clamp(add(1.0, mul(SWELL * 1.9, noise_at(vec3(add(dot_(r, vec3(0.80 * ax, 0.0, 0.80 * az)), lin(4.0, -0.125)),
                                                         add(dot_(r, vec3(0.30 * az, 0.0, -0.30 * ax)), lin(2.0, 0.02)), lin(6.0, 0.035))))), 0.30, 2.0)
    body = mul(mul(GAIN, act, far_, swell, powr(max_(high, 0.02), -LOW)), tint(hue, add(vec3(*AIR), dance())))
    return let("k", mul(v("d"), powr(max_(dy_, 0.02), -1.0)), let("r0", sub(v("k"), vec3(CROWN[0], 1.0, CROWN[1])), body))


# ---------------------------------------------------------------- the night behind it
def night():
    return add(vec3(0.0009, 0.0017, 0.0072), mul(powr(sub(1.001, mul(0.8, dy_)), 7.0), vec3(0.0015, 0.0075, 0.0130)))


def starlight():
    """The pole stands ahead of whoever arrives, 66 degrees up, and the stars go round it."""
    ti = math.radians(66 - 90)
    cr, sr = math.cos(ti), math.sin(ti)
    turned = [("ca", cos_("t", 0.0011)), ("sa", sin_("t", 0.0011)), ("ty", poly((cr, {"ey": 1}), (sr, {"ez": 1}))), ("tz", poly((-sr, {"ey": 1}), (cr, {"ez": 1}))),
              ("sx", poly((1, {"ex": 1, "ca": 1}), (-1, {"tz": 1, "sa": 1}))), ("sy", v("ty")), ("sz", poly((1, {"ex": 1, "sa": 1}), (1, {"tz": 1, "ca": 1})))]
    return lets([("ex", dx_), ("ey", dy_), ("ez", dz_)] + turned, add(mul(1.0, stars(34, 0.00115, 0.35, 34.0, 1.5)), mul(0.55, stars(85, 0.00072, 0.30, 15.0, 0.8))))


# ---------------------------------------------------------------- the mountains
# |noise| creases along lines: those are the ridges. (how tall, how rough it looks) at four finenesses.
RIDGE, ROUGH, HORN = (0.095, 0.028, 0.0115, 0.0045), (0.85, 1.0, 0.95, 0.75), 3.2
STEP_ASIDE, STEP_UP, FALLS_BACK, WARP = 0.0022, 0.0014, 1.5, 0.28
BASE = [("u", unit(vec3(dx_, 0.0, dz_))), ("el", mul(dy_, powr(length_(vec3(dx_, 0.001, dz_)), -1.0)))]    # which way; how high, as a tangent
crease = lambda q, f, c1, c2, c3: abs_(noise_at(add(mul(f, v(q)), vec3(c1, c2, c3))))


def crown_light(at):
    """How strongly, and in what colour, it burns just now over a place of the plan."""
    here = lambda one: noise_at(add(mul(one[0], at), vec3(*[lin(*q) if q[1] else q[0] for q in one[1:]])))
    act = clamp(add(0.55, mul(1.25, here(BURNS))), 0.06, 1.9)
    called = add(1.0, mul(-0.5, clamp(mul(2.6, v("ag"))), clamp(mul(1.2, sub(5.6, v("ag"))))),
                 mul(1.6, clamp(mul(0.8, sub(v("ag"), 5.2))), exp_of(-0.24, max_(sub(v("ag"), 7.0), 0.0))))
    return mul(act, called, leaning(here(ROSY), here(BLUES), ON_THE_RANGE))


def skyline():
    """How high the far range stands, as the tangent of its height. Reads u."""
    a1, a2, a3, a4 = RIDGE
    return add(0.050, mul(a1, powr(max_(sub(1.0, crease("u", 3.4, 3.3, 1.7, 8.1)), 0.001), HORN)), mul(a2, sub(0.70, crease("u", 9.0, 11.3, 4.7, 2.1))),
               mul(a3, sub(0.5, crease("u", 26.0, 1.3, 9.7, 5.1))), mul(a4, sub(0.4, crease("u", 74.0, 6.3, 2.7, 7.1))))


def ranges():
    """A mountain face is a slope seen from in front, so higher on it is farther back. The plan is read at
    u (1 + back * el), and the creases that make the skyline run down out of it as spurs. A second look
    a step nearer the light gives the lean. Rock breaks through the snow in streaks that run down the
    slope. Gives (names to bind, the colour); reads u, el and cl, the light."""
    a1, a2, a3, a4 = RIDGE
    r1, r2, r3, r4 = ROUGH
    broad = lambda q: abs_(noise_at(add(mul(3.4, v(q)), vec3(add(3.3, mul(WARP, v("n9"))), add(1.7, mul(0.7 * WARP, v("n2"))), 8.1))))
    tall = lambda q: lets([("n9", noise_at(add(mul(9.0, v(q)), vec3(11.3, 4.7, 2.1)))), ("n2", noise_at(add(mul(26.0, v(q)), vec3(1.3, 9.7, 5.1))))],
                          add(mul(r1 * a1, powr(max_(sub(1.0, broad(q)), 0.001), HORN)), mul(-r2 * a2, abs_(v("n9"))), mul(-r3 * a3, abs_(v("n2"))),
                              mul(-r4 * a4, crease(q, 74.0, 6.3, 2.7, 7.1))))
    names = [("ma", mul(v("u"), add(1.0, mul(FALLS_BACK, v("el"))))),
             ("mb", add(v("ma"), vec3(mul(-STEP_ASIDE, component(v("u"), "z")), 0.0, mul(STEP_ASIDE, component(v("u"), "x"))), mul(-STEP_UP, v("u")))),
             ("lean", mul(1 / STEP_ASIDE, sub(tall("mb"), tall("ma"))))]
    lit = add(0.5, mul(0.5, smooth_sign(add(-0.25, mul(2.2, v("lean"))))))
    streak = noise_at(add(mul(95.0, v("u")), vec3(3.0, mul(26.0, v("el")), 1.0)))
    grain = noise_at(add(mul(240.0, v("u")), vec3(1.0, mul(110.0, v("el")), 4.0)))
    rock = clamp(mul(2.6, add(-0.30, mul(1.05, streak), mul(0.45, grain), mul(4.2, sub(v("el"), 0.070)))))
    snow = add(vec3(0.0030, 0.0070, 0.0170), mul(v("lt"), v("lt"), add(0.52, mul(5.0, v("el"))), add(vec3(0.010, 0.018, 0.030), tint(v("cl"), vec3(1.0, 0.44, 0.70)))))
    return names + [("lt", lit)], tint(sub(vec3(1, 1, 1), mul(rock, vec3(0.82, 0.88, 0.90))), snow)


def haze():
    return add(vec3(0.0030, 0.0110, 0.0160), tint(v("cl"), vec3(0.030, 0.030, 0.036)))


def over_land():
    """Above 0 where the sky begins. Reads u and el."""
    return sub(v("el"), skyline())


# ---------------------------------------------------------------- the two pieces of the dome
def film(light_, deepened=DEEPER):
    """Light to what a photograph keeps. Bright things roll off to white instead of clipping. And colours come
    out deeper than they went in, as on slide film, whose layers also run into one another a little: without
    that a strong magenta has no green left at all, and stands there flat, like paint."""
    grid = lambda along, across: matrix([[along if i == j else across for j in range(3)] for i in range(3)])
    # the limits are vectors because a vector held between two numbers does not compile
    deeper = {"op": 26, "children": [matrix_on(grid(1 + deepened * 2 / 3, -deepened / 3), light_), vec3(0.0, 0.0, 0.0), vec3(90.0, 90.0, 90.0)]}
    return pow_(sub(WHITE, pow_(add(WHITE, mul(0.25, matrix_on(grid(1 - 2 * BLEED, BLEED), deeper))), -4.0)), 0.5)


def above():
    """The sky over the skyline, its edge softened over about a pixel."""
    return lets(BASE, mul(clamp(mul(900.0, over_land())), add(night(), starlight(), aurora())))


def below():
    """The range going down into mist, and nearer hills with their forest."""
    names, snow = ranges()
    at = lambda f, c1, c2, c3: noise_at(add(mul(f, v("u")), vec3(c1, c2, c3)))
    hill = add(0.017, mul(0.017, at(2.1, 4.4, 7.7, 1.1)), mul(0.006, at(7.0, 1.4, 2.7, 9.1)),
               mul(0.0034, abs_(at(150.0, 3.0, 1.0, 2.0))), mul(0.0028, abs_(at(330.0, 1.0, 5.0, 2.0))))
    # Fog lies in the valleys at the foot of the range, and takes its light from whatever burns over it.
    top = add(0.066, mul(0.044, noise_at(add(mul(3.1, v("u")), vec3(lin(6.1, 0.0060), 2.2, lin(4.9, 0.0035))))),
              mul(0.020, noise_at(add(mul(11.0, v("u")), vec3(lin(1.7, 0.0120), 8.4, lin(3.3, -0.0080))))))
    fog = add(mul(sub(1.0, mul(0.90, v("fo"))), snow), mul(v("fo"), add(vec3(0.0030, 0.0100, 0.0170), tint(v("cl"), vec3(0.230, 0.190, 0.250)))))
    far_ = let("fo", powr(clamp(mul(1 / 0.052, sub(top, v("el"))), 0.001, 1.0), 1.4), fog)
    near = add(vec3(0.0006, 0.0018, 0.0028), mul(powr(clamp(sub(1.0, mul(38.0, v("el"))), 0.001, 1.0), 3.0), haze()))
    return lets(BASE + [("cl", crown_light(mul(3.0, v("u"))))] + names + [("he", clamp(add(0.5, mul(900.0, sub(hill, v("el"))))))],
                add(mul(sub(1.0, v("he")), far_), mul(v("he"), near)))
