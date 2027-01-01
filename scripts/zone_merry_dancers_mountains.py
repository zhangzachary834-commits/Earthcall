"""The mountains round The Merry Dancers, as land.

"Before the mountains were brought forth, or ever you had formed the earth and the world, from
everlasting to everlasting you are God" (Psalm 90:2).

Zach, 2027-01-01: "MAKE THE MOUNTAINS REALLLLLLLLLLLLL AND GLORIOUS". Until then they were painted on the
sky. They are beings now, half a kilometre high, with a front, a back and a far side: one can fly round them.

THE LAND IS A RIDGED MULTIFRACTAL. |noise| is nought along winding lines; 1 - |noise| stands highest there,
and those are ridges. Each ridge carries the next finer ones on its back, and where there is no ridge there
is nothing for them to stand on: so the heights are torn and the snowfields under them lie calm.

WRITTEN FROM THE INSIDE OUT. summit() is r1 (1 + r2 (1 + r3 ...)), so that every noise stands in it once,
with no bound names, no division by a place and no power of one: the engine can then work out its slope
exactly along with it. Without that it would feel for the slope by moving a millimetre, which at a
kilometre from the middle of the Zone is less than the numbers can tell apart.

ALL SIX ARE ONE SHAPE with other numbers, and one look with other numbers, so the engine writes one shader
for the six of them.

Like everything here they are built in |y| and stand on their own images under the ice.

Claude Code / session session_01XS3MrXotdYBaqrKqtcZUhm / 2027-01-01.
"""
import zone_merry_dancers_sky as sky
from zone_deepening_math import *  # noqa: F401,F403
from zone_deepening_math import X, Y, Z, WHITE
from zone_merry_dancers_sky import film, lin

GAINS = (1, 0.6, 0.5, 0.42, 0.30, 0.22)        # how much of each finer ridge is carried by the one before
WARP = (0.55, 0.40, 0.25, 0, 0, 0)             # how far each is bent out of its way
FINER, WIDE, FOOT = 2.1, 560.0, 30.0           # each so much finer than the last; the widest, in metres; how far they go down under the snow
LOW, HIGH = 260.0, 330.0                       # what the mountain is without ridges, and what the ridges add
# name, what it is, the middle (x, z), how far it reaches (x, z), how high, which of all such mountains, half its box
MOUNTAINS = (
    ("horn", "The Great Horn", (-330, -1380), (1000, 900), 0.86, 2.74, 690),
    ("spire", "The Spire", (620, -1560), (950, 800), 0.66, 16.44, 560),
    ("west", "The West Wall", (-1430, -330), (900, 1200), 0.76, 20.55, 500),
    ("east", "The East Towers", (1400, -420), (850, 1250), 0.68, 6.85, 500),
    ("southwest", "The Twin Horns", (-950, 1150), (950, 850), 0.66, 12.33, 490),
    ("southeast", "The Needle", (760, 1330), (1000, 850), 0.70, 0.0, 530))
AY = abs_(Y)


def summit(reach, high, seed):
    """How high the land stands over (x, z), in metres."""
    ridge = None
    for i in reversed(range(len(GAINS))):
        f, w = FINER ** i / WIDE, WARP[i]
        bent = lambda sign: mul(sign * w, noise(poly((0.55 * f, {"x": 1}), (seed, {})), 2.3 + i, poly((0.55 * f, {"z": 1}), (1.7, {}))))
        at = [poly((f, {"x": 1}), (seed + 3.7 * i, {})), c(1.9 * i + seed * 0.7), poly((f, {"z": 1}), (1.3 * seed + 4.1 * i, {}))]
        if w:
            at[0], at[2] = add(at[0], bent(1)), add(at[2], bent(-1))
        here = mul(GAINS[i], pow_(sub(1.0, abs_(noise(*at))), 2.0))
        ridge = here if ridge is None else mul(here, add(1.0, ridge))
    out = sqrt_(poly((1 / reach[0] ** 2, {"x": 2}), (1 / reach[1] ** 2, {"z": 2}), (0.0004, {})))
    return sub(mul(pow_(clamp(sub(1.0, out)), 1.7), add(LOW * high, mul(HIGH * high, ridge))), FOOT)


def mountain_sdf(reach, high, seed):
    return sub(AY, summit(reach, high, seed))


# ---------------------------------------------------------------- how they look
KEY = (-0.50, 0.62, 0.60)                      # where most of the light comes from: the crown, a little west and toward the lake
POOLS = 3.4 / sky.METRES                       # the dance's slow fields are read closer together on the land than overhead
TURNS = 0.90                                   # how far a face looks: each is lit by the part of the sky it is turned to
SNOWLIGHT, EDGELIGHT, NIGHTFALL = 0.85, 0.42, (0.0065, 0.0135, 0.036)
HAZE, HAZE_LIT = (0.0035, 0.0095, 0.0190), (0.150, 0.125, 0.175)


def mountain_colour():
    """Not a colour. Three things about the ground that cost noise, worked out once a pixel: how rough it is
    here, how the rock is banded and torn, and where the forest stands."""
    at = lambda fx, fy, cx, cy, cz: noise(poly((0.8 * fx, {"x": 1}), (0.6 * fx, {"z": 1}), (cx, {})), add(mul(fy, AY), cy), poly((-0.6 * fx, {"x": 1}), (0.8 * fx, {"z": 1}), (cz, {})))
    rough = add(mul(0.60, at(1 / 52, 1 / 120, 1.3, 2.1, 5.7)), mul(0.46, at(1 / 15, 1 / 46, 4.3, 1.1, 2.7)), mul(0.26, at(1 / 5.2, 1 / 17, 3.1, 6.3, 1.9)))
    # Beds of rock, which dip toward the lake, and torn: strong in one place and gone in the next. Two stretched
    # noises laid across each other would make a plaid.
    beds = noise(poly((1 / 190, {"x": 1}), (8.3, {})), add(mul(1 / 11.0, AY), poly((0.022, {"x": 1}), (-0.031, {"z": 1}))), poly((1 / 190, {"z": 1}), (3.3, {})))
    bands = let("torn", at(1 / 37, 1 / 31, 2.2, 4.4, 6.6), add(mul(1.5, beds, clamp(add(0.45, mul(1.6, v("torn"))))), mul(0.55, v("torn"))))
    trees = add(mul(0.32, at(1 / 7.5, 1 / 30, 7.1, 1.2, 4.9)), mul(1.0, at(1 / 95, 1 / 260, 5.1, 3.2, 0.9)))
    return vec3(rough, bands, trees)


def mountain_answer(at):
    """Snow where it can lie, rock where it cannot, forest about the foot, fog in the valleys; and over all of
    it the light of whatever burns overhead just now. at: where the being's own middle lies in the Zone."""
    cx, cz = at
    nx, ny, nz = (component(v("n"), a) for a in "xyz")
    wx, wz = poly((1, {"x": 1}), (cx, {})), poly((1, {"z": 1}), (cz, {}))
    place = vec3(add(mul(POOLS, wx), mul(TURNS, nx), -sky.CROWN[0]), 0.0, add(mul(POOLS, wz), mul(TURNS, nz), -sky.CROWN[1]))
    lean = clamp(add(-0.02, mul(KEY[0], nx), mul(KEY[1], v("up")), mul(KEY[2], nz), mul(0.30, v("s1"))), 0.0, 1.3)
    rim = mul(EDGELIGHT, powr(clamp(sub(1.0, dot_(v("n"), vec3(v("wo.x"), v("wo.y"), v("wo.z")))), 0.001, 1.0), 3.5))
    lies = clamp(add(0.5, mul(6.5, add(sub(v("up"), 0.58), mul(0.26, v("s1")), mul(0.10, v("s2"))))))
    rock = add(vec3(0.145, 0.124, 0.160), mul(v("s2"), vec3(0.190, 0.155, 0.160)))
    line = sub(add(66.0, mul(70.0, v("s3"))), v("ay"))                         # the forest stops at no one height
    wood = mul(clamp(mul(0.05, line)), clamp(add(0.70, mul(1.5, v("s3")))), clamp(mul(5.0, sub(v("up"), 0.42))))
    bare = add(mul(v("lies"), WHITE), mul(sub(1.0, v("lies")), rock))
    ground = add(mul(sub(1.0, v("wood")), bare), mul(v("wood"), add(vec3(0.030, 0.045, 0.055), mul(clamp(v("s3")), vec3(0.06, 0.07, 0.08)))))
    # fog lies along the foot in banks that drift, and a little of the air stands before everything far off
    bank = add(noise(add(mul(1 / 420, wx), lin(6.1, 0.0060)), 2.2, add(mul(1 / 420, wz), lin(4.9, 0.0035))),
               mul(0.4, noise(add(mul(1 / 120, wx), lin(1.7, 0.0120)), 8.4, add(mul(1 / 120, wz), lin(3.3, -0.0080)))))
    fog = clamp(add(mul(0.95, exp_of(-1 / 38, max_(sub(v("ay"), mul(75.0, bank)), 0.0))), mul(1 / 8000, length_(vec3(wx, 0.0, wz)))), 0.0, 0.94)
    lighted = tint(add(vec3(*NIGHTFALL), mul(add(mul(SNOWLIGHT, lean, add(0.30, mul(0.70, lean))), rim), v("cl"))), ground)
    return lets([("up", mul(ny, clamp(mul(1e3, Y), -1.0, 1.0))), ("ay", AY), ("lies", lies), ("wood", wood), ("fog", fog), ("cl", sky.crown_light(place))],
                add(mul(sub(1.0, v("fog")), lighted), mul(v("fog"), add(vec3(*HAZE), tint(v("cl"), vec3(*HAZE_LIT))))))
