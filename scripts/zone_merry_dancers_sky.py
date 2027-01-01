"""The sky over The Merry Dancers: the curtains, the stars, and how all of it answers a touch.

"Then shall the young women rejoice in the dance" (Jeremiah 31:13). "Out of the north comes golden
splendor; God is clothed with awesome majesty" (Job 37:22).

IT IS A PLACE AND NOT A PAINTED SHELL. Zach, 2027-01-01: "MAKE THE SKY ITSELF COOLER SO ITS NOT A DOME
ANYMORE". The hems of the curtains hang METRES over the ice. What an eye sees is worked out from where it
stands and which way it looks (k, below), so they hang over places: walk or fly, and the near ones go by
overhead while the far ones keep still, and the stars behind them do not move at all. Something must
still end the line of sight, and a sphere does; nothing about the sky is read from it.

THE CURTAINS ARE A LINE INTEGRAL. An aurora is many thin sheets of light standing in the air, and what
an eye gets from one direction is all the light met along that line of sight. The Zone's first version
walked that line through three boxes, 96 steps to a box. This one works it out from the ground plan.
At height h the line of sight stands over one place on the ground, crown + h (k - crown), where k is the
place it has reached at the height of the hems. So dance() takes 26 heights and asks of each one thing only: how
near is that place to a curtain? The light found there takes its colour from the height, as the real
one does: a thin magenta hem, then oxygen's green, then violet and magenta at the top.

  * The curtains are one winding line on the ground, `arcs` times over. Two broad noises and a finer one
    push it about, and the push is slow, so the folds travel. They are the sheets of one dance.
  * The plan is wound about a point (SWIRL), as real ones are when they break into a dance: the curtain over
    the great horn folds back on itself. Each is a drawn line at its hem and spreads above it (DRAWN).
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
    needles in it that holds the fans together in one cloth; WIDTH_VARIES; NEAR_AIR; and the fog that
    lies about the mountains. He also wrote that the contrast "against a dark background does wonders", so VEIL is weak:
    more of it fills the gaps, and the river of stars that stands in them is lost.
  * powr(high, -low) is the longer way through the air at a slant. Low curtains are brighter for it.

It is a function of the line of sight and of t, so it can be read a second time in the ice, and it moves.

WHAT IT READS. d, the direction (its height folded up, so that the ice holds the same sky); k; t, the
Zone's time; ag, seconds since the last touch. zone_merry_dancers_land.py binds them.

LETS. The engine writes a bound name out again wherever it is read. So a value used twice inside
something used twice is written four times, and one careless smooth step once made this shader too big to
load. Every fold and constant here is written once, and a power is powr().

Claude Code / session session_01XS3MrXotdYBaqrKqtcZUhm / 2026-12-31 and 2027-01-01.
"""
from zone_deepening_math import *  # noqa: F401,F403
from zone_deepening_math import WHITE

# Purer than they look. film() ends in a square root, which lifts a weak colour far more than a strong
# one: green light of (0.035, 1, 0.34) comes out of it as mint.
GREEN, PINK, VIOLET = (0.0, 1.2, 0.19), (0.9, 0.05, 0.9), (0.83, 0.02, 0.89)
AXIS, CROWN = -58.0, (0.0, -0.32)              # which way the curtains run, degrees; where the needles meet, over height
HEIGHTS, TOP = 26, 1.55                        # from h = 1 to 1 + TOP, closer together near the hem
SCALE, FOLD, FINE, CROSS = 1.5, 0.40, 1.45, 0.42   # of the whole plan; how close the broad folds and the fine ones are; FINE's share across
PUSH, PUSH_FINE, SWEEP = 1.30, 0.55, 1.1       # how far each pushes a curtain
ARCS, FAR_PLAN, OFF = 2.4, 4.5, 0.12           # how many curtains; how soon they crowd together with distance
WIDTH, WIDTH_VARIES, EDGE = 0.045, 0.70, 4.2   # a curtain's half width; how unevenly; how sharp its edge
DRAWN = (0.35, 1.00, 0.50)                     # a curtain is a drawn line at its hem and spreads above it: how wide at the hem, how much wider above, by what height
SWIRL = (0.5, -2.1, 1.3, 4.4)                  # where over the land the whole dance is wound about a point (x, z, as r below), how wide, how far round
SMEAR = 1.8                                    # how much a step in height widens a curtain. Less than this and the 26 heights show as a weave
HEM, GREEN_LOW, GREEN_HIGH, VIOLET_HIGH, VIOLET_GAIN = 1.0, 0.13, 0.17, 0.60, 1.1
VIOLET_FROM = (0.22, 2.2)                      # how slowly the violet comes in above the hem, so that the green under it stays green
DEEPER, PALE, BLEED = 0.6, 0.2, 0.02           # the film: how far it moves a colour away from grey, and how far on snow and ice; how much of each layer runs into the others
REST, CRISP = 0.55, 2.4                        # the needles: the level they rise and fall about, and the power that sharpens them
COMB = ((9, 42, 150), (13, 57, 190))           # how fine they are, three times over, for one curtain and for the next
COMBED = ((2.2, 0.0, 0.85), (0.9, 0.12, 0.42), (0.6, 0.3, 0.42))    # and for each: how soon it comes in away from the crown, from where, and how strong it gets
SOFT, EVEN, VEIL, NEEDLED = 0.018, 0.90, 0.03, 1.90    # how soft the hem is; the light without needles, low down and higher up, and with them
CALM = 3.5                                     # how soon the fine folds are let go toward the horizon
RATE, SHIMMER, SEED = 1.5, 2.1, 10.4
ACTS = (0.60, 1.85, 0.03)                       # how much it burns on the whole, how unevenly, and the least
SWELL, GAIN, REACH, LOW = 0.52, 20.0, 10.0, 0.6
AIR = (0.00001, 0.0001, 0.0002)                # what the air gives back everywhere
NEAR_AIR, NEAR_AT, NEAR_WIDTH = (0.0002, 0.0015, 0.0014), 12, 0.20  # and round a curtain; at which of the heights that is worked out; how far it reaches
ROSE = (1.5, 0.10, 0.75)                       # what a touch adds to every colour of the sky

METRES = 900.0                                 # how high the hems of the curtains hang. The peaks stand under them
RIVER, RIVER_GAIN = (0.873, -0.098, -0.477), 0.11      # the way its pole points, among the stars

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

    # Wound about a point: how far across the curtains a place lies is read after it has been turned about the
    # middle of the swirl, and it is turned the more the nearer it lies. They roll up there, as real ones do.
    sx, sz, wide, turns = SWIRL
    su = (sx * nx + sz * nz) / SCALE
    for j in range(HEIGHTS):
        at = add(mul(1.0 + over[j], v("r")), vec3(-sx, 0.0, -sz))
        shared += [(f"s{j}", let("qa", mul(turns, exp_of(-1 / wide ** 2, powr(add(1e-4, length_(at)), 2.0))),
                                 add(su, dot_(at, matrix_on(matrix([[nx / SCALE, ax / SCALE, 0.0], [0.0, 0.0, 0.0], [nz / SCALE, az / SCALE, 0.0]]),
                                                            vec3(leaf((1, {}, ("cos", "qa", 1.0))), leaf((1, {}, ("sin", "qa", 1.0))), 0.0))))))]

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
        about = lambda broad_: add(v("l0"), v(f"s{j}"), mul(v("kA"), broad_))
        phase = phase_of(add(about(between("a", j)), mul(v("k2"), fine)))
        # how nearly it stands in a curtain: 1 in the middle of one, whatever was crossed on the way
        near = component(unit(vec3(let("ph", phase, leaf((1 / math.pi, {}, ("sin", "ph", 1.0)))), mul(dx, v("ss")), mul(DRAWN[0] + DRAWN[1] * min(x / DRAWN[2], 1.0), v("ww")))), "z")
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
    place = add(v("l0"), v(f"s{NEAR_AT}"), mul(v("kA"), v(f"a{NEAR_AT}")))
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
    return add(mul(2.3, front), mul(0.85, wake), mul(bloom, add(0.32, mul(1.10, powr(max_(high, 0.001), 7.0)))))


# Where the dance burns and where it rests, and how far it leans to rose or to blue: three slow fields
# over the whole of it. The mountains, the snow and the mist read the same three, so the land always
# has the colour of the sky over it. (scale, x, y, z), each (at t = 0, a second)
BURNS = (0.30, (12.2, 0.006), (5.5, 0.012), (0.0, -0.005))
ROSY = (0.33, (9.0, 0.009), (4.0, 0.010), (0.0, 0.0))
BLUES = (0.47, (0.0, 0.0), (14.0, 0.008), (3.0, 0.007))
# What the leaning does to red, green and blue: (how much of it there is, how strongly it follows). Then
# how much of the blue comes along wherever it leans to rose, and how much of the green comes back blue:
# snow is a little blue, and under green light without any blue in it, it would look like a lawn.
IN_THE_SKY = ((1.0, 1.15), (1.0, -0.80), (1.0, 1.5), 0.95, 0.0)
ON_THE_RANGE = ((0.36, 2.0), (0.95, -0.8), (0.78, 1.15), 1.05, 0.28)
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
    act = clamp(add(ACTS[0], mul(ACTS[1], field(BURNS))), ACTS[2], 1.9)
    far_ = clamp(sub(1.3, mul(1.0 / REACH, length_(r))))
    hue = mul(hush(high), sub(mul(add(1.0, answer(high)), add(leaning(field(ROSY), field(BLUES), IN_THE_SKY), vec3(*ROSE))), vec3(*ROSE)))
    # Light running through the needles: a slow swell that travels along the curtains and crosses the
    # whole sky in about a quarter of a minute.
    a_ = math.radians(AXIS)
    ax, az = math.cos(a_), math.sin(a_)
    swell = clamp(add(1.0, mul(SWELL * 1.9, noise_at(vec3(add(dot_(r, vec3(0.80 * ax, 0.0, 0.80 * az)), lin(4.0, -0.125)),
                                                         add(dot_(r, vec3(0.30 * az, 0.0, -0.30 * ax)), lin(2.0, 0.02)), lin(6.0, 0.035))))), 0.30, 2.0)
    body = mul(mul(GAIN, act, far_, swell, powr(max_(high, 0.02), -LOW)), tint(hue, add(vec3(*AIR), dance())))
    return let("r0", sub(v("k"), vec3(CROWN[0], 1.0, CROWN[1])), body)


# ---------------------------------------------------------------- the night behind it
def night():
    return add(vec3(0.0009, 0.0017, 0.0072), mul(powr(sub(1.001, mul(0.8, dy_)), 7.0), vec3(0.0015, 0.0075, 0.0130)))


def suns(cells, radius, density, steep, gain):
    """zone_deepening_math.stars() told in vectors, so that the place of a star is written out a fifth as often.
    Reads sv, the direction as the stars have it."""
    plane = mul(cells, powr(add(1.0, abs_(component(v("sv"), "y"))), -1.0), matrix_on(matrix([[1, 0, 0], [0, 0, 0], [0, 0, 1]]), v("sv")))
    key = dot_(v("cc"), add(vec3(1.9898, 0.0, 7.233), matrix_on(matrix([[0.2197, 0, 0.5713], [0, 0, 0], [0, 0, 0]]), v("cc"))))
    h = lambda k, ph: sub(1.0, abs_(sin_("key", k, ph)))
    at = add(vec3(0.15, 0.0, 0.15), mul(0.7, vec3(h(2.391, 1.7), 0.0, v("h3"))))
    reach = mul(length_(sub(sub(v("gg"), v("cc")), at)), add(1.0, abs_(component(v("sv"), "y"))), 1.0 / (cells * radius))
    kernel = powr(clamp(sub(1.0, mul(powr(add(1e-4, reach), 2.0), powr(add(1.0, mul(5.0, v("mag"))), -1.0))), 1e-5, 1.0), 2.0)   # never the log of nought
    colour = matrix_on(matrix([[0.80, 0.45, 0], [0.94, 0, 0], [1.22, -0.45, 0]]), vec3(1.0, v("h3"), 0.0))
    body = mul(clamp(mul(sub(v("h1"), density), 40.0)), let("mag", pow_(v("h1"), steep), mul(poly((0.18 * gain, {}), (0.95 * gain, {"mag": 1})), kernel)), colour)
    return let("gg", plane, let("cc", floor3(v("gg")), let("key", key, let("h1", h(3.171, 0.37), let("h3", h(1.733, 3.1), body)))))


def milky_way():
    """The river of stars. It stands up out of the land behind the great horn, leans over the lake and goes round
    with the rest: a haze of suns too many to part, dust in front of them, and as many of them as the eye can
    just tell. Reads sv."""
    at = lambda f, *c_: noise_at(add(mul(f, v("sv")), vec3(*c_)))
    off = add(dot_(v("sv"), vec3(*RIVER)), mul(0.050, at(2.6, 1.0, 2.0, 3.0)))
    grain = add(0.75, mul(0.75, at(6.3, 4.0, 1.0, 7.0)), mul(0.55, at(17.0, 2.0, 9.0, 1.0)), mul(0.50, at(52.0, 5.0, 2.0, 8.0)))
    # dust: a dark rift along the middle that frays into the bright cloud on both sides
    rift = add(v("off"), 0.012, mul(0.110, at(4.6, 9.0, 3.0, 1.0)), mul(0.045, at(13.0, 1.0, 6.0, 2.0)))
    dust = clamp(add(0.22, mul(0.9, at(7.7, 3.0, 8.0, 5.0)), mul(13.0, abs_(rift))), 0.06, 1.0)
    haze = let("o2", mul(-1.0, sq(v("off"))), matrix_on(matrix([[0.34, 1.25, 0], [0.50, 0.90, 0], [1.0, 0.85, 0]]),
                                                         vec3(leaf((1, {}, ("exp", "o2", 30.0, 0.0))), leaf((1, {}, ("exp", "o2", 190.0, 0.0))), 0.0)))
    near = mul(exp_of(-26.0, powr(add(1e-4, abs_(v("off"))), 2.0)), suns(170, 0.00060, 0.05, 7.0, 1.3))
    return let("off", off, add(near, mul(RIVER_GAIN, max_(grain, 0.04), dust, haze)))


STAR_EVERY, STAR_AT, STAR_RUNS = 37.0, 11.0, (-0.82, -0.57)   # seconds; the second it comes in; which way it runs, over the plan


def falling_star():
    """One in a while, over another place each time and gone in a second. Reads d and t."""
    ux, uz = STAR_RUNS
    since = poly((1, {"t": 1}), (-STAR_EVERY, {"tu": 1}), (-STAR_AT, {}))
    chance = lambda k, ph: sin_("tu", k, ph)
    from_ = lambda axis, at, by, k, ph: sub(mul(component(v("d"), axis), powr(max_(dy_, 0.05), -1.0)), add(at, mul(by, chance(k, ph))))
    ahead = let("qx", from_("x", 0.5, 0.9, 2.39, 0.4), let("qz", from_("z", -2.1, 0.5, 1.71, 2.0),
                vec3(poly((ux, {"qx": 1}), (uz, {"qz": 1}), (-2.4, {"si": 1})), poly((-uz, {"qx": 1}), (ux, {"qz": 1})), 0.0)))
    trail = let("ah", ahead, mul(clamp(mul(-60.0, component(v("ah"), "x"))), sq(clamp(add(1.0, mul(1.1, component(v("ah"), "x"))))),
                                 exp_of(-1.0, sq(mul(1 / 0.0042, component(v("ah"), "y"))))))
    return let("tu", component(floor3(vec3(mul(1 / STAR_EVERY, v("t")), 0.0, 0.0)), "x"),
               let("si", since, mul(2.2, clamp(mul(8.0, v("si"))), clamp(mul(2.5, sub(1.25, v("si")))), trail, vec3(0.85, 1.0, 0.95))))


def starlight():
    """The pole stands ahead of whoever arrives, 66 degrees up, and the stars go round it."""
    ti = math.radians(66 - 90)
    cr, sr = math.cos(ti), math.sin(ti)
    ca, sa = cos_("t", 0.0011), sin_("t", 0.0011)
    round_ = matrix([[ca, 0.0, mul(-1.0, sa)], [0.0, 1.0, 0.0], [sa, 0.0, ca]])
    return let("sv", matrix_on(round_, matrix_on(matrix([[1, 0, 0], [0, cr, sr], [0, -sr, cr]]), v("d"))),
               add(suns(34, 0.00115, 0.35, 34.0, 1.5), mul(0.75, suns(85, 0.00072, 0.20, 15.0, 0.8)), suns(11, 0.0021, 0.45, 9.0, 1.6), milky_way()))


def above():
    """Everything overhead, behind the land. Reads d, k, t, ag. Low down the air is too thick for the stars."""
    return add(night(), mul(clamp(mul(14.0, dy_)), add(starlight(), falling_star())), aurora())


# ---------------------------------------------------------------- its light on the land
def crown_light(at):
    """How strongly, and in what colour, it burns just now over a place of the plan."""
    here = lambda one: noise_at(add(mul(one[0], at), vec3(*[lin(*q) if q[1] else q[0] for q in one[1:]])))
    act = clamp(add(0.55, mul(1.25, here(BURNS))), 0.06, 1.9)
    called = add(1.0, mul(-0.5, clamp(mul(2.6, v("ag"))), clamp(mul(1.2, sub(5.6, v("ag"))))),
                 mul(1.6, clamp(mul(0.8, sub(v("ag"), 5.2))), exp_of(-0.24, max_(sub(v("ag"), 7.0), 0.0))))
    return mul(act, called, leaning(here(ROSY), here(BLUES), ON_THE_RANGE))


def film(light_, deepened=DEEPER):
    """Light to what a photograph keeps. Bright things roll off to white instead of clipping. And colours come
    out deeper than they went in, as on slide film, whose layers also run into one another a little: without
    that a strong magenta has no green left at all, and stands there flat, like paint."""
    grid = lambda along, across: matrix([[along if i == j else across for j in range(3)] for i in range(3)])
    # the limits are vectors because a vector held between two numbers does not compile
    deeper = {"op": 26, "children": [matrix_on(grid(1 + deepened * 2 / 3, -deepened / 3), light_), vec3(0.0, 0.0, 0.0), vec3(90.0, 90.0, 90.0)]}
    return pow_(sub(WHITE, pow_(add(WHITE, mul(0.25, matrix_on(grid(1 - 2 * BLEED, BLEED), deeper))), -4.0)), 0.5)


