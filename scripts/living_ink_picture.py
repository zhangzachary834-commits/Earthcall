"""Living Ink's picture: one OntoMath expression that is a drawing, an equation and a physics at once.

Zach's AMS vision (docs/Zones of Actualization/Universal Artistic-Math-Simulation Environment.md): art,
mathematics and physics are "a triumvirate where each of the three individually is very impressive but is
fundamentally limited by not having the features of the others". His constraints: no new C++ (2026-10-17,
and again 2026-12-24, "WITHOUT A SINGLE LINE OF NEW PRODUCTION CPP"), and a Zone of its own. Claude Opus
5.5's Living Ink plan chose the heat equation. This module is the mathematics only; it touches no save.

A MARK is a soft oval of ink, long the way the hand moved. Left alone it spreads by the heat equation
dc/dt = D (c_xx + c_yy), whose exact solution for such an oval is known for every time at once:

    c(s, h, t) = m / sqrt(L W) * exp(-(s^2/L + h^2/W)),   L = l^2 + 4 D age,   W = w^2 + 4 D age

(s along the stroke, h across it). The equation is linear, so a painting is the plain sum of its marks and
is exact too. Nothing is stepped, so any time can be asked for, in any order: running backwards is the same
expression read at a smaller t. Lengths here are in GRAINs, which makes 4 D equal 1, and then L = t - l0 and
W = t - w0: every mark behaves as if it had been a point at a moment before it was made. It is shown only
from the moment it was made, so a painting run from the start is also the film of its being painted.

The paper turns like a potter's wheel by the angle  spin * t + lean.  Marks are kept in the paper's own
coordinates, so a hand held still on a turning wheel draws a circle.

What the machine asks of this file (measured at 2560x1440 on Zach's M5, 2026-12-24):
  * the Screen pastes a named value's text wherever the name is used. So each mark is one 3x3 matrix, one
    division, one root and one exponential, and never the general power. 96 marks cost 417 ms a frame
    when written the obvious way and 11 ms this way, desk included.
  * marks are added one after another where they can be. The same sum as a balanced tree takes nearly
    twice as long.
  * a field may be no more than 64 containers deep, or a Law's write to it is refused. That is why a mark
    names so little, and why `summed` is told how deep it may go.
  * past about 100 marks the cost jumps (128 took 38 ms and 192 took 141), so the page holds 96.
  * a vector named outside a power is read there as a plain number, and the shader is then refused by
    aborting the process. The names the marks use are therefore given inside the power.
  * a coefficient of exactly 0 is dropped when a field is stored, and a Law's write of one is refused. So
    every number a Law writes has SOME added to it.

Claude Code / Claude Opus 5.6 / 2026-12-24, extending Claude Opus 5.5's plan of 2026-10-17.
"""
from __future__ import annotations

import math
from typing import NamedTuple

SOME = 1e-9                 # added to every number a Law writes, so that none is exactly 0
UNBORN = 1e6                # the birth time of a mark nobody has made yet
SPREAD = 9e-5               # 4 D, in frame heights squared a second: the middle brush doubles its width in ~3 s
GRAIN = math.sqrt(SPREAD)   # the unit of length, in frame heights: how far ink spreads in its first second
SOAK = 16                   # paper darkens as (1 + ink/16)^-16, within a hair of Beer-Lambert's exp(-ink)
DEEPEST = 63                # containers a field may be nested in, as the store counts them
POOLS, EACH = 12, 8         # the page holds twelve pools of eight marks; the marks of a pool share one ink
DAWN = 30.0                 # a mark comes into being over 1/30 of a second
REACH = 0.62                # an oval's length for each unit of the gap it covers: a chain ripples by under 5 percent
DOT = 0.6                   # the ink of a touch that has not moved yet, for a brush's width squared

PAPER = (0.985, 0.965, 0.915)
DESK, RIM = (0.075, 0.085, 0.12), (0.93, 0.90, 0.83)
LEFT, BELOW = 0.10, 0.11    # the desk's two edges, in frame heights
MIDDLE = (1 - BELOW)/2      # the paper's centre, down from the top


class Easel(NamedTuple):
    """Where the paper lies in the window. The marks do not know, so one painting can stand on any easel."""
    across: float = 0.5     # the paper's centre: this part of the window's width,
    beside: float = LEFT/2  # and this many frame heights further right
    down: float = MIDDLE    # in frame heights
    zoom: float = 1.0       # its scale against the full page
    edges: tuple | None = None      # left, top, right, bottom as parts of the window; None for all that the desk leaves


FULL_PAGE = Easel()


# ---- the vocabulary: existing OntoMath operations by their serialized numbers ----------------------

def terms(*parts):
    """A sum of products as one node: each part is (number, label or None, {name: exponent})."""
    made = [dict(c=float(c), factors={k: float(v) for k, v in factors.items()}, **({"mark": label} if label else {}))
            for c, label, factors in parts if c]
    return {"op": 0, "scalarForm": {"terms": made}}


def num(c): return terms((c, None, {}))
def held(c, label): return terms((c, label, {}))


def n(op, *kids, **more):
    return dict(more, op=op, children=[num(k) if isinstance(k, (int, float)) else k for k in kids])


def var(name): return {"op": 1, "var": name}
def vec(a, b, c): return n(2, a, b, c)
def add(a, b): return n(4, a, b)
def sub(a, b): return n(5, a, b)
def times(a, b): return n(6, a, b)
def dot(a, b): return n(7, a, b)
def by_parts(a, b): return n(9, a, b)
def far(a, b): return n(15, a, b)
def smaller(a, b): return n(20, a, b)
def larger(a, b): return n(21, a, b)
def over(a, b): return n(23, a, b)
def power(a, b): return n(24, a, b)
def size(a): return n(25, a)
def unit(a): return n(26, a, 0, 1)
def part(a, axis): return n(3, a, arg=axis)
def root(a): return n(27, a)
def matrix(*nine): return n(30, *nine, rows=3, cols=3)
def turned(m, v): return n(36, m, v)


def wave(kind, name, c=1.0, scale=1.0):
    """c times sin (0), cos (1) or exp (2) of scale times a named value."""
    return {"op": 0, "scalarForm": {"terms": [{"c": c, "factors": {}, "trans": [{"kind": kind, "var": name, "scale": scale}]}]}}


def where(body, **names):
    """`body`, where each name means its value. A later name may use an earlier one."""
    for name, value in reversed(names.items()):
        body = n(41, num(value) if isinstance(value, (int, float)) else value, body, var=name)
    return body


def summed(items, deep):
    """A sum no more than `deep` levels deep, one after another as far as that allows. Returns the node and
    each item's path."""
    if len(items) == 1:
        return items[0], [""]
    late = 1 if len(items) <= deep + 1 else deep           # what is left for a second chain, added last
    if late < 1:
        raise ValueError("Too many to add in so few levels.")
    (a, pa), (b, pb) = summed(items[:-late], deep - 1), summed(items[-late:], deep - 1)
    return add(a, b), [".children.0" + p for p in pa] + [".children.1" + p for p in pb]


def depth(x):
    """How many containers a value is nested in, at most."""
    return 1 + max((depth(v) for v in (x.values() if isinstance(x, dict) else x)), default=0) if isinstance(x, (dict, list)) else 0


def located(node, path=""):
    """Strip the labels from a tree and say where each labelled number stands."""
    places = {}

    def walk(x, at):
        for k, term in enumerate(x.get("scalarForm", {}).get("terms", ())):
            key = term.pop("mark", None)
            if key:
                places[key] = f"{at}.scalarForm.terms.{k}.c"
        for k, child in enumerate(x.get("children", ())):
            walk(child, f"{at}.children.{k}")
    walk(node, path)
    return node, places


def field(*pieces):
    """Colours in order: the first whose region holds the point is the one seen. (node, region or None)"""
    shape = dict(mode="AST", astDefinition=dict(input="x", pieces=[
        dict(mathNode=node, **({"where": region} if region else {})) for node, region in pieces]))
    if depth(shape) > DEEPEST:
        raise ValueError(f"This picture is {depth(shape)} containers deep; a Law could not write to it.")
    return dict(t="vector_field", v=shape)


# ---- a mark, a pool, a page ------------------------------------------------------------------------

# What a mark remembers: the ten numbers a Law writes and nothing else.
#   sx sy s0    s = sx*qx + sy*qy + s0, the distance along the stroke from the mark's middle, in GRAINs
#   hx hy h0    h, the same across it
#   l0 w0       the moments at which its length and its width would have been nothing
#   born        the moment it was made         mass    how much ink
KEYS = ("sx", "sy", "s0", "hx", "hy", "h0", "l0", "w0", "born", "mass")
BLANK = dict(sx=1.0, sy=SOME, s0=SOME, hx=SOME, hy=-1.0, h0=SOME, l0=UNBORN, w0=UNBORN, born=UNBORN, mass=SOME)


def mark(v=None):
    """A mark's expression, reading the page's `q`, `one` and `t`. Without numbers it is unborn."""
    v = dict(BLANK, **(v or {}))
    since = lambda key: larger(sub(var("t"), held(v[key], key)), 0)
    along = turned(matrix(*(held(v[k], k) for k in KEYS[:6]), 0, 0, 0), var("q"))
    ink = wave(2, "e", v["mass"], -1.0)
    ink["scalarForm"]["terms"][0]["mark"] = "mass"
    # T is (W, L, 0) and m is (s, h, 0), so m m . T / (L W) is s^2/L + h^2/W. Division answers 0 when its
    # divisor is 0, so an unborn mark is multiplied by the root of nothing.
    shown = smaller(times(since("born"), DAWN), var("one"))
    return where(times(ink, root(times(var("i"), shown))), T=vec(since("w0"), since("l0"), 0), m=along,
                 i=over(var("one"), times(part(var("T"), "x"), part(var("T"), "y"))),
                 e=times(dot(by_parts(var("m"), var("m")), var("T")), var("i")))


def pool(ink=(SOME,)*3, marks=(), kind=mark):
    """Eight marks of one ink. `ink` is what a unit of it takes out of red, green and blue light."""
    made = [located(kind(marks[k] if k < len(marks) else None))[0] for k in range(EACH)]
    total, paths = summed(made, 5)
    node, places = located(times(vec(*(held(c/SOAK, k) for c, k in zip(ink, "rgb"))), total))
    return node, dict(places, marks=[".children.1" + p for p in paths])


def page(pools=(), spin=SOME, lean=SOME, easel=FULL_PAGE):
    """The painting as a colour. Returns (node, places)."""
    pools = list(pools) + [pool()[0]]*(POOLS - len(pools))
    total, paths = summed([vec(1, 1, 1)] + [located(p)[0] for p in pools], 6)
    g = 1/(GRAIN*easel.zoom)
    paper_place = times(vec(terms((g, None, {"x": 1}), (-g*easel.across, None, {"width": 1}), (-g*easel.beside, None, {"height": 1})),
                            terms((g, None, {"y": 1}), (-g*easel.down, None, {"height": 1})), var("height")),
                        over(var("one"), var("height")))
    wheel = matrix(var("c"), var("s"), 0, times(-1, var("s")), var("c"), 0, 0, 0, 1)
    turn = lambda a, b: terms((spin, a, {"t": 1}), (lean, b, {}))
    place = lambda a, b: where(turned(wheel, paper_place), turn=turn(a, b), c=wave(1, "turn"), s=wave(0, "turn"))
    soaked = power(where(total, one=1, q=place("spin", "lean")), -SOAK)
    # The paper's fibre turns with it. It has numbers of its own for the wheel, so those are written twice.
    fibre = times(vec(1, 1, 1), times(n(29, by_parts(where(place("spin2", "lean2"), one=1), vec(0.55, 0.13, 1))), 0.014))
    node, places = located(by_parts(add(vec(*PAPER), fibre), soaked))
    return node, dict(places, pools=[".children.1.children.0" + ".children.1"*2 + p for p in paths[1:]])


# ---- the desk --------------------------------------------------------------------------------------

# Inks by what they take out of light, so two that overlap mix as paint does: yellow over blue is green.
INKS = dict(ink=(2.6, 2.4, 1.9), blue=(2.7, 0.95, 0.12), rose=(0.10, 2.3, 0.95), sun=(0.03, 0.36, 2.9),
            leaf=(1.9, 0.30, 1.7), violet=(1.25, 2.1, 0.25))
WIDTHS = (0.0045, 0.010, 0.026)                         # brushes, in frame heights
INK_AT = {k: 0.20 + 0.066*i for i, k in enumerate(INKS)}
WIDTH_AT = [0.645, 0.700, 0.770]
PAGE_AT, WHEEL_AT = 0.085, 0.870
TIME_AT = 1 - BELOW/2                                   # down; the two below are across, in frame heights
PACE_AT = {-2: 0.16, 0: 0.215, 1: 0.27}                 # backwards, still, forwards
SOUND_AT = TIME_AT                                      # its button is in the corner where the strips meet
TRACK = (0.345, 0.07)                                   # the timeline's start, and its end from the right
HALF_LIFE = 60.0                                        # seconds at the timeline's middle
LEAF_AT, LEAF_TRACK = LEFT/2, (0.345, 0.125)            # a desk with a second sheet: the button that turns to it, from the right


def seen(ink): return tuple(p*(1 + i*1.15/SOAK)**-SOAK for p, i in zip(PAPER, ink))


def disc_of(place, middle, r): return sub(far(place, middle), r)


def lay(shape, colour, under=DESK):
    """How a shape changes the colour under it, where it covers the pixel. `shape` is a distance, below 0 inside."""
    return times(vec(*(c - u for c, u in zip(colour, under))), unit(sub(0.5, times(shape, var("height")))))


def desk(ink_at, width_at, pace_at, warn=SOME, spin=SOME, lean=SOME, sound=1.0, leaf=False):
    """The two strips where inks, brushes and time are chosen. Returns [(node, region)], [places].

    Each strip is the desk's colour plus, for each shape, how much of the pixel it covers times how far its
    colour is from what is under it. No two shapes cross, unless one lies wholly on another."""
    at = lambda x, y: vec(x, y, 0)
    disc = lambda x, y, r: disc_of(var("a"), at(x, y), r)
    ring = lambda x, y, r: sub(size(disc(x, y, r)), 0.0016)
    box = lambda x, y, w, h: larger(sub(size(sub(var("X"), x)), w), sub(size(sub(var("Y"), y)), h))
    track = LEAF_TRACK if leaf else TRACK
    X, Y = over(var("x"), var("height")), over(var("y"), var("height"))
    mid = LEFT/2
    left = [vec(*DESK)]
    for name, y in INK_AT.items():
        left += [lay(disc(mid, y, 0.0235), RIM), lay(disc(mid, y, 0.0205), seen(INKS[name]), RIM)]
    left += [lay(disc(mid, y, w*0.95), RIM) for w, y in zip(WIDTHS, WIDTH_AT)]
    left += [lay(ring(mid, held(ink_at, "inkAt"), 0.0285), RIM), lay(ring(mid, held(width_at, "widthAt"), 0.0305), RIM)]
    sheet = box(mid, PAGE_AT, 0.0165, 0.0215)
    left += [lay(sheet, RIM), times(lay(sheet, (0.95, 0.25, 0.22), RIM), held(warn, "warn"))]
    # The wheel's button is a small wheel, turning as the paper does.
    along = lambda c, s: size(add(times(c, sub(var("X"), mid)), times(s, sub(var("Y"), WHEEL_AT))))
    spokes = larger(smaller(along(var("c"), var("s")), along(var("s"), times(-1, var("c")))), disc(mid, WHEEL_AT, 0.0215))
    left += [lay(ring(mid, WHEEL_AT, 0.0235), RIM), lay(where(sub(spokes, 0.0012), turn=terms((spin, "spin", {"t": 1}), (lean, "lean", {})),
                                                             c=wave(1, "turn"), s=wave(0, "turn")), RIM)]

    # Sound is a note, ringed while it is on.
    left += [lay(disc(mid - 0.004, SOUND_AT + 0.0075, 0.0062), RIM), lay(box(mid + 0.0014, SOUND_AT - 0.003, 0.0011, 0.0110), RIM),
             times(lay(ring(mid, SOUND_AT, 0.0235), RIM), held(sound, "sound"))]

    def arrow(x, way):                                      # a triangle: three half planes
        ahead, aside = times(way, sub(var("X"), x)), size(sub(var("Y"), TIME_AT))
        return larger(sub(-0.0085, ahead), add(times(0.87, aside), sub(times(0.5, ahead), 0.0055)))
    still = PACE_AT[0]
    long = sub(over(var("width"), var("height")), sum(track))
    knob = disc(add(track[0], times(var("long"), over(sub(var("t"), 1), add(var("t"), HALF_LIFE - 1)))), TIME_AT, 0.0125)
    line = larger(larger(sub(track[0], var("X")), sub(var("X"), add(track[0], var("long")))), sub(size(sub(var("Y"), TIME_AT)), 0.0014))
    under = [vec(*DESK), lay(arrow(PACE_AT[1], 1), RIM), lay(arrow(PACE_AT[-2], -1), RIM),
             lay(box(still - 0.006, TIME_AT, 0.0028, 0.0115), RIM), lay(box(still + 0.006, TIME_AT, 0.0028, 0.0115), RIM),
             lay(ring(held(pace_at, "paceAt"), TIME_AT, 0.0245), RIM),
             lay(larger(line, sub(0, knob)), (0.42, 0.42, 0.44)), lay(knob, (0.97, 0.72, 0.30))]
    if leaf:                                                # a leaf, folded in six: the paper's other side
        bx = sub(sub(over(var("width"), var("height")), LEAF_AT), var("X"))
        by = sub(var("Y"), TIME_AT)
        fold = smaller(size(by), smaller(size(add(times(.866, bx), times(.5, by))), size(sub(times(.866, bx), times(.5, by)))))
        out = root(add(times(bx, bx), times(by, by)))
        under += [lay(sub(size(sub(out, 0.0235)), 0.0016), RIM), lay(larger(sub(fold, 0.0015), sub(out, 0.0165)), RIM)]
    names = dict(X=X, Y=Y, a=vec(var("X"), var("Y"), 0))
    made = [located(where(summed(left, 8)[0], **names)), located(where(summed(under, 8)[0], **names, long=long))]
    return list(zip((node for node, _ in made), (sub(X, LEFT), sub(1 - BELOW, Y)))), [places for _, places in made]


def around(easel):
    """What is seen past the edges of a page that does not fill the desk: a lamp's light on it, and a thin gilt edge."""
    left, top, right, bottom = easel.edges
    out = lambda middle, half, at, whole: larger(sub(size(sub(var(at), times(middle, var(whole)))), times(half, var(whole))), 0)
    d = over(root(add(times(var("a"), var("a")), times(var("b"), var("b")))), var("height"))
    glow = wave(2, "d", 1.0, -7.0)
    edge = unit(times(sub(0.0042, var("d")), var("height")))
    lit = add(add(vec(*DESK), times(vec(.20, .145, .085), glow)), times(vec(.60, .45, .22), edge))
    return where(lit, a=out((left + right)/2, (right - left)/2, "x", "width"), b=out((top + bottom)/2, (bottom - top)/2, "y", "height"), d=d)


def canvas(pools=(), ink="blue", width=1, pace=1, warn=SOME, spin=SOME, lean=SOME, sound=1.0, easel=FULL_PAGE, leaf=False):
    """Everything shown, and the path of every number a Law may write in it."""
    strips, (left, under) = desk(INK_AT[ink], WIDTH_AT[width], PACE_AT[pace], warn, spin, lean, sound, leaf)
    node, places = page(pools, spin, lean, easel)
    root_of = "astDefinition.pieces.{}.mathNode".format
    out = {k: root_of(0) + p for k, p in left.items() if k not in ("spin", "lean")}
    out.update({k: root_of(1) + p for k, p in under.items()})
    out.update(pools=[root_of(2) + p for p in places["pools"]],
               **{k: [root_of(0) + left[k], root_of(2) + places[k], root_of(2) + places[k + "2"]] for k in ("spin", "lean")})
    if not easel.edges:
        return field(*strips, (node, None)), out
    left, top, right, bottom = easel.edges
    beyond = lambda low, high, at, whole: larger(sub(times(low, var(whole)), var(at)), sub(var(at), times(high, var(whole))))
    return field(*strips, (node, larger(beyond(left, right, "x", "width"), beyond(top, bottom, "y", "height"))), (around(easel), None)), out


# ---- the same mathematics in plain Python, for checking ---------------------------------------------

def place(x, y, width, height, t, spin=SOME, lean=SOME, easel=FULL_PAGE):
    """A pixel's place on the paper, in GRAINs from its centre."""
    grain = GRAIN*easel.zoom
    px, py = (x - width*easel.across - easel.beside*height)/height/grain, (y - easel.down*height)/height/grain
    a = spin*t + lean
    return math.cos(a)*px + math.sin(a)*py, -math.sin(a)*px + math.cos(a)*py


def closed_form(pools, qx, qy, t):
    """What is left of red, green and blue light, from the heat equation's solution in frame heights."""
    ink = [0.0]*3
    for colour, marks in pools:
        for m in marks:
            L, W = (t - m["l0"])*SPREAD, (t - m["w0"])*SPREAD
            shown = min(1, DAWN*(t - m["born"]))
            if shown <= 0:
                continue
            s, h = (GRAIN*(m[a + "x"]*qx + m[a + "y"]*qy + m[a + "0"]) for a in "sh")
            c = SPREAD*m["mass"]*math.exp(-(s*s/L + h*h/W))/math.sqrt(L*W)*math.sqrt(shown)
            ink = [i + c*k for i, k in zip(ink, colour)]
    return tuple((1 + i/SOAK)**-SOAK for i in ink)


def drawn(ax, ay, bx, by, t, width):
    """The mark a hand makes moving from A to B at time t. All lengths in GRAINs."""
    gap = math.hypot(bx - ax, by - ay)
    c, s = ((bx - ax)/gap, (by - ay)/gap) if gap > 1e-3 else (1.0, 0.0)
    mx, my = (ax + bx)/2, (ay + by)/2
    v = dict(sx=c, sy=s, s0=-(c*mx + s*my), hx=s, hy=-c, h0=c*my - s*mx, l0=t - (REACH*gap)**2 - width**2, w0=t - width**2,
             born=t - 1/DAWN, mass=gap*width/math.sqrt(math.pi) + DOT*width**2)
    return {k: x + SOME for k, x in v.items()}


# ---- what the ink sounds like ------------------------------------------------------------------------

# Each ink's voice is a sum of dying sines: (how many times the note's own frequency, how loud). The leaf's are
# those of a struck bar, and the violet's two nearly agree, so they beat. The first is always the note itself.
VOICES = dict(ink=((1, .62), (2, .16)), blue=((1, .56), (2, .06), (3, .16)), rose=((1, .44), (2, .22), (3, .12)),
              sun=((1, .56), (4, .22)), leaf=((1, .54), (2.756, .20), (5.404, .06)), violet=((1, .38), (1.008, .38)))
LOWEST, OCTAVES, RINGS, DIES = 110.0, 3, 0.9, 5.5       # hertz; a note's seconds; how fast the lowest fades, a second


def voice(name, chord=(1,)):
    """An ink's waveform as the engine keeps one: mathematics, written out as text. A chord is several at once, as loud
    together as one alone at the loudest."""
    import json
    tones = [dict(c=c/len(chord), factors={}, trans=[dict(kind=2, var="t", scale=-DIES*k**.5), dict(kind=0, var="t", scale=math.tau*LOWEST*k*above)])
             for above in chord for k, c in VOICES[name]]
    return json.dumps(dict(input="t", pieces=[dict(mathNode=dict(op=0, scalarForm=dict(terms=tones)))]))


def pitch(m):
    """The note of a mark: how high its middle is on the paper, in steps of a five-note scale."""
    down = -(m["s0"]*m["sy"] + m["h0"]*m["hy"])*GRAIN
    return step_note(math.floor(max(0, min(5*OCTAVES, 5*OCTAVES*(.5 - down/(1 - BELOW))))))


def step_note(step): return LOWEST*2**(math.floor(12*step/5)/12)


SOFT, FULL = .12, .07                                   # how loud the finest brush could be, and more for each GRAIN of width


def loudness(m): return SOFT + FULL*math.sqrt(m["born"] + 1/DAWN - m["w0"])
