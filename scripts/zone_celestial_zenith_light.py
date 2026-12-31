"""The light of Celestial Zenith: what its heaven is, and how each thing in it answers.

"Until the day dawns and the morning star rises in your hearts" (2 Peter 1:19). The hour is
the one before sunrise. The Morning Star stands over the altar, the Milky Way is still up, and
gold is coming along one side of the sky. "And I saw what appeared to be a sea of glass mingled
with fire" (Revelation 15:2).

Zach, 2026-12-31: "NOW PICK ONE OF THE ZONES U WOKRED ON EARLIER AND MAKE THEM LOOK EVEN
BETTER". The choice of this Zone, the hour, and the design are this session's.

HOW A BEING ANSWERS. A Material may carry environmentResponseExpr: the colour it gives back, as a
function of where on it (p, x, y, z in its own frame), which way it faces (n, in the world), which
way the eye is (wo, from the surface to the eye, in the world), its own colour (surfaceColor) and
the light standing near it (environmentRadiance). So gold here has no gold paint on it. It works
out which way a mirror at that place would look, asks what the sky is in that direction, and
returns that, tinted. The sky it asks is air() below, the same sky the dome shows.

For whoever changes this next:

  * A Let is written out in full wherever it is used, so an answer grows quickly. What an answer
    needs in many places is worked out in the colour instead, which is evaluated once for each
    point and arrives by name. That is why the ring's, bands', stones' and crystals' "colours"
    below are three numbers and not a pigment. The whole Zone's shaders take gigabytes to compile
    if this is forgotten.
  * Pow is told apart as scalar or vector by looking at its base. Never put a name bound to a
    vector inside film(); build the vector there from numbers, as HUE and NEAR are.
  * An answer binds no clock. A light's colour does, so near_light() tells the glass the time.
  * A light arrives as its colour times its intensity times its ambient, over 0.2.
  * A drawn ray stops up to a thousandth of its length short of a surface. Anything that must
    know it is on the floor, or on a stone, has to allow for that.
  * What a see-through being gives back is added in full; only what lies behind it is dimmed.

Claude Code / session session_01XS3MrXotdYBaqrKqtcZUhm / 2026-12-31.
"""
from zone_deepening_math import *  # noqa: F401,F403
from zone_deepening_math import X, Y, Z, T, P, WHITE

STAR_Y = 34.0                             # the Morning Star, straight up from the altar
ORB_R, ORB_Y = 20.0, 12.0                 # where the Zone's own twelve lights already are
STONE_TOP = 10.0                          # the twelve stones stand from the floor to here
LAMP_BLUE, LAMP_ROSE = (0.22, 0.62, 1.15), (1.15, 0.32, 0.78)
GOLD = (1.0, 0.56, 0.12)                  # what gold does to white light
STAR_BLUE, STAR_ROSE = (0.16, 0.52, 1.0), (1.0, 0.22, 0.58)
WAVE = 1.1                                # radians a second, outward over the glass

# The Zone alternates its lights every thirty degrees, blue at 0 and rose at 30, so the nearer
# set of six arms names the colour.
BLUE_ARM = lambda x, z: max_(x, add(mul(0.5, x), mul(0.8660254, z)))           # outward along 0, 60 ...
ROSE_ARM = lambda x, z: max_(z, add(mul(0.8660254, x), mul(0.5, z)))           # outward along 30, 90 ...


def lamp_colour():
    """The nearest light's colour. Reads "blue" and "rose", the two arms, bound by the caller."""
    return let("m", clamp(add(0.5, mul(10.0, sub(v("blue"), v("rose"))))),
               add(vec3(*LAMP_ROSE), mul(v("m"), vec3(*[a - b for a, b in zip(LAMP_BLUE, LAMP_ROSE)]))))


# ---------------------------------------------------------------- vocabulary
def leaf(*terms):
    """One ScalarForm: a sum of coefficient * product(var^power) * product(sin | cos | exp).
    leaf((2, {"a": 1}, ("exp", "b", -3))) = 2 a exp(-3 b)."""
    kinds = {"sin": 0, "cos": 1, "exp": 2}
    out = []
    for k, factors, *trans in terms:
        one = {"c": float(k), "factors": {a: float(b) for a, b in factors.items()}}
        if trans:
            one["trans"] = [{"kind": kinds[q[0]], "var": q[1], "scale": float(q[2]), "shift": float(q[3]) if len(q) > 3 else 0.0} for q in trans]
        out.append(one)
    return {"op": 0, "scalarForm": {"terms": out}}


def tint(a, b):
    """Component by component."""
    return {"op": 9, "children": [a, b]}


def at(field, place):
    """A field read somewhere else than here."""
    return {"op": 17, "children": [field, place]}


def askew(f, *axes):
    """Noise read on axes that lie along nothing in the Zone, for specks: they thin out and crowd along
    the noise's own grid, and on a stone that stands square to it they line up in rows. Each axis is
    a list of (coefficient, name)."""
    turned = ((0.36, 0.48, -0.80), (-0.80, 0.60, 0.0), (0.48, 0.64, 0.60))
    return noise(*[poly(*[(f * r * k, {name: 1}) for r, axis in zip(row, axes) if r for k, name in axis]) for row in turned])


def lets(pairs, x):
    for name, value in reversed(pairs):
        x = let(name, value, x)
    return x


HUE = vec3(v("hr"), v("hg"), v("hb"))            # the being's own colour, and the light standing near it,
NEAR = vec3(v("er"), v("eg"), v("eb"))           # as numbers


def names(x, out=None):
    """Every name an expression reads."""
    out = set() if out is None else out
    if isinstance(x, dict):
        if x.get("op") == 1:
            out.add(x["var"])
        for t in x.get("scalarForm", {}).get("terms", []):
            out.update(t.get("factors", {}))
            out.update(q["var"] for q in t.get("trans", []))
        for child in x.get("children", []):
            names(child, out)
    return out


def spelled(x):
    """Bind the numbers behind HUE and NEAR where x reads them."""
    used = names(x)
    for value, tag in (("surfaceColor", "h"), ("environmentRadiance", "e")):
        for axis, ch in (("x", "r"), ("y", "g"), ("z", "b")):
            if tag + ch in used:
                x = let(tag + ch, component(v(value), axis), x)
    return x


POWER = 80                                # what one power weighs against a multiplication; measured by compiling


def plainly(x):
    """The same expression with squares and cubes written as products wherever that is shorter. The
    engine answers a power with a function of seven branches, written into the shader at each use,
    and an answer holds hundreds of them. A product writes its base again instead, along with
    everything the names in it stand for, so each is weighed."""
    return _plain(x, {})[0]


def _plain(x, names):
    """x written plainly, and how many operations it is once every name in it is written out."""
    op, few = x.get("op"), lambda e: e in (2, 3)
    if op == 1:
        return x, names.get(x["var"], 1)
    if op == 0:
        whole, parts, cost = [], [], 0
        for t in x["scalarForm"]["terms"]:
            out = [a for a, e in t["factors"].items() if few(e) and (e - 1) * (names.get(a, 1) + 1) < POWER]
            cost += 1 + sum((int(e) if a in out else 1) * (names.get(a, 1) + 1) + (0 if e == 1 or a in out else POWER) for a, e in t["factors"].items())
            cost += sum(names.get(q["var"], 1) + 4 for q in t.get("trans", []))
            if out:
                once = {"op": 0, "scalarForm": {"terms": [{**t, "factors": {a: 1.0 if a in out else e for a, e in t["factors"].items()}}]}}
                parts.append(mul(once, *[v(a) for a in out for _ in range(int(t["factors"][a]) - 1)]))
            else:
                whole.append(t)
        rest = [{"op": 0, "scalarForm": {"terms": whole}}] if whole else []
        return (add(*rest, *parts) if len(rest + parts) > 1 else (rest + parts)[0]) if parts else x, cost
    if op in (41, 17):                                                # a name for its value, or somewhere else for p
        first = 0 if op == 41 else 1
        value, weighs = _plain(x["children"][first], names)
        inner, cost = _plain(x["children"][1 - first], {**names, **({x["var"]: weighs} if op == 41 else dict.fromkeys(("p", "x", "y", "z"), weighs))})
        return {**x, "children": [value, inner] if op == 41 else [inner, value]}, cost
    if "children" not in x:
        return x, 1
    done = [_plain(q, names) for q in x["children"]]
    kids, costs = [q[0] for q in done], [q[1] for q in done]
    if op == 24:
        e = kids[1].get("scalarForm", {}).get("terms", [{}])
        e = e[0].get("c") if len(e) == 1 and not e[0].get("factors") and not e[0].get("trans") else None
        if few(e) and (e - 1) * costs[0] < POWER and not is_vector(kids[0]):
            return mul(*[kids[0]] * int(e)), int(e) * (costs[0] + 1)
        return {**x, "children": kids}, costs[0] + POWER
    return {**x, "children": kids}, sum(costs) + 1 + (costs[1] if op == 23 else 0)          # a divisor is written twice


def is_vector(x):
    if x.get("op") == 1:
        return x["var"] in ("p", "n", "wo", "surfaceColor", "environmentRadiance")
    if x.get("op") == 41:
        return is_vector(x["children"][1])
    return x.get("op") in (2, 9) or (x.get("op") in (4, 5, 6, 20, 21, 24, 25, 26) and any(is_vector(q) for q in x["children"]))


def film(light_):
    """Light to what a photograph keeps: bright things roll off to white instead of clipping, and
    the darks stay deep. Written as 1 - (1 + L/4)^-4, so that L is written once and not three times."""
    return pow_(sub(WHITE, pow_(add(WHITE, mul(0.25, light_)), -4.0)), 0.62)


def guarded(*pieces):
    """(where this is at most zero, or None; value) ... : the first that holds is the only one worked out."""
    return {"input": "x", "pieces": [dict({"mathNode": value}, **({} if where is None else {"where": where})) for where, value in pieces]}


# ---------------------------------------------------------------- the sky before sunrise
NIGHT = (0.0008, 0.0026, 0.0145)


def air(e, w):
    """Clear sky before sunrise: gold at the horizon, then scarlet, purple and blue, the colours of
    the tabernacle's curtains (Exodus 26:1). e: |height|, 0 to 1. w: 1 toward the dawn, 0 away from it.
    Each glow reaches higher than the one before and is bluer. If a red one reaches as high as the
    blue, the two make mud."""
    glow_ = lambda k, depth, toward, rgb: mul(leaf((k, {w: toward} if toward else {}, ("exp", e, -1.0 / depth))), vec3(*rgb))
    return add(vec3(*NIGHT),
               glow_(1.90, 0.018, 10.0, (1.0, 0.15, 0.02)),
               glow_(1.40, 0.055, 7.0, (1.0, 0.37, 0.045)),
               glow_(0.44, 0.095, 5.0, (1.0, 0.27, 0.15)),
               glow_(0.19, 0.145, 3.2, (0.95, 0.10, 0.42)),
               glow_(0.18, 0.240, 2.4, (0.36, 0.08, 1.0)),
               glow_(0.16, 0.460, 1.0, (0.03, 0.15, 1.0)),
               glow_(0.040, 0.115, 0.0, (0.40, 0.15, 1.0)))


def sunward(w):
    """Where the sun will come up: a round glow and a wide one."""
    return add(leaf((1.30, {}, ("exp", w, 170.0, -170.0))), leaf((0.13, {}, ("exp", w, 60.0, -60.0))))


DAWN = vec3(1.0, 0.44, 0.09)


def galaxy(theta=-40.0, tilt=-34.0, heart=33.0):
    """The Milky Way on a leaning great circle: a broad glow, a warm heart, the long dark rift down
    its middle, and two colours of nebula. theta is where it meets the horizon, measured from the
    dawn; heart is how high along it the brightest part stands. Reads sx, sy, sz, a direction."""
    cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    along = lambda d: poly((d[0], {"sx": 1}), (d[1], {"sy": 1}), (d[2], {"sz": 1}))
    th, be, ce = math.radians(theta), math.radians(tilt), math.radians(heart)
    u = (math.sin(th), 0.0, -math.cos(th))
    g = (math.cos(be) * math.cos(th), math.sin(be), math.cos(be) * math.sin(th))
    up = cross(u, g)
    up = tuple(-q for q in up) if up[1] < 0 else up
    core = tuple(math.cos(ce) * a + math.sin(ce) * b for a, b in zip(u, up))

    def wave(f, shift, **push):
        """Each octave is read where the slower ones have pushed it, which is what makes smoke of it."""
        return noise_at(add(mul(f, vec3(v("sx"), v("sy"), v("sz"))), vec3(*shift), *[mul(v(m), vec3(*w)) for m, w in push.items()]))

    octaves = [("n1", wave(2.4, (3.1, 0, 0))),
               ("n2", wave(5.6, (7.7, 7.7, 7.7), n1=(0.9, -0.7, 0.6))),
               ("n3", wave(12.5, (1.3, 1.3, 1.3), n1=(0.8, 0.0, -0.8), n2=(0.9, 0.9, -0.7))),
               ("n4", wave(28.0, (4.1, 4.1, 4.1), n2=(1.2, 0.0, 1.2), n3=(0.9, -1.0, 0.0))),
               ("n5", wave(64.0, (9.2, 9.2, 9.2), n3=(1.4, 0.0, -1.4), n4=(0.0, 1.2, 0.0)))] + [(f"a{i}", abs_(v(f"n{i}"))) for i in (2, 3, 4)]
    # cloud is soft, each octave half the one before; dust is tendrils, which run where a slower wave crosses zero
    cloud = poly((0.95, {"n1": 1}), (0.62, {"n2": 1}), (0.30, {"n3": 1}), (0.17, {"n4": 1}), (0.09, {"n5": 1}))
    tendrils = poly((-0.45, {"n1": 1}), (-1.05, {"a2": 1}), (-0.72, {"a3": 1}), (-0.38, {"a4": 1}), (0.16, {"n4": 1}), (0.20, {"n5": 1}), (0.345, {}))
    disc = let("b2", sq(add(v("b"), mul(0.045, v("n1")))), add(exp_("b2", -1 / 0.095 ** 2, 0, 0.80), exp_("b2", -1 / 0.27 ** 2, 0, 0.16)))
    bulge = let("b2", sq(v("b")), leaf((1.0, {}, ("exp", "c_", 9.0, -9.0), ("exp", "b2", -1 / 0.15 ** 2))))
    rift = abs_(add(v("b"), 0.012, mul(0.060, v("n1")), mul(0.045, v("n2"))))
    dust = mul(clamp(add(0.62, mul(1.25, v("df")), mul(-5.4, v("lane"))), 0, 1.5), poly((0.50, {}), (0.80, {"long": 1})))
    left = pow_(vec3(math.exp(-1.35), math.exp(-1.95), math.exp(-2.70)), v("dust"))          # dust takes blue first
    glow_ = mul(let("q", mul(1.45, v("fb")), exp_("q")),
                add(mul(v("disc"), poly((0.16, {}), (0.62, {"long": 1})), add(vec3(0.32, 0.36, 1.25), mul(v("long"), vec3(0.66, 0.22, -0.28)))),
                    mul(1.60, v("bulge"), vec3(1.0, 0.46, 0.27))))
    nebulae = mul(v("disc"), add(mul(pow_(clamp(poly((2.6, {"n3": 1}), (1.7, {"n4": 1}), (0.9, {"n1": 1}), (-1.02, {}))), 2.0), vec3(1.0, 0.16, 0.42)),
                                 mul(pow_(clamp(poly((-2.4, {"n2": 1}), (1.6, {"n4": 1}), (0.8, {"n1": 1}), (-0.90, {}))), 2.0), vec3(0.10, 0.55, 0.95))))
    # in the river there are more stars than sky: one in every cell of a fine net, dimmed and reddened where the dust is
    crowd = mul(starfield(430.0, 0.00055, -0.02, 6.0, 1.0), add(0.05, mul(1.7, v("disc")), mul(1.3, v("bulge"))))
    return lets([("b", along(g)), ("c_", along(core))] + octaves + [
                ("fb", cloud), ("df", tendrils), ("disc", disc), ("long", pow_(poly((0.5, {}), (0.5, {"c_": 1})), 2.4)), ("bulge", bulge), ("lane", rift), ("dust", dust)],
                add(tint(add(mul(0.60, glow_), mul(1.15, crowd)), left), mul(0.170, nebulae)))


def starfield(cells, radius, density=0.30, steep=26.0, gain=1.0):
    """stars(), with a hash that also bends along its columns. Without that, here and there a
    whole column of the net comes out alike and shows as a dotted line."""
    body = stars(cells, radius, density, steep, gain)
    x = body
    while x.get("var") != "key":
        x = x["children"][1]
    x["children"][0]["scalarForm"]["terms"].append({"c": 0.3371, "factors": {"cz": 2.0}})
    return body


def great_stars(cells, core, density, gain):
    """The few stars bright enough to have a colour, a glow and a glint."""
    key = poly((1.9898, {"cx": 1}), (7.233, {"cz": 1}), (0.5713, {"cx": 1, "cz": 1}), (0.2197, {"cx": 2}), (0.3371, {"cz": 2}))
    h = lambda k, ph: sub(1.0, abs_(sin_("key", k, ph)))
    inv = 1.0 / (cells * core)
    cell = lambda a: component(floor3(vec3(v(a), 0.0, 0.0)), "x")
    off = lambda a, i, hh: mul(sub(sub(v(a), v(i)), poly((0.28, {}), (0.44, {hh: 1}))), v("lift"), inv)          # in core radii
    needle = lambda a, b: mul(div(0.50, poly((1, {}), (9.0, {a: 2}))), div(1.0, poly((1, {}), (0.10, {b: 2}))))
    edge = clamp(sub(1.0, mul(v("r2"), (4.3 * core * cells) ** 2)))
    shape = add(exp_("r2", -0.9, 0, 3.6), mul(div(0.55, poly((1, {}), (0.55, {"r2": 1}))), 1.0), mul(0.75, add(needle("oz", "ox"), needle("ox", "oz"))))
    colour = add(mul(sub(1.0, v("h3")), vec3(1.0, 0.70, 0.45)), mul(v("h3"), vec3(0.62, 0.78, 1.15)))
    return lets([("lift", add(1.0, abs_(v("sy")))), ("gx", mul(div(v("sx"), v("lift")), cells)), ("gz", mul(div(v("sz"), v("lift")), cells)),
                 ("cx", cell("gx")), ("cz", cell("gz")), ("key", key), ("h1", h(3.171, 0.37)), ("h2", h(2.391, 1.7)), ("h3", h(1.733, 3.1)),
                 ("ox", off("gx", "cx", "h2")), ("oz", off("gz", "cz", "h3")), ("r2", poly((1, {"ox": 2}), (1, {"oz": 2}))),
                 ("lit", clamp(mul(sub(v("h1"), density), 1.0 / (1.0 - density))))],
                mul(gain, mul(v("lit"), v("lit")), sq(edge), shape, colour))


def heavens(radius):
    """The dome's colour: what lies beyond the air. |height|, so that below the horizon it is what still water would show."""
    k = 1.0 / radius
    return lets([("sx", poly((k, {"x": 1}))), ("sy", abs_(poly((k, {"y": 1})))), ("sz", poly((k, {"z": 1})))],
                add(galaxy(), starfield(250.0, 0.00072, 0.05, 11.0, 0.55), mul(1.1, starfield(104.0, 0.00100, 0.55, 14.0, 1.2)), great_stars(15.0, 0.00090, 0.80, 1.0)))


def heavens_light():
    """What the dome gives the eye: the stars through the air, and the air itself. It is read by the
    direction the eye looks, so when the dome turns the stars go round and the dawn stays."""
    gain = add(1.0, mul(v("down"), sub(leaf((0.30, {}), (0.70, {"up": 4})), 1.0)))              # the glass sea gives back less, looked down into
    clear = mul(sq(sub(1.0, exp_("e", -4.2))), sub(1.0, leaf((0.90, {"w": 5}, ("exp", "e", -2.3)))))
    fan = let("h", sqrt_(poly((1, {"wo.x": 2}), (1, {"e": 2}), (1e-6, {}))), noise(mul(2.6, div(v("wo.x"), v("h"))), mul(2.6, div(v("e"), v("h"))), 4.0))
    rays = mul(leaf((0.17, {}, ("exp", "w", 14.0, -14.0), ("exp", "e", -2.2))), clamp(add(0.10, mul(1.5, v("fan"))), 0, 1), vec3(1.0, 0.32, 0.28))
    # high thin cloud, seen in perspective, lit from beneath by a sun not yet up
    veil = noise(poly((-0.30, {"wo.x": 1, "s": 1}), (1.7, {}), (2.5, {"er": 1})), 0.4, poly((-1.25, {"wo.z": 1, "s": 1})))
    veil2 = noise(poly((-0.9, {"wo.x": 1, "s": 1}), (0.8, {"veil": 1})), 3.1, poly((-3.4, {"wo.z": 1, "s": 1})))
    veil3 = noise(poly((-2.3, {"wo.x": 1, "s": 1}), (1.3, {"veil2": 1})), 5.3, poly((-9.5, {"wo.z": 1, "s": 1})))
    cirrus = mul(clamp(add(-0.10, mul(1.25, v("veil")), mul(0.6, v("veil2")), mul(0.35, v("veil3")))), clamp(mul(16.0, sub(v("e"), 0.03))),
                 clamp(mul(5.0, sub(0.41, v("e")))), leaf((1.0, {}, ("exp", "e", -5.0))),
                 add(mul(leaf((1.35, {"w": 7})), vec3(1.0, 0.24, 0.08)), mul(leaf((0.20, {"w": 1.5})), vec3(0.90, 0.20, 0.55))))
    # wo runs from the sky to the eye, so the eye looks along -wo, and the dawn is at -z
    first = [("e", abs_(v("wo.y"))), ("w", poly((0.5, {}), (0.5, {"wo.z": 1}))), ("down", clamp(mul(v("wo.y"), 800.0))), ("up", sub(1.0, v("e"))),
             ("gain", gain), ("clear", clear), ("fan", fan)]
    whole = lambda *more: film(mul(v("gain"), add(air("e", "w"), mul(v("clear"), HUE), mul(sunward("w"), DAWN), rays, *more)))
    clouded = lets(first + [("s", div(1.0, add(v("e"), 0.055))), ("veil", veil), ("veil2", veil2), ("veil3", veil3)], whole(cirrus))
    return guarded((sub(0.42, abs_(v("wo.y"))), spelled(lets(first, whole()))), (None, spelled(clouded)))


# ---------------------------------------------------------------- how anything polished sees
def seen_in(rx="rx", ry="ry", rz="rz", under=0.55, turn=None, lift=None, lamps=0.0, high=0.14):
    """The sky a polished thing gives back, by the direction it looks in. Below the horizon is the
    glass sea, which is the same sky again, dimmer. lamps > 0 adds the circle of twelve stones and
    their lights, for whatever stands inside it; high is how high they look from there."""
    dir_y = v(ry) if lift is None else add(v(ry), lift)
    dir_w = poly((0.5, {}), (-0.5, {rz: 1})) if turn is None else add(poly((0.5, {}), (-0.5, {rz: 1})), mul(turn, v(rx)))
    light_ = add(air("se", "sw"), mul(sunward("sw"), DAWN), mul(leaf((0.016, {}), (-0.016, {}, ("exp", "se", -4.0))), vec3(0.75, 0.80, 1.0)))
    if lamps:
        # cos 6 phi is 1 toward a blue light and -1 toward a rose one
        c2 = mul(poly((1, {rx: 2}), (-1, {rz: 2})), div(1.0, poly((1, {rx: 2}), (1, {rz: 2}), (1e-4, {}))))
        half = lambda k: [0.5 * (a + k * b) for a, b in zip(LAMP_BLUE, LAMP_ROSE)]
        stones = mul(leaf((0.85, {"c6": 8})), clamp(mul(9.0, sub(0.5 * high + 0.09, abs_(add(v("le"), 0.5 * high - 0.01))))))
        light_ = lets([("c2", c2), ("c6", poly((4, {"c2": 3}), (-3, {"c2": 1}))), ("le", sub(dir_y, high))],
                      add(mul(sub(1.0, stones), light_),
                          mul(lamps, let("l2", sq(v("le")), leaf((2.6, {"c6": 10}, ("exp", "l2", -230.0)), (0.10, {}, ("exp", "l2", -30.0)))),
                              add(vec3(*[0.25 + q for q in half(1)]), mul(v("c6"), vec3(*half(-1)))))))
    return lets([("se", abs_(dir_y)), ("sw", clamp(dir_w))], mul(add(under, mul(1.0 - under, clamp(add(0.5, mul(14.0, v(ry)))))), light_))


def looking(body, side=None):
    """Bind nv, the cosine to the eye; Nx Ny Nz, the way the surface faces; and rx ry rz, the way a
    mirror here would look. side turns a reflection back over the glass, so it answers as its
    original would: -1 for a being under the floor, or an expression that is 1 above it and -1 below."""
    turned = lambda a: a if side is None else mul(side, a)
    return spelled(lets([("nv", max_(dot_(v("n"), vec3(v("wo.x"), v("wo.y"), v("wo.z"))), 0.001)),
                         ("Nx", component(v("n"), "x")), ("Ny", turned(component(v("n"), "y"))), ("Nz", component(v("n"), "z"))]
                        + ([] if side is None else [("wo.y", turned(v("wo.y")))])
                        + [("r" + a, poly((2, {"nv": 1, "N" + a: 1}), (-1, {"wo." + a: 1}))) for a in "xyz"], body))


def fresnel(f0):
    return add(f0, mul(1.0 - f0, pow_(sub(1.0, v("nv")), 5.0)))


IN_GLASS = let("gu", sub(1.0, abs_(v("wo.y"))), leaf((0.30, {}), (0.70, {"gu": 4})))        # what the floor gives back, by angle


def twelvefold(x, y):
    """Bind c2 and s2, twice the angle about the being's own axis; give back cosine and sine of twelve times it."""
    return ([("ir2", div(1.0, poly((1, {x: 2}), (1, {y: 2})))), ("c2", mul(poly((1, {x: 2}), (-1, {y: 2})), v("ir2"))), ("s2", mul(poly((2, {x: 1, y: 1})), v("ir2")))],
            COS_6, mul(v("s2"), SIN_6))


COS_6 = poly((32, {"c2": 6}), (-48, {"c2": 4}), (18, {"c2": 2}), (-1, {}))                  # cos 6a from cos a
SIN_6 = poly((32, {"c2": 5}), (-32, {"c2": 3}), (6, {"c2": 1}))                             # sin 6a over sin a


# ---------------------------------------------------------------- gold: the ring, the bindings, the three circles
def gold_glow(lamps=1.3, **ornament):
    """Polished gold. It has no colour of its own to show, only what it does to the light it returns,
    so it lives by contrast: the star overhead lays a broad light on it, and little else is added.
    A flat light of its own is what turns gold into brown paint."""
    return add(tint(vec3(*GOLD), mul(4.0, seen_in(lamps=lamps, **ornament))), mul(starlight(), vec3(1.0, 0.59, 0.15)),
               mul(add(0.022, mul(0.105, sq(poly((0.5, {}), (0.5, {"Ny": 1})))), mul(0.60, pow_(sub(1.0, v("nv")), 2.6))), vec3(1.0, 0.49, 0.11)),
               tint(vec3(0.28, 0.145, 0.02), NEAR))


def starlight(ry="ry"):
    """The Morning Star in anything polished: overhead, and again in the glass below."""
    return add(let("up", max_(v(ry), 0.0), leaf((5.0, {"up": 60}), (2.4, {"up": 1.8}))), let("dn", max_(sub(0.0, v(ry)), 0.0), leaf((2.2, {"dn": 70}), (0.42, {"dn": 3}))))


def gold_light(gain=None, side=None, **ornament):
    glow_ = gold_glow(**ornament)
    return looking(film(glow_ if gain is None else mul(gain, glow_)), side)


def ring_pattern():
    """red: how the ring's twisted flutes turn the light. green: how far the nearest jewel is. blue:
    which light that jewel is kin to."""
    base, c12, s12 = twelvefold("x", "y")
    # cosine and sine about the tube; held to that, so that this gold can be put on other things too
    k = clamp(mul(2.0, sub(sqrt_(poly((1, {"x": 2}), (1, {"y": 2}))), 6.0)), -1.0, 1.0)
    twist = lets([("tk", k), ("tq", clamp(poly((2, {"z": 1})), -1.0, 1.0))], add(mul(c12, poly((4, {"tk": 3}), (-3, {"tk": 1}))), mul(s12, poly((3, {"tq": 1}), (-4, {"tq": 3})))))
    d2 = add(sq(mul(0.5, s12)), sq(mul(0.5, k)), mul(4.0, clamp(add(0.2, mul(3.0, c12)))))
    return lets(base, vec3(add(0.5, mul(0.5, twist)), min_(sqrt_(d2), 1.0), clamp(add(0.5, mul(4.0, poly((3, {"s2": 1}), (-4, {"s2": 3})))))))


def ring_light():
    """The great ring: flutes run round it and twist as they go, and it is set with twelve lights."""
    twist, far_ = poly((2, {"hr": 1}), (-1, {})), v("hg")
    kin = add(vec3(*LAMP_ROSE), mul(v("hb"), vec3(*[a - b for a, b in zip(LAMP_BLUE, LAMP_ROSE)])))
    near = lambda sharp, k: let("d2", leaf((1, {"hg": 2})), exp_("d2", -sharp, 0, k))
    jewel = add(mul(near(260.0, 2.2), WHITE), mul(near(30.0, 1.5), kin), mul(1.2, fresnel(0.06), seen_in()))
    seat = clamp(add(0.22, mul(8.0, sub(far_, 0.165))))                                       # a dark seat about each jewel
    return looking(lets([("set", clamp(mul(40.0, sub(far_, 0.165))))],
                        film(add(mul(v("set"), seat, add(0.66, mul(0.42, twist)), gold_glow(turn=mul(0.42, twist), lift=mul(0.24, twist))), mul(sub(1.0, v("set")), jewel)))))


def band_sdf(radius):
    """One circle: a flat hoop with a bead along each edge, and twelve gold studs."""
    u, ay = v("u"), v("ay")
    web = max_(sub(abs_(u), 0.045), sub(ay, 0.15))
    rims = sub(length_(vec3(u, sub(ay, 0.15), 0.0)), 0.050)
    studs = sub(sqrt_(add(from_nearest(12, radius), mul(Y, Y))), 0.270)
    return let("u", sub(hyp(X, Z), radius), let("ay", abs_(Y), min_(min_(web, rims), studs)))


def band_pattern(radii):
    """red: where the enamel is. green: the gold let into it. blue: gold dust in the blue."""
    base, c12, s12 = twelvefold("x", "z")
    off = min_(min_(abs_(sub(v("r"), radii[0])), abs_(sub(v("r"), radii[1]))), abs_(sub(v("r"), radii[2])))
    face = mul(clamp(mul(150.0, sub(0.106, v("ay")))), clamp(mul(150.0, sub(0.060, off))))
    c144 = sub(mul(2.0, sq(sub(mul(2.0, sq(v("c36"))), 1.0))), 1.0)
    mark = lambda cosine, sharp, least, reach: mul(clamp(mul(sharp, sub(cosine, least))), clamp(mul(150.0, sub(v("ay"), reach))))
    marks = max_(max_(mark(c144, 300.0, 0.9935, 0.084),                                      # every two and a half degrees
                      mark(v("c36"), 2200.0, 0.99915, 0.060)),                               # every ten
                 mark(v("c12"), 11000.0, 0.99984, 0.030))                                    # every thirty
    # a star of four points on each long mark, and a smaller one half way between
    point = lambda k: clamp(mul(22.0, sub(k, add(sqrt_(abs_(mul(0.79, s12))), sqrt_(v("ay"))))))
    star = add(mul(point(0.255), clamp(mul(4.0, v("c12")))), mul(point(0.185), clamp(mul(-4.0, v("c12")))))
    grain = lambda f: askew(f, [(1, "x")], [(1, "y")], [(1, "z")])
    dust = mul(11.0, pow_(clamp(add(-1.28, mul(3.3, grain(105.0)))), 3.0), clamp(add(0.55, mul(1.6, grain(7.0)))))         # it gathers, as it does in the stone
    return lets(base + [("r", sqrt_(poly((1, {"x": 2}), (1, {"z": 2})))), ("ay", abs_(Y)), ("c12", c12), ("c36", poly((4, {"c12": 3}), (-3, {"c12": 1})))],
                vec3(face, clamp(add(marks, star)), dust))


def band_light():
    """The three circles: gold rims, and between them a night of lapis graduated in gold like an astrolabe."""
    enamel = add(vec3(0.0012, 0.0030, 0.0150), mul(sq(v("nv")), vec3(0.0015, 0.0060, 0.0400)), mul(1.2, fresnel(0.05), seen_in(lamps=0.6)),
                 tint(vec3(0.004, 0.010, 0.060), NEAR), mul(v("hb"), vec3(2.4, 1.4, 0.45)))
    return looking(let("blue", poly((1, {"hr": 1}), (-1, {"hr": 1, "hg": 1})), film(add(mul(sub(1.0, v("blue")), gold_glow()), mul(v("blue"), enamel)))))


def bindings_light():
    """The gold about the stones, and the same gold in the glass: one field, turned over at y = 0."""
    return let("above", clamp(mul(Y, 40.0)), gold_light(gain=add(v("above"), mul(sub(1.0, v("above")), IN_GLASS)), side=poly((2, {"above": 1}), (-1, {})), lamps=0.0))


# ---------------------------------------------------------------- the twelve stones and their lights
def stone_pattern():
    """red: how the flutes turn the light. green: how much smoke is in the glass. blue: gold in its cracks."""
    base, _, s12 = twelvefold("x", "y")
    sheen = noise(poly((0.9, {"x": 1})), poly((0.9, {"y": 1})), poly((0.42, {"z": 1})))
    vein = noise(poly((1.5, {"x": 1}), (1.7, {"sheen": 1})), poly((1.5, {"y": 1}), (1.7, {"sheen": 1})), poly((0.62, {"z": 1}), (-1.8, {"sheen": 1})))
    wide = clamp(add(0.40, mul(2.4, v("sheen"))), 0.06, 1.0)
    return lets(base + [("sheen", sheen)],
                vec3(add(0.5, mul(0.5, s12, COS_6)), clamp(add(0.10, mul(2.2, v("sheen")))), clamp(sub(1.0, mul(div(26.0, wide), abs_(add(vein, 0.03)))))))


def stone_light():
    """Volcanic glass, polished. Twenty-four flutes turn the reflection from side to side, so the
    dawn breaks into long lines down it; gold runs in its cracks; deep in it are points of light."""
    # they lie under the surface: they slide against it as the eye moves, and each shows only from some places
    under = lambda f, d: askew(f, [(1, "x"), (-d, "wo.x")], [(1, "y"), (-d, "wo.z")], [(1, "z"), (d, "wo.y")])
    some = noise(poly((9.0, {"x": 1}), (4.0, {"wo.x": 1})), poly((9.0, {"y": 1}), (4.0, {"wo.z": 1})), poly((9.0, {"z": 1})))
    fleck = mul(pow_(clamp(add(-1.28, mul(3.4, under(84.0, 0.10)))), 3.0), clamp(add(0.18, mul(2.6, some))))
    flute = mul(poly((1.6, {"hr": 1}), (-0.8, {})), clamp(mul(3.0, sub(0.9, abs_(v("Ny"))))))
    return looking(film(add(tint(add(mul(1.5, fresnel(0.060), WHITE), mul(1.35, v("hb"), vec3(*GOLD))), add(seen_in(turn=flute, lamps=0.8, high=0.30), mul(v("hb"), vec3(0.10, 0.09, 0.08)))),
                            mul(sq(v("nv")), add(mul(v("hg"), vec3(0.012, 0.009, 0.044)), mul(20.0, fleck, add(0.15, v("hg")), vec3(1.0, 0.62, 0.26)))),
                            tint(vec3(0.050, 0.050, 0.062), mul(poly((0.55, {}), (0.9, {"hr": 1})), NEAR)), vec3(0.0010, 0.0010, 0.0024))))


def lamp_glow(smoke):
    """A ball of glass with a star in it. For a sphere, how squarely it faces the eye says how near
    the line of sight passes to its middle."""
    b2 = poly((2.25, {}), (-2.25, {"nv": 2}))
    return add(mul(let("b2", b2, leaf((6.0, {}, ("exp", "b2", -5.0)), (12.0, {}, ("exp", "b2", -30.0)))), add(mul(0.60, WHITE), mul(0.40, HUE))),
               mul(let("b2", b2, exp_("b2", -0.95, 0, 2.1)), smoke, HUE), mul(0.30, HUE),
               mul(pow_(sub(1.0, v("nv")), 3.0), add(mul(0.8, HUE), vec3(0.15, 0.15, 0.20))), mul(1.2, fresnel(0.05), seen_in()))


def lamp_light():
    """Smoke lit from within, thickest where the line of sight passes nearest the middle."""
    mid = [("m" + a, poly((1, {a: 1}), (-1, {"pd": 1, "wo." + a: 1}))) for a in "xyz"]
    smoke = noise(poly((1.5, {"mx": 1}), (2.0, {})), poly((1.5, {"my": 1})), poly((1.5, {"mz": 1})))
    fine = noise(poly((3.7, {"mx": 1}), (1.6, {"smoke": 1})), poly((3.7, {"my": 1}), (-1.6, {"smoke": 1})), poly((3.7, {"mz": 1})))
    return looking(lets([("pd", poly(*[(1, {a: 1, "wo." + a: 1}) for a in "xyz"]))] + mid + [("smoke", smoke)],
                        film(lamp_glow(clamp(add(0.80, mul(0.95, v("smoke")), mul(0.55, fine)), 0.10, 2.0)))))


# ---------------------------------------------------------------- the twelve morning stars
def crystal_pattern():
    """red and green: which way the facet under this point faces in the star's own frame, scaled so
    that two products with the way it faces in the world tell how far the star has turned. blue:
    which side this is, as a sign, and how near a cut edge, as what it has beyond one."""
    side = lambda a: clamp(mul(400.0, a), -1.0, 1.0)
    level = clamp(add(0.5, mul(80.0, sub(v("ax"), v("ay")))))                                 # 1 on the two level points, 0 on the two upright
    den = poly((10.58, {}), (-5.98, {"k": 1}), (1.69, {"k": 2}))
    edge = min_(min_(min_(v("ax"), v("ay")), abs_(Z)), mul(0.7, abs_(sub(v("ax"), v("ay")))))
    return lets([("ax", abs_(X)), ("ay", abs_(Y)), ("k", level), ("ed", sq(edge))],
                vec3(div(mul(3.403, side(X), poly((2.3, {}), (-1.3, {"k": 1}))), den), div(mul(3.403 * 2.3, side(Z)), den),
                     mul(side(Z), add(1.0, exp_("ed", -1 / 0.0075 ** 2)))))


def crystal_light(hue):
    """Cut crystal. The eye's ray bends as it goes in, crosses to a facet at the back, is thrown back
    there and comes out looking somewhere else; what it finds there is broad light and sparks, so the
    facets show broken pieces of light that flash as the star turns. Everything seen through it is
    its own colour: let the orange dawn through blue glass and the two make grey."""
    colour, deep, pale = vec3(*hue), vec3(*[q ** 2 for q in hue]), vec3(*[0.45 + 0.55 * q for q in hue])
    side = lambda a: clamp(mul(20000.0, a), -1.0, 1.0)
    reach, u = 0.20, 1 / 3.403                                                                # how far in the back is; the facets are (1, 2.3, 2.3) over 3.403
    inside = ([("sd", clamp(v("hb"), -1.0, 1.0)), ("gq", sqrt_(poly((5 / 9, {}), (4 / 9, {"nv": 2})))), ("gb", poly((2 / 3, {"nv": 1}), (-1, {"gq": 1})))]
              + [("t" + a, poly((-2 / 3, {"wo." + a: 1}), (1, {"gb": 1, "N" + a: 1}))) for a in "xyz"]
              + [("ct", poly((1, {"Nx": 1, "hr": 1}), (1, {"Nz": 1, "hg": 1}))), ("st", poly((1, {"Nx": 1, "hg": 1}), (-1, {"Nz": 1, "hr": 1}))),
                 ("lx", poly((1, {"ct": 1, "tx": 1}), (-1, {"st": 1, "tz": 1}))), ("lz", poly((1, {"st": 1, "tx": 1}), (1, {"ct": 1, "tz": 1}))),
                 ("qx", poly((1, {"x": 1}), (reach, {"lx": 1}))), ("qy", poly((1, {"y": 1}), (reach, {"ty": 1}))),
                 ("kq", clamp(add(0.5, mul(20000.0, sub(abs_(v("qx")), abs_(v("qy"))))))),
                 ("ma", mul(side(v("qx")), poly((2.3 * u, {}), (-1.3 * u, {"kq": 1})))), ("mb", mul(side(v("qy")), poly((u, {}), (1.3 * u, {"kq": 1})))), ("mc", mul(-2.3 * u, v("sd"))),
                 ("dm", poly((-2, {"lx": 1, "ma": 1}), (-2, {"ty": 1, "mb": 1}), (-2, {"lz": 1, "mc": 1}))),
                 ("ox", poly((1, {"tx": 1}), (1, {"ct": 1, "dm": 1, "ma": 1}), (1, {"st": 1, "dm": 1, "mc": 1}))),
                 ("oy", poly((1, {"ty": 1}), (1, {"dm": 1, "mb": 1}))),
                 ("oz", poly((1, {"tz": 1}), (-1, {"st": 1, "dm": 1, "ma": 1}), (1, {"ct": 1, "dm": 1, "mc": 1})))])
    toward = lambda f, o: noise(mul(f, v("ox")), mul(f, v("oy")), poly((f, {"oz": 1}), (o, {})))
    broad = sq(clamp(add(0.35, mul(1.5, toward(2.6, 4.0)))))
    spark = pow_(clamp(add(0.12, mul(1.7, toward(7.0, 9.0)))), 3.0)
    broken = lets(inside, add(mul(add(0.04, mul(1.2, sq(max_(v("oy"), 0.0)))), deep), mul(0.60, broad, colour), mul(11.0, spark, pale)))
    heart = let("c2", poly((1, {"x": 2}), (1, {"y": 2}), (1, {"z": 2})),
                add(mul(leaf((3.5, {}, ("exp", "c2", -260.0))), WHITE), mul(leaf((2.0, {}, ("exp", "c2", -22.0))), colour)))
    glint = let("up", max_(v("ry"), 0.0), leaf((5.0, {"up": 40})))
    song = clamp(sub(v("er"), 1.0), 0.0, 3.0)                                                 # brighter than the dusk ever is: a star was touched
    return looking(film(add(mul(1.5, fresnel(0.05), seen_in(lamps=0.9, high=0.45)), broken, mul(0.55, sub(abs_(v("hb")), 1.0), pale),
                            mul(glint, WHITE), heart, mul(song, 0.45, add(mul(0.30, WHITE), colour)))))


def crystal_in_glass():
    heart = let("c2", poly((1, {"x": 2}), (1, {"y": 2}), (1, {"z": 2})), exp_("c2", -26.0, 0, 1.6))
    return looking(film(mul(IN_GLASS, add(mul(0.30, seen_in()), mul(leaf((0.50, {"nv": 3}), (0.12, {})), HUE), mul(heart, add(mul(0.3, WHITE), HUE)), mul(0.12, tint(HUE, NEAR))))), -1.0)


# ---------------------------------------------------------------- the altar
WATERLINE = 0.01                                                    # where the altar stops and its image in the glass begins
TIERS = ((4.0, 0.24), (3.3, 0.48), (2.6, 0.72))                     # half-width, top
BODY, SLAB, TOP = 0.62, 0.78, 1.70
GEM_R, GEM_H, GEM_S, GEM_T = 0.090, 1.185, 0.36, 0.040              # a jewel's half-width, height, spacing, and how far it stands out
PANEL_S, PANEL_H = 0.545, 0.270                                     # half the frame about them
ROPE = 0.026
SQUARE = [("Q", max_(abs_(X), abs_(Z))), ("S", min_(abs_(X), abs_(Z)))]       # how far out a point is, and how far along that side
SQUARE_H = SQUARE + [("H", add(Y, 1.0))]
GEM_U = abs_(sub(abs_(sub(v("S"), 0.5 * GEM_S)), 0.5 * GEM_S))                # along the side from the nearest of three jewels: at 0 and both 0.36


def altar_sdf(h=None, plain=False):
    """Three broad steps and a stone, inside the eight metres by eight by two that the altar always
    had: ledges, horns and steps, as Ezekiel's altar had (Ezekiel 43:13-17). h is height above the floor. plain leaves out what a reflection is too dim to show: the
    eased edges, the horns and the jewels."""
    def block(half, top, r=0.018, low=None):
        r = 0.0 if plain else r
        out = sub(v("Q"), half - r)
        up = sub(v("H"), top - r) if low is None else sub(abs_(sub(v("H"), 0.5 * (top + low))), 0.5 * (top - low) - r)
        if plain:
            return max_(out, up)
        # written out and not named: on the CPU, where a click is worked out, each name costs more than what it saves
        return sub(add(length_(vec3(max_(out, 0.0), max_(up, 0.0), 0.0)), min_(max_(out, up), 0.0)), r)
    parts = [block(a, t) for a, t in TIERS] + [block(BODY + 0.10, TIERS[-1][1] + 0.12), block(BODY, TOP - 0.1), block(SLAB, TOP, 0.03, TOP - 0.17)]
    if not plain:
        # a horn at each corner of the stone (Exodus 27:2)
        parts.append(let("hq", max_(abs_(sub(v("Q"), SLAB - 0.10)), abs_(sub(v("S"), SLAB - 0.10))),
                         mul(0.92, max_(add(v("hq"), mul(0.30, sub(v("H"), TOP)), -0.085), sub(abs_(sub(v("H"), TOP + 0.06)), 0.11)))))
        # twelve jewels, three to a side (Exodus 28:17-21), each cut: a table, eight facets down to the
        # setting, and eight between them
        parts.append(lets([("gu", GEM_U), ("gh", abs_(sub(v("H"), GEM_H))), ("go", sub(v("Q"), BODY))],
                          max_(max_(sub(v("go"), GEM_T), sub(-0.03, v("go"))),
                               max_(sub(add(mul(0.762, max_(max_(v("gu"), v("gh")), poly((0.7071, {"gu": 1}), (0.7071, {"gh": 1})))), poly((0.648, {"go": 1}))), 0.762 * GEM_R + 0.004),
                                    sub(add(mul(0.5, max_(poly((0.9239, {"gu": 1}), (0.3827, {"gh": 1})), poly((0.3827, {"gu": 1}), (0.9239, {"gh": 1})))), poly((0.866, {"go": 1}))), 0.0655)))))
    body = parts[0]
    for q in parts[1:]:
        body = min_(body, q)
    if not plain:
        body = max_(body, sub(-WATERLINE, v("H")))
    return lets(SQUARE + [("H", add(Y, 1.0) if h is None else h)], body)


def marble_colour():
    """White marble with grey smoke and threads of gold, and gold let into it, as three numbers. red:
    how white the marble is, up to 1; from there to 2 it is gold. green and blue: how far a bead of
    that gold leans up, and along the side it is on, which is what makes it look round."""
    n1 = noise(mul(X, 0.50), mul(Y, 0.50), poly((0.50, {"z": 1}), (2.0, {})))
    n2 = noise(poly((1.15, {"x": 1}), (1.4, {"n1": 1})), poly((1.15, {"y": 1}), (1.8, {"n1": 1})), poly((1.15, {"z": 1}), (-1.4, {"n1": 1})))
    f1 = noise(poly((0.62, {"x": 1}), (0.9, {"n1": 1}), (0.55, {"n2": 1})), poly((1.1, {"y": 1}), (0.8, {"n2": 1})), poly((0.62, {"z": 1}), (-0.9, {"n1": 1}), (0.55, {"n2": 1}), (5.0, {})))
    f2 = noise(poly((1.9, {"x": 1}), (1.6, {"n2": 1})), poly((1.9, {"y": 1}), (-1.2, {"n1": 1})), poly((1.9, {"z": 1}), (1.5, {"n2": 1}), (9.0, {})))
    ridge = lambda f, k: clamp(sub(1.0, mul(k, abs_(v(f)))))
    smoke = mul(ridge("f1", 5.5), clamp(add(0.45, mul(1.6, v("n2")))))
    fine = mul(sq(ridge("f2", 13.0)), clamp(add(0.25, mul(2.2, v("n1")))))
    thread = mul(clamp(sub(1.30, mul(125.0, abs_(v("f1"))))), clamp(add(0.10, mul(3.0, v("n2")))))
    shade = clamp(add(0.96, mul(0.06, v("n2")), mul(-0.40, smoke), mul(-0.36, fine)))

    covers = lambda e: clamp(sub(0.5, mul(260.0, e)))                                # 1 within the line e < 0, over about four millimetres
    flat, beads = [], []                                                             # beads: what it covers, how it leans up, how it leans along
    for a, t in TIERS:                                                               # the edge of every step
        flat.append(max_(sub(abs_(sub(v("Q"), a - 0.11)), 0.013), sub(t - 0.02, v("H"))))
        flat.append(max_(sub(abs_(sub(v("H"), t - 0.055)), 0.007), sub(a - 0.02, v("Q"))))
    # the risers carry a row of small arches; the three steps are one height, so one line of them serves
    arch = let("hr_", sub(v("H"), mul(0.24, component(floor3(vec3(div(v("H"), 0.24), 0.0, 0.0)), "x"))),
               sub(abs_(sub(v("hr_"), add(0.045, mul(0.105, abs_(sin_("S", 2.0 * math.pi / 0.40)))))), 0.0055))
    risers = [sub(abs_(sub(v("Q"), a)), 0.025) for a, _ in TIERS]                    # a drawn ray may stop this far short of them
    flat.append(max_(max_(arch, min_(min_(risers[0], risers[1]), risers[2])), sub(v("H"), 0.70)))
    on_body, on_slab = sub(BODY - 0.02, v("Q")), sub(SLAB - 0.03, v("Q"))
    level = lambda at_, half, on: beads.append((max_(sub(abs_(sub(v("H"), at_)), half), on), div(sub(v("H"), at_), half), c(0.0)))
    # a rope about the top, between two beads, and a bead round the foot
    beads.append((max_(sub(abs_(sub(v("H"), TOP - 0.085)), ROPE), on_slab), div(sub(v("H"), TOP - 0.085), ROPE),
                  let("rt", poly((2 * math.pi / 0.052, {"S": 1}), (1.2 / ROPE, {"H": 1})), sin_("rt", 1.0, 0.0, 0.9))))
    level(TOP - 0.085 + 0.041, 0.007, on_slab)
    level(TOP - 0.085 - 0.041, 0.007, on_slab)
    level(TIERS[-1][1] + 0.098, 0.010, sub(BODY + 0.08, v("Q")))
    beads.append((sub(TOP + 0.004, v("H")), c(0.10), clamp(mul(5.0, sub(v("S"), SLAB - 0.10)), -0.38, 0.38)))          # the horns
    # a frame on each side, and a finer one inside it
    along = clamp(mul(400.0, sub(v("fs"), v("fh"))))                                 # 1 where the frame runs up the side, 0 where it runs level
    for at_, half in ((0.0, 0.010), (-0.030, 0.004)):
        lean = div(sub(max_(v("fs"), v("fh")), at_), half)
        beads.append((max_(sub(abs_(sub(max_(v("fs"), v("fh")), at_)), half), on_body),
                      mul(sub(1.0, along), lean, clamp(mul(400.0, sub(v("H"), GEM_H)), -1.0, 1.0)), mul(along, lean)))
    # a setting round each jewel, milled along its edge
    mill = let("cg", div(v("gu"), v("gr")), poly((128, {"cg": 8}), (-256, {"cg": 6}), (160, {"cg": 4}), (-32, {"cg": 2}), (1, {})))        # cos 8 times the angle round it
    ring = div(sub(v("gr"), GEM_R + 0.012), 0.014)
    milled = mul(ring, add(0.55, mul(0.75, let("m8", mill, poly((2, {"m8": 2}), (-1, {})))))) 
    beads.append((max_(sub(abs_(sub(v("gr"), GEM_R + 0.012)), 0.014), on_body), mul(milled, div(sub(v("H"), GEM_H), v("gr"))), mul(milled, div(v("gs"), v("gr")))))

    line = flat[0]
    for q in flat[1:] + [b[0] for b in beads]:
        line = min_(line, q)
    gold = max_(covers(line), mul(0.95, thread))
    sums = lambda k: add(*[mul(covers(b[0]), b[k]) for b in beads if b[k] != c(0.0)])
    return lets(SQUARE_H + [("n1", n1), ("n2", n2), ("f1", f1), ("f2", f2), ("fs", sub(v("S"), PANEL_S)), ("fh", sub(abs_(sub(v("H"), GEM_H)), PANEL_H)),
                            ("gu", GEM_U), ("gs", sub(v("S"), mul(GEM_S, clamp(mul(400.0, sub(v("S"), 0.5 * GEM_S)))))),
                            ("gr", max_(hyp(v("gu"), sub(v("H"), GEM_H)), 0.001)), ("gd", gold)],
                vec3(add(mul(sub(1.0, v("gd")), shade), mul(2.0, v("gd"))), clamp(sums(1), -1.0, 1.0), clamp(sums(2), -1.0, 1.0)))


def jewel_hue():
    """The colour goes round with the side and the place on it, so the twelve are twelve."""
    return let("ir", div(1.0, sqrt_(poly((1, {"x": 2}), (1, {"z": 2})))),
               pow_(vec3(*[add(0.42, mul(0.58, v("ir"), poly((math.cos(q), {"x": 1}), (math.sin(q), {"z": 1})))) for q in (math.radians(100), math.radians(220), math.radians(340))]), 2.4))


SIDE = lambda a: clamp(mul(20000.0, a), -1.0, 1.0)


def marble_light(h=None, plain=False, gain=None, side=None):
    """Polished marble under the star, with the dawn behind it and the ring standing in it. The four
    panels of the stone are cut thin, and there is a light in it (Revelation 21:23)."""
    from_ring = sub(sqrt_(add(sq(sub(sqrt_(add(sq(X), sq(sub(v("H"), 8.0)))), 6.0)), sq(Z))), 0.5)
    corner = 1.0 if plain else clamp(mul(1 / 0.20, at(altar_sdf(), add(P, mul(0.20, v("n"))))), 0.0, 1.0)       # is something close in front of it?
    # the star above, the dusk all round, the dawn behind, and light sent up by the bright steps
    dawn = mul(let("df", clamp(sub(0.45, mul(0.55, v("Nz")))), leaf((0.60, {"df": 2}))), vec3(1.0, 0.42, 0.24))
    bounce = mul(let("hh", max_(sub(v("H"), 0.70), 0.0), exp_("hh", -0.7, 0, 0.95)), clamp(sub(1.0, v("Ny"))), vec3(1.0, 0.84, 0.70))
    falls = add(vec3(0.400, 0.350, 0.400), mul(v("Ny"), vec3(-0.185, -0.158, -0.129)), mul(max_(v("Ny"), 0.0), vec3(1.15, 1.02, 0.88)), dawn, bounce, mul(0.08, NEAR))
    stone = add(mul(v("sh"), vec3(0.94, 0.905, 0.865)), mul(sub(1.0, v("sh")), vec3(0.05, 0.05, 0.09)))
    # the light within: through the panels, a little of it on the stone about them, and out over the step below
    edge = max_(sub(v("S"), PANEL_S), sub(abs_(sub(v("H"), GEM_H)), PANEL_H))
    spill = mul(clamp(mul(8.0, sub(BODY + 0.24, v("Q")))), let("ed", max_(edge, 0.0), exp_("ed", -5.5, 0, 0.34)), vec3(1.0, 0.66, 0.36))
    within = mul(clamp(mul(-14.0, edge)), clamp(mul(40.0, sub(BODY + 0.05, v("Q")))), sq(v("sh")))
    thick = lambda a, b, k: leaf((k, {}, ("exp", "ps", -a), ("exp", "ph", -b)))
    within = mul(within, lets([("ps", sq(v("S"))), ("ph", sq(sub(v("H"), GEM_H)))], vec3(thick(2.6, 7.0, 3.6), thick(4.4, 13.0, 2.6), thick(7.5, 22.0, 1.55))))
    pool = mul(max_(v("Ny"), 0.0), clamp(mul(20.0, sub(0.80, v("H")))), let("qo", max_(sub(v("Q"), 0.70), 0.0), exp_("qo", -2.6, 0, 0.42)))
    lit = add(mul(sub(1.0, v("met")), add(tint(stone, add(mul(clamp(add(0.30, mul(1.1, from_ring))), falls), mul(pool, vec3(1.0, 0.66, 0.36)), spill)), within)),
              mul(sub(1.0, v("met")), fresnel(0.045), seen_in(lamps=0.0 if plain else 0.8, high=0.48)))
    if not plain:                                                    # the gold let into it, each bead a small mirror of its own
        turn = [("bk", div(1.0, poly((1, {}), (1, {"hg": 2}), (1, {"hb": 2})))),
                ("bw", mul(2.0, v("bk"), add(v("nv"), poly((1, {"hg": 1, "wo.y": 1}), (1, {"hb": 1, "Nz": 2, "wo.x": 1, "sx": 1}), (1, {"hb": 1, "Nx": 2, "wo.z": 1, "sz": 1}))))),
                ("by", poly((1, {"bw": 1, "Ny": 1}), (1, {"bw": 1, "hg": 1}), (-1, {"wo.y": 1}))),
                ("bz", poly((1, {"bw": 1, "Nz": 1}), (1, {"bw": 1, "hb": 1, "sz": 1, "Nx": 2}), (-1, {"wo.z": 1})))]
        flat = clamp(sub(1.0, mul(4.0, add(abs_(v("hg")), abs_(v("hb"))))))
        lit = add(lit, mul(v("met"), lets([("sx", SIDE(X)), ("sz", SIDE(Z))] + turn,
                                          add(tint(vec3(*GOLD), add(mul(4.0, seen_in("rx", "by", "bz")), mul(add(0.17, mul(0.15, flat)), WHITE))), mul(starlight("by"), vec3(1.0, 0.59, 0.15))))))
    lit = mul(add(0.30, mul(0.70, v("cor"))), lit)
    return looking(lets((SQUARE + [("H", h)] if h is not None else SQUARE_H) + [("met", clamp(sub(v("hr"), 1.0))), ("sh", min_(v("hr"), 1.0)), ("cor", corner)],
                        film(lit if gain is None else mul(gain, lit))), side)


def gem_light():
    """A cut jewel. What the eye sees in one is its own back: the ray bends as it goes in, meets one of
    eight facets there and is thrown out sideways, so each of them shows a different piece of light."""
    pick = lambda a, b: add(mul(v("mj"), a), mul(sub(1.0, v("mj")), b))                       # along x on the sides that face z, and along z on the others
    s, w = pick(Z, X), lambda a: v("wo." + a)
    inside = ([("mj", clamp(mul(20000.0, sub(abs_(X), abs_(Z))))), ("gq", sqrt_(poly((0.654, {}), (0.346, {"nv": 2})))), ("gb", poly((0.588, {"nv": 1}), (-1, {"gq": 1})))]
              + [("t" + a, poly((-0.588, {"wo." + a: 1}), (1, {"gb": 1, "N" + a: 1}))) for a in "xyz"]
              + [("ls", pick(v("tz"), v("tx"))), ("ln", pick(mul(SIDE(X), v("tx")), mul(SIDE(Z), v("tz")))), ("gs", s),
                 ("qs", add(v("gs"), mul(-GEM_S, component(floor3(vec3(poly((1 / GEM_S, {"gs": 1}), (0.5, {})), 0.0, 0.0)), "x")), mul(0.085, v("ls")))),
                 ("qh", poly((1, {"y": 1}), (1.0 - GEM_H, {}), (0.085, {"ty": 1}))),
                 ("kq", clamp(add(0.5, mul(20000.0, sub(abs_(v("qs")), abs_(v("qh"))))))),
                 ("ms", mul(SIDE(v("qs")), poly((0.251, {}), (0.355, {"kq": 1})))), ("mh", mul(SIDE(v("qh")), poly((0.606, {}), (-0.355, {"kq": 1})))),
                 ("dm", poly((-2, {"ls": 1, "ms": 1}), (-2, {"ty": 1, "mh": 1}), (2 * 0.755, {"ln": 1}))),
                 ("ox", poly((1, {"ls": 1}), (1, {"dm": 1, "ms": 1}))), ("oy", poly((1, {"ty": 1}), (1, {"dm": 1, "mh": 1}))), ("oz", poly((1, {"ln": 1}), (-0.755, {"dm": 1})))])
    toward = lambda f, o: noise(mul(f, v("ox")), mul(f, v("oy")), poly((f, {"oz": 1}), (o, {})))
    broad = sq(clamp(add(0.42, mul(1.5, toward(2.3, 4.0)))))
    spark = pow_(clamp(add(0.12, mul(1.7, toward(6.0, 9.0)))), 3.0)
    J = vec3(v("jr"), v("jg"), v("jb"))
    broken = lets(inside, add(mul(add(0.08, mul(0.9, sq(max_(v("oy"), 0.0))), mul(1.15, broad)), J), mul(7.0, spark, add(mul(0.20, WHITE), mul(0.90, J)))))
    glint = let("up", max_(poly((0.80, {"ry": 1}), (0.60, {"rz": 1})), 0.0), leaf((4.0, {"up": 60})))
    hue = [("j" + k, component(jewel_hue(), a)) for k, a in zip("rgb", "xyz")]
    return looking(lets(hue, film(add(broken, mul(1.5, fresnel(0.07), seen_in(lamps=0.8, high=0.48)), mul(glint, WHITE)))))


def altar_light():
    """The marble, and its jewels."""
    on_jewel = lets(SQUARE, max_(sub(BODY + 0.0015, v("Q")), sub(hyp(GEM_U, sub(Y, GEM_H - 1.0)), GEM_R + 0.012)))
    return guarded((on_jewel, gem_light()), (None, marble_light()))


# ---------------------------------------------------------------- the light that stands near things, and the glass
def near_light(stand, reach):
    """What the sky's light gives to things near it, wherever they stand: dusk on everything, and each
    of the twelve lights on the stone beneath it and on what is close to it. Two places read no light
    from it and are told the time instead: the dome, for its clouds, and the floor, which has a wave
    to run. stand is where the light is; reach, how far out the dome begins."""
    q2 = add(poly((1, {"ax": 2}), (1, {"az": 2})), mul(-2.0 * ORB_R, max_(v("blue"), v("rose"))), ORB_R * ORB_R)          # squared distance from the nearest stone's axis
    on_stone = mul(clamp(mul(sub(4.42, v("q2")), 5.0)), clamp(mul(sub(STONE_TOP + 0.10, v("wy")), 12.0)), let("low", min_(v("wy"), 11.0), exp_("low", 0.75, -7.5, 5.0)))
    near = div(1.4, add(1.0, mul(0.20, add(v("q2"), sq(sub(v("wy"), ORB_Y))))))
    floor_ = clamp(mul(200.0, sub(add(0.03, mul(0.05, max_(sub(sqrt_(poly((1, {"ax": 2}), (1, {"az": 2}))), 23.0), 0.0))), v("wy"))))
    turn = lambda f: add(0.025, f("t", WAVE, 0.0, 0.025))
    ox, oy, oz = stand
    return lets([("ax", abs_(poly((1, {"x": 1}), (ox, {})))), ("az", abs_(poly((1, {"z": 1}), (oz, {})))), ("wy", abs_(poly((1, {"y": 1}), (oy, {})))),
                 ("blue", BLUE_ARM(v("ax"), v("az"))), ("rose", ROSE_ARM(v("ax"), v("az"))), ("q2", q2),
                 ("here", clamp(mul(0.05, sub(reach, length_(P))))), ("fl", floor_)],
                add(mul(v("here"), add(mul(sub(1.0, v("fl")), add(vec3(0.15, 0.16, 0.27), mul(add(on_stone, near), lamp_colour()))),
                                       mul(v("fl"), vec3(turn(sin_), turn(cos_), 0.0)))),
                    mul(sub(1.0, v("here")), vec3(mul(0.001, T), 0.0, 0.0))))


def floor_light():
    """The sea of glass (Revelation 4:6). What it gives back of the sky, a twelvefold figure of gold
    let into it, and the light that runs outward along that figure from the altar."""
    # The floor reads the time, the song, and what the morning light always adds, which is taken off again.
    song = clamp(sub(v("eb"), 0.129), 0.0, 3.0)
    clock = [("er", component(v("environmentRadiance"), "x")), ("eg", component(v("environmentRadiance"), "y")), ("eb", component(v("environmentRadiance"), "z")), ("song", song),
             ("ts", clamp(poly((10.0, {"er": 1}), (-10.0, {"song": 1}), (-2.65, {})), -1.0, 1.0)), ("tc", clamp(poly((10.0, {"eg": 1}), (-8.6, {"song": 1}), (-2.52, {})), -1.0, 1.0))]
    foot = mul(0.0016, div(1.0, poly((1, {"wo.y": 2}), (0.0004, {}))))                       # how much floor one point of the picture covers
    line = lambda e, w: let("fw", add(w, v("ft")), mul(w, div(1.0, v("fw")), clamp(sub(1.0, mul(abs_(e), div(1.0, v("fw")))))))
    between = lambda e, lo, hi: clamp(mul(8.0, sub(0.5 * (hi - lo), abs_(sub(e, 0.5 * (hi + lo))))))
    r, a, b = v("rr"), v("a"), v("b")
    rings = add(*[line(sub(r, at_), w) for at_, w in ((6.35, 0.040), (6.75, 0.080), (11.0, 0.070), (25.5, 0.14), (26.2, 0.06), (46.0, 0.20))])
    spokes = mul(line(b, 0.050), between(r, 11.0, 25.5))
    # a twelve-pointed star, its points at the stones, and petals inside it
    points = mul(line(sub(poly((0.36, {"a": 1}), (0.933, {"b": 1})), 0.36 * 17.4), 0.065), between(r, 6.7, 17.4))
    petals = mul(line(sub(sqrt_(add(sq(sub(a, 9.2)), sq(b))), 2.35), 0.050), between(r, 6.7, 11.0))
    about = add(line(sub(v("rs"), 2.75), 0.080), line(sub(v("rs"), 3.10), 0.035))            # round each stone
    outer = mul(line(sub(poly((0.27, {"a": 1}), (0.963, {"b": 1})), 0.27 * 46.0), 0.11), between(r, 26.1, 46.0))
    radius = sqrt_(poly((1, {"x": 2}), (1, {"z": 2})))
    figure = let("rr", radius, bays(12, 0.0, let("rs", sqrt_(add(sq(sub(a, ORB_R)), sq(b))), clamp(add(rings, spokes, points, petals, about, outer)))))
    wave = let("rr", radius, pow_(add(0.5, mul(0.5, sub(mul(sin_("rr", 0.42), v("tc")), mul(cos_("rr", 0.42), v("ts"))))), 5.0))
    swell = mul(div(0.030, add(1.0, v("ft"))), noise(poly((0.42, {"x": 1}), (0.35, {"ts": 1})), poly((0.42, {"z": 1}), (0.35, {"tc": 1})), 2.0))
    # the star stands in it too, wherever the eye looks for it
    along = poly((1, {"x": 1, "wo.x": 1}), (STAR_Y, {"wo.y": 1}), (1, {"z": 1, "wo.z": 1}))
    star = let("sd", sub(poly((1, {"x": 2}), (1, {"z": 2}), (STAR_Y ** 2, {})), sq(along)), add(div(0.55, poly((0.10, {}), (1.0, {"sd": 1}))), exp_("sd", -0.16, 0, 0.16)))
    q2 = add(poly((1, {"x": 2}), (1, {"z": 2})), mul(-2.0 * ORB_R, max_(v("blue"), v("rose"))), ORB_R ** 2)
    pools = lets([("blue", BLUE_ARM(abs_(X), abs_(Z))), ("rose", ROSE_ARM(abs_(X), abs_(Z)))], mul(let("q2", q2, exp_("q2", -0.075, 0, 0.020)), lamp_colour()))
    gilt = mul(figure, add(0.050, mul(0.42, wave), mul(1.2, v("song"))), vec3(1.0, 0.52, 0.16))
    of_itself = add(gilt, mul(v("gi"), star, vec3(1.0, 0.93, 0.82)), pools, mul(v("song"), vec3(0.030, 0.026, 0.045)))
    # sixty-five parts in a hundred of what lies under the glass come through it; the sky's own reflection is the other thirty-five
    return lets(clock + [("ft", foot), ("gi", IN_GLASS), ("fx", poly((-1, {"wo.x": 1}))), ("fy", max_(add(v("wo.y"), swell), 0.0)), ("fz", poly((-1, {"wo.z": 1})))],
                add(mul(0.35, film(mul(v("gi"), seen_in("fx", "fy", "fz")))), film(of_itself)))


def mirrored_sdf():
    """What the glass gives back of the beings that were already here. A tessellated being cannot be
    mirrored by a field, so their reflections are authored: the lights, the stones, the ring and the altar."""
    yy = sub(0.0, Y)
    ring = sub(length_(vec3(sub(length_(vec3(X, add(Y, 8.0), 0.0)), 6.0), Z, 0.0)), 0.5)
    stone = max_(sub(sqrt_(v("q2")), 2.0), sub(abs_(add(Y, 0.5 * STONE_TOP)), 0.5 * STONE_TOP))
    bay = let("q2", from_nearest(12, ORB_R), min_(sub(sqrt_(add(v("q2"), let("h", add(Y, ORB_Y), mul(v("h"), v("h"))))), 1.5), stone))
    return max_(min_(min_(bay, ring), altar_sdf(yy, plain=True)), sub(Y, -WATERLINE))


def mirrored_colour():
    lamps = lets([("blue", BLUE_ARM(abs_(X), abs_(Z))), ("rose", ROSE_ARM(abs_(X), abs_(Z))), ("m", clamp(mul(20.0, sub(v("blue"), v("rose")))))],
                 add(vec3(1.0, 0.3, 0.7), mul(v("m"), vec3(-0.8, 0.3, 0.3))))
    return let("mid", clamp(mul(sub(9.0, hyp(X, Z)), 40.0)), add(mul(v("mid"), vec3(0.85, 0.0, 0.0)), mul(sub(1.0, v("mid")), lamps)))


def mirrored_light():
    """Each part of it answers as its original does, turned over and seen through the glass."""
    yy = sub(0.0, Y)
    c2, s2 = poly((1, {"Nx": 2}), (-1, {"Nz": 2})), poly((2, {"Nx": 1, "Nz": 1}))              # the angle round a stone is the angle it faces
    flute = lets([("c2", c2), ("s2", s2)], mul(0.80, v("s2"), SIN_6, COS_6))
    stone = add(mul(1.5, fresnel(0.060), seen_in(turn=flute)), mul(sq(v("nv")), vec3(0.004, 0.003, 0.012)), tint(vec3(0.050, 0.050, 0.062), NEAR), vec3(0.0010, 0.0010, 0.0024))
    return guarded((max_(sub(max_(abs_(X), abs_(Z)), 4.2), sub(yy, TOP + 0.02)), marble_light(yy, plain=True, gain=IN_GLASS, side=-1.0)),
                   (sub(hyp(X, Z), 9.0), gold_light(gain=IN_GLASS, side=-1.0, lamps=0.0)),
                   (sub(10.35, yy), looking(film(mul(IN_GLASS, lamp_glow(c(0.8)))), -1.0)),
                   (None, looking(film(mul(IN_GLASS, stone)), -1.0)))


# ---------------------------------------------------------------- light in the air
def beams():
    """Twelve beams from the twelve lights to the star, and a bloom of air about each light. In one bay a
    beam is a single line in the (outward, up) plane, so its distance is one linear form. The pulses run
    inward. Nothing below y = 0: the floor owns the depth there, and a medium is composed in front of
    whatever owns the depth. Returns where it is, its half-size, its density and its emission."""
    low = ORB_Y - 2.6
    c0, half = 0.5 * (low + STAR_Y), 0.5 * (STAR_Y - low)
    dx, dy = -ORB_R, STAR_Y - ORB_Y
    ln = math.hypot(dx, dy)
    ux, uy = dx / ln, dy / ln
    along = poly((ux, {"a": 1}), (uy, {"y": 1}), (-ux * ORB_R + uy * (c0 - ORB_Y), {}))
    across = poly((-uy, {"a": 1}), (ux, {"y": 1}), (uy * ORB_R + ux * (c0 - ORB_Y), {}))
    pulse = let("ph", poly((0.30, {"s": 1}), (-1.9, {"t": 1})), sin_("ph", 1.0, 0.0, 0.30))
    lampward = let("m", clamp(mul(20.0, sub(v("blue"), v("rose")))), add(vec3(*LAMP_ROSE), mul(v("m"), vec3(*[a - b for a, b in zip(LAMP_BLUE, LAMP_ROSE)]))))
    beam = lets([("s", along), ("d2", add(sq(across), sq(v("b"))))],
                mul(clamp(v("s")), clamp(mul(0.25, sub(ln, v("s")))), add(exp_("d2", -9.0, 0, 0.30), exp_("d2", -1.1, 0, 0.050)), add(0.80, pulse),
                    add(mul(exp_("s", -0.16, 0, 0.9), v("lamp")), vec3(0.62, 0.52, 0.44))))
    bloom = let("d2", add(sq(sub(v("a"), ORB_R)), sq(v("b")), sq(add(Y, c0 - ORB_Y))),
                mul(clamp(mul(0.6, sub(6.6, v("d2")))), add(exp_("d2", -0.62, 0, 0.085), exp_("d2", -0.22, 0, 0.012)), v("lamp")))
    # the cheap gate: a cone shell round the beams and a ring round the lights; everywhere else in the box is empty
    slope = ORB_R / (STAR_Y - ORB_Y)
    gate = max_(sub(2.0, abs_(sub(hyp(X, Z), mul(slope, sub(half, Y))))), sub(2.6, hyp(sub(hyp(X, Z), ORB_R), add(Y, c0 - ORB_Y))))
    return ((0, c0, 0), (ORB_R + 2.6, half, ORB_R + 2.6), clamp(mul(gate, 8.0)),
            lets([("blue", BLUE_ARM(abs_(X), abs_(Z))), ("rose", ROSE_ARM(abs_(X), abs_(Z))), ("lamp", lampward)], bays(12, 0.0, add(beam, bloom))))


def morning_star():
    """A core, a glow, and three long rays."""
    ray = lambda p2, along: mul(div(0.0046, add(0.0036, p2)), pow_(clamp(sub(1.0, mul(abs_(along), 1.0 / 7.3))), 3.0))
    off = lambda a, b: poly((1, {a: 2}), (1, {b: 2}))
    return let("r2", poly((1, {"x": 2}), (1, {"y": 2}), (1, {"z": 2})),
               mul(add(0.94, sin_("t", 1.3, 0.0, 0.06)), clamp(mul(0.30, sub(7.5, sqrt_(v("r2"))))),
                   add(mul(pow_(poly((0.16, {}), (1, {"r2": 1})), -1.5), 0.34, vec3(1.0, 0.90, 0.74)), mul(exp_("r2", -0.10, 0, 0.016), vec3(0.62, 0.66, 1.0)),
                       mul(0.62, add(ray(off("y", "z"), X), ray(off("y", "x"), Z), mul(1.2, ray(off("x", "z"), Y))), vec3(1.0, 0.90, 0.76)))))


def incense():
    """The star's light coming down on the altar, and the smoke that goes up in it: "the smoke of the
    incense, with the prayers of the saints, rose before God" (Revelation 8:4)."""
    low, high = 1.6, 33.0
    mid, half = 0.5 * (low + high), 0.5 * (high - low)
    curl = noise(poly((0.9, {"x": 1}), (0.3, {"t": 1})), poly((0.42, {"y": 1}), (-0.46, {"t": 1})), poly((0.9, {"z": 1})))
    curl2 = noise(poly((2.1, {"x": 1}), (1.4, {"cu": 1})), poly((0.95, {"y": 1}), (-0.80, {"t": 1})), poly((2.1, {"z": 1}), (-1.4, {"cu": 1})))
    smoke = mul(exp_("r2", -5.0, 0, 0.30), sq(clamp(add(0.10, mul(1.3, v("cu")), mul(0.9, curl2)))), pow_(clamp(sub(1.0, v("u"))), 2.0), clamp(mul(9.0, v("u"))), vec3(0.92, 0.80, 0.82))
    return ((0, mid, 0), (1.02, half, 1.02),
            lets([("r2", poly((1, {"x": 2}), (1, {"z": 2}))), ("u", poly((0.5 / half, {"y": 1}), (0.5, {}))), ("cu", curl)],
                 mul(clamp(mul(4.0, sub(1.0, v("r2")))), add(mul(exp_("r2", -3.2, 0, 0.040), vec3(1.0, 0.86, 0.66)), smoke))))
