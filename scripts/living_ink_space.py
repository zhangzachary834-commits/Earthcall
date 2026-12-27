"""Living Ink's second sheet: paper whose space is folded, bent and stirred. Mathematics only; it touches no save.

Zach's AMS vision asks for "the limitless power and precision of a pure-math engine", "fractals, recursive sequences,
topology", in structures the hand can "smooth ... and sculpt ... and mold". On this sheet a stroke is made once and
repeated by the space it is made in. Three mirrors cut out one small triangle, and every place on the paper is a
reflection of a place in it. Two numbers say which space that is:

    petals    how many mirrors meet at the middle of a tile (4, 6 or 8)
    corners   how many tiles meet at each of their corners

Four squares to a corner lie flat. Three cannot, and close up into a sphere: the six squares of a cube. Five are too
many for a plane, and the space opens out like a saddle: Escher's Circle Limit. So one number carries the paper from a
sphere, through flat, to the hyperbolic plane, and it may stand anywhere between.

How it is done with no loop and nothing hidden. A place becomes three numbers (X, Y, T) on the curved sheet, with
K (X^2 + Y^2) + T^2 = 1, where K is the curvature. There a mirror of any of the three spaces is a matrix, one absolute
value, and a matrix back:

    fold across the diagonal, then across the axis and the tile's edge together:   v <- E |B |A |v|||

Every step names the last one once. That matters: the Screen pastes a named value's text wherever its name stands
(finding 1 of the plan), and the same fold written with every value named twice took 86 seconds to compile.

THE WHIRLPOOL turns the water about the middle by  phase * 1/(1 + r^2/a^2):  fast in the middle, still at the edge. The
ink is carried whole by it, so running time back unstirs it exactly. It spreads as it would in still water; true
stirred ink would also spread faster where the water shears, and this does not say so.

Claude Code / Claude Opus 5.6 / session 6c2bd01e-f5ce-44bb-8cec-0d52f456ffc2 / 2026-12-26.
"""
from __future__ import annotations

import math

import living_ink_picture as p
from living_ink_picture import (DESK, RIM, add, by_parts, disc_of, dot, held, larger, matrix, n, over, power, root, size,
                                smaller, sub, terms, times, turned, var, vec, wave, where)

POOLS = 6                                               # of eight marks each; the space repeats them
FOLDS = 4                                               # rounds of the three mirrors: tiles this far from the middle are inked
TILE = 0.155/p.GRAIN                                    # from a tile's middle to its edge, in GRAINs
EDDY = 0.13/p.GRAIN                                     # the whirlpool's size
STIR, STIRS = 1.7, 3.0                                  # radians a second at its middle, and how long one stir lasts
PETALS, CORNERS = (4, 6, 8), (2, 3, 4, 5, 6)
LATTICE = (0.020, 0.020, 0.085)                         # how dark the two inner mirrors and the tile's edge are drawn
EASEL = p.Easel(beside=0.0)                             # this page has a strip at each side, so it is in the middle

# The right strip, from the top, and the slider for `corners` in it.
PETALS_AT = dict(zip(PETALS, (0.085, 0.155, 0.225)))
BEND_AT = (0.365, 0.655)                                # where corners is 2, and where it is 6
STIR_AT = 0.800

def bend_at(corners): return BEND_AT[0] + (BEND_AT[1] - BEND_AT[0])*(corners - CORNERS[0])/(CORNERS[-1] - CORNERS[0])


def lens(petals, corners):
    """The space, as the three numbers a Law writes: the angle between the inner mirrors, and how far off the edge is."""
    c, s = math.cos(math.pi/petals), math.sin(math.pi/petals)
    return dict(c=c, s=s, C=math.cos(math.pi/corners)/s)        # C is that distance's cos on a sphere, 1 if flat, or cosh


def said():
    """The three matrices, as expressions of those numbers and D, which is 1 - C^2. Lengths are in units of S, which takes
    S and the curvature out of them: every number that stands here is written out many times on the Screen. A fold follows
    each of them, so a row may be given either sign."""
    c, s, C, D = map(var, "csCD")
    back = times(-1, c)
    return dict(A=matrix(c, s, 0, s, back, 0, 0, 0, 1), E=matrix(C, 0, -1, 0, 1, 0, D, 0, C),
                B=matrix(times(C, c), times(C, s), -1, s, back, 0, times(D, c), times(D, s), C))


# ---- the paper ------------------------------------------------------------------------------------------

def mark(v=None):
    """living_ink_picture.mark, naming its place on the paper once instead of twice. It costs one logarithm and one more
    exponential, and halves what the Screen has to read."""
    v = dict(p.BLANK, **(v or {}))
    number = lambda key: held(v[key], key)
    since = lambda key: over(var("one"), root(larger(sub(var("t"), number(key)), 0.01)))
    away = by_parts(turned(matrix(*(number(k) for k in p.KEYS[:6]), 0, 0, 0), var("q")), vec(var("a"), var("b"), 0))
    shown = smaller(larger(times(sub(var("t"), number("born")), p.DAWN), 0), var("one"))
    ink = wave(2, "e", v["mass"], -1.0)
    ink["scalarForm"]["terms"][0]["mark"] = "mass"
    return where(times(times(ink, times(var("a"), var("b"))), root(shown)), a=since("l0"), b=since("w0"),
                 l=n(11, away), g=wave(3, "l"), e=wave(2, "g", 1.0, 2.0))        # e is the length squared: exp(2 ln l)


def pool(ink=(p.SOME,)*3, marks=()): return p.pool(ink, marks, mark)


def place(tag):
    """A pixel's place (X, Y, T) on the bent paper, turned by the wheel and the water. `tag` begins its numbers' labels.
    Nothing is divided: the Screen writes a divisor out twice, to ask first whether it is 0. A named power of -1 is written
    once. (Written as `power(x, -1)` it hides from the graphics compiler that all the marks share one fold: 187 ms, not 18.)"""
    under = lambda *names: terms((1, None, {name: -1 for name in names}))
    g, e = 1/p.GRAIN, EASEL                             # x and y here are in GRAINs, times the window's height
    x = terms((g, None, {"x": 1}), (-g*e.across, None, {"width": 1}), *([(-g*e.beside, None, {"height": 1})] if e.beside else []))
    y = terms((g, None, {"y": 1}), (-g*e.down, None, {"height": 1}))
    k = terms((.25, None, {"D": 1, "S": -2, "far": 1}))         # a quarter of the curvature, times how far this is, squared
    phase = add(times(held(p.SOME, tag + "whirl"), n(26, var("t"), held(p.SOME, tag + "from"), held(1.0, tag + "until"))), held(p.SOME, tag + "wound"))
    angle = add(terms((p.SOME, tag + "spin", {"t": 1}), (p.SOME, tag + "lean", {})),
                times(phase, under("still")))
    # (x cos + y sin, y cos - x sin), so that the angle is written twice and not four times.
    turn = vec(times(wave(1, "angle"), under("height", "S")), times(wave(0, "angle"), under("height", "S")), sub(var("one"), k))
    return where(times(turned(matrix(x, y, 0, y, times(-1, x), 0, 0, 0, 1), turn), under("down")),
                 w=times(vec(x, y, 0), under("height")), far=dot(var("w"), var("w")), still=add(var("one"), terms((1/EDDY**2, None, {"far": 1}))),
                 down=add(var("one"), k), angle=angle)


def folded(shape, body, tag):
    """`body` of the place in the first tile of which this pixel is a reflection. It is a place in the space of C."""
    made, steps, v = said(), {}, var("v0")
    for i in range(FOLDS):
        for a in "ABE":
            v = turned(made[a], size(v))
        steps[f"v{i + 1}"], v = v, var(f"v{i + 1}")
    return where(body(size(v)), **{a: held(shape[a], tag + a) for a in "cs"}, S=times(TILE, larger(var("one"), var("C"))),
                 D=sub(var("one"), times(var("C"), var("C"))), v0=place(tag), **steps)


def page(pools=(), shape=None):
    """The folded paper as a colour. Returns (node, places)."""
    shape = shape or lens(6, 4)
    pools = list(pools) + [pool()[0]]*(POOLS - len(pools))
    ink, paths = p.summed([p.located(x)[0] for x in pools], 4)
    here = folded(shape, lambda v: add(by_parts(v, vec(var("S"), var("S"), 0)), vec(0, 0, 1)), "ink.")
    # The mirrors themselves, drawn as three lines of thin ink: how far a place is from each, all at once.
    from_mirrors = matrix(0, 1, 0, var("s"), times(-1, var("c")), 0, var("C"), 0, -1)
    lines = folded(shape, lambda v: dot(n(26, sub(vec(1, 1, 1), times(times(2.6, var("S")), size(turned(from_mirrors, v)))), vec(0, 0, 0), vec(1, 1, 1)), vec(*(a/p.SOAK for a in LATTICE))), "tile.")
    base = add(add(vec(1, 1, 1), times(vec(1, .9, .7), lines)), where(ink, q=here))
    # C is what changes while space is being bent, and a write into so large a picture costs 6 ms, so it stands once, out
    # here where both folds can see it. A second name out here would put the marks deeper than a Law can reach.
    names = dict(C=held(shape["C"] or p.SOME, "all.C"))
    node, places = p.located(where(by_parts(vec(*p.PAPER), power(where(base, one=1), -p.SOAK)), **names))
    inside = ".children.1" + ".children.1.children.0" + ".children.1" + ".children.1" + ".children.1"       # C, the power, one, the last of the sum, q
    out = {}
    for key, path in places.items():
        if "." in key:
            out.setdefault(key.split(".", 1)[1], []).append(path)
    return node, dict(out, pools=[inside + x for x in paths])


def opening():
    """What the sheet shows first: a few strokes in one tile, drawing themselves. Everything else is reflection."""
    r = TILE                                            # the tile's edge is at (1, 0)
    strokes = (("sun", .0075, 1.1, ((.05, .02), (.22, .035), (.38, .12), (.47, .27))), ("rose", .0050, 1.8, ((.97, .02), (.80, .10), (.62, .10), (.56, .20), (.64, .30))),
               ("blue", .0050, 2.5, ((1.0, .30), (.88, .24), (.80, .33), (.86, .45))), ("violet", .0040, 3.2, ((.30, .0), (.36, .055), (.47, .06), (.60, .0))))
    pools = []
    for ink, width, t, points in strokes:
        # A smooth curve through the points, cut into eight marks.
        ends = [points[0], *points, points[-1]]
        path = []
        for i in range(p.EACH + 1):
            u = i*(len(points) - 1)/p.EACH
            j = min(int(u), len(points) - 2)
            a, b, c, d = ends[j:j + 4]
            f = u - j
            path.append([r*.5*(2*b[k] + (c[k] - a[k])*f + (2*a[k] - 5*b[k] + 4*c[k] - d[k])*f*f + (3*b[k] - a[k] - 3*c[k] + d[k])*f**3) for k in (0, 1)])
        pools.append((p.INKS[ink], [p.drawn(*path[i], *path[i + 1], t + .16*i, width/p.GRAIN) for i in range(p.EACH)]))
    return pools


# ---- its desk ------------------------------------------------------------------------------------------

def strip(petals_at, corners_at):
    """The strip at the right: petals, the shape of space, and the whirlpool. (node, region), places."""
    at = lambda y: vec(p.LEFT/2, y, 0)
    disc = lambda y, r: disc_of(var("a"), at(y), r)
    ring = lambda y, r: sub(size(disc(y, r)), 0.0016)
    box = lambda y, w, h: larger(sub(size(sub(var("X"), p.LEFT/2)), w), sub(size(sub(var("Y"), y)), h))
    lay = p.lay
    made = [vec(*DESK)]
    for petals, y in PETALS_AT.items():                 # a flower of as many petals as there are mirrors: rays across a disc
        rays = []
        for i in range(petals//2):
            c, s = math.cos(math.tau*i/petals), math.sin(math.tau*i/petals)
            rays.append(size(terms((c, None, {"X": 1}), (s, None, {"Y": 1}), (-c*p.LEFT/2 - s*y, None, {}))))
        near = rays[0]
        for ray in rays[1:]:
            near = smaller(near, ray)
        made.append(lay(larger(sub(near, 0.0017), disc(y, 0.0195)), RIM))
    made.append(lay(ring(held(petals_at, "petalsAt"), 0.0265), RIM))
    top, bottom = BEND_AT
    made.append(lay(disc(top - 0.044, 0.0135), RIM))    # above the slider a ball, below it a star with hollow sides
    hollow = add(root(size(sub(var("X"), p.LEFT/2))), root(size(sub(var("Y"), bottom + 0.046))))
    made.append(lay(times(0.6, sub(times(hollow, hollow), 0.0185)), RIM))
    knob = disc(var("knob"), 0.0125)
    rail = box((top + bottom)/2, 0.0013, (bottom - top)/2)
    for q in CORNERS:
        rail = smaller(rail, box(bend_at(q), 0.0085, 0.0013))
    made += [lay(larger(rail, sub(0, knob)), (0.42, 0.42, 0.44)), lay(knob, (0.97, 0.72, 0.30))]
    # The whirlpool: two lines, bent by how far out they are.
    along = lambda c, s: size(add(times(c, sub(var("X"), p.LEFT/2)), times(s, sub(var("Y"), STIR_AT))))
    arms = where(larger(sub(smaller(along(var("c"), var("s")), along(var("s"), times(-1, var("c")))), 0.0014), disc(STIR_AT, 0.0215)),
                 far=n(15, var("a"), at(STIR_AT)), c=wave(1, "far", 1.0, 95.0), s=wave(0, "far", 1.0, 95.0))
    made += [lay(ring(STIR_AT, 0.0235), RIM), lay(arms, RIM)]
    side = sub(over(var("width"), var("height")), over(var("x"), var("height")))
    node, places = p.located(where(p.summed(made, 8)[0], knob=held(corners_at, "cornersAt"), X=side, Y=over(var("y"), var("height")), a=vec(var("X"), var("Y"), 0)))
    return (node, sub(side, p.LEFT)), places


def canvas(pools=(), petals=6, corners=4, ink="blue", width=1, pace=1, **desk):
    """The whole second sheet, and the path of every number a Law may write in it."""
    strips, (left, under) = p.desk(p.INK_AT[ink], p.WIDTH_AT[width], p.PACE_AT[pace], leaf=True, **desk)
    right, mine = strip(PETALS_AT[petals], bend_at(corners))
    node, places = page(pools, lens(petals, corners))
    at = "astDefinition.pieces.{}.mathNode".format
    out = {k: at(0) + v for k, v in left.items() if k not in ("spin", "lean")}
    out.update({k: at(1) + v for k, v in under.items()}, **{k: at(2) + mine[k] for k in ("petalsAt", "cornersAt")})
    out.update({k: [at(3) + v for v in x] for k, x in places.items()})
    for k in ("spin", "lean"):
        out[k].insert(0, at(0) + left[k])
    return p.field(*strips, right, (node, None)), out


# ---- the same mathematics in plain Python, for checking ---------------------------------------------------

def curved(shape):
    """k, a quarter of the curvature, and S, the edge's sine, length or sinh: lengths here are in GRAINs, not in S."""
    S = TILE*max(1, shape["C"])
    return (1 - shape["C"]**2)/(S*S)/4, S


def home(x, y, width, height, t, shape, spin=p.SOME, lean=p.SOME, whirl=0, start=0, until=1, wound=0):
    """The place in the first tile of which a pixel is a reflection, in GRAINs."""
    px, py = (x - width*EASEL.across - EASEL.beside*height)/height/p.GRAIN, (y - EASEL.down*height)/height/p.GRAIN
    far = px*px + py*py
    a = spin*t + lean + (whirl*min(max(t, start), until) + wound)/(1 + far/EDDY**2)
    px, py = math.cos(a)*px + math.sin(a)*py, math.cos(a)*py - math.sin(a)*px
    (k, S), c, s, C = curved(shape), shape["c"], shape["s"], shape["C"]
    down = 1 + k*far
    X, Y, T = px/down, py/down, (1 - k*far)/down
    for _ in range(FOLDS):
        X, Y, T = abs(X), abs(Y), abs(T)
        X, Y = c*X + s*Y, abs(c*Y - s*X)                # across the diagonal
        off, T = C*(c*X + s*Y) - S*T, abs(4*k*S*(c*X + s*Y) + C*T)      # how far beyond the edge, and there
        Y = abs(s*X - c*Y)
        off = abs(off)
        X, T = S*T - C*off, 4*k*S*off + C*T
    return abs(X), abs(Y)


def light(pools, shape, x, y, width, height, t, **turned):
    """What is left of red, green and blue light there: the ink of the heat equation, and the thin lines of the mirrors."""
    u, v = home(x, y, width, height, t, shape, **turned)
    kept, (k, S) = p.closed_form(pools, u, v, t), curved(shape)
    T = math.sqrt(max(0, 1 - 4*k*(u*u + v*v)))
    off = (abs(v), abs(shape["c"]*v - shape["s"]*u), abs(shape["C"]*u - S*T))
    lines = sum(a/p.SOAK*min(1, max(0, 1 - 2.6*d)) for a, d in zip(LATTICE, off))
    return tuple((k**(-1/p.SOAK) + tint*lines)**-p.SOAK for k, tint in zip(kept, (1, .9, .7)))
