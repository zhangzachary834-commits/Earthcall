"""The mathematics behind scripts/garden_radiance.py: scenery for Astra's Garden Room family.

Commissioned by Zach, 2026-12-23: "MAKE EVERYTHING SHES BEEN WORKING ON AESTHETICALLY WAY MORE
BEAUTIFUL AND AWE INSPIRING", with the limit "DONT TOUCH THE UNDERLYING FUNCTIONALITY FOR NOW
THOUGH". So everything here is light, stone, water and paint. Nothing here acts.

Two ideas carry it.

SCENERY THE POINTER PASSES THROUGH. Astra's rooms mean something by empty space: a click there
must touch nothing (her walkthrough asserts it). Drawing marches a Field's exact mathematics, but
pointing reads a mesh of it, sampled every `fieldCellSize`. A Field sampled more coarsely than its
own features holds no triangles, so it is seen and never touched, and nothing collides with it.
`scenery()` authors that, and tests/zones/garden_radiance_test.py checks the samples.

LIGHT AS A MATERIAL'S OWN RESPONSE. `environmentResponseExpr` reads the surface normal n and the
direction to the eye wo. So polished stone and gold can answer the sky they stand under, and move
with it, with no highlight constant anywhere.

Claude Code / session_01XS3MrXotdYBaqrKqtcZUhm / 2026-12-24.
"""
from __future__ import annotations

import math

import zone_deepening_math as deep
from zone_deepening_math import (  # noqa: F401  (re-exported vocabulary)
    P, T, WHITE, X, Y, Z, abs_, add, c, clamp, component, cos_, div, dot_, exp_, floor3, hyp, length_,
    let, max_, min_, mul, n, noise, piecewise, poly, pow_, pv, sin_, smoothish, sq, sqrt_, sub, v, vec3)

AGENT = "Claude Code / session_01XS3MrXotdYBaqrKqtcZUhm / Garden Radiance 2026-12-24"
COMMISSION = ("Zach, 2026-12-23: MAKE EVERYTHING SHES BEEN WORKING ON AESTHETICALLY WAY MORE BEAUTIFUL AND "
              "AWE INSPIRING. DONT TOUCH THE UNDERLYING FUNCTIONALITY FOR NOW THOUGH")
PREFIX = "radiance-"
EYE = (0.0, 0.9, 6.0)                    # where the Garden Room host stands the Person, looking down -z
FOCAL = 360.0 / math.tan(math.radians(22.5))      # points per unit tangent, 45 degrees over 720 points

_fresh = [0]


def name(stem):
    """A binding name used once, so nested helpers can never capture one another's."""
    _fresh[0] += 1
    return f"{stem}{_fresh[0]}"


_scene = ["radiance"]


def begin(scene=""):
    """Start a scene. Numbering starts again, so building it twice writes the same bytes. Its name
    goes into every handle: Materials are one register across all Zones, and two rooms that each
    called something `floor` would share one floor."""
    _fresh[0] = 0
    _scene[0] = PREFIX + scene if scene else PREFIX.rstrip("-")


def named(handle):
    return f"{_scene[0]}-{handle}"


def held(value, body):
    """let k = value in body(k)."""
    k = name("k")
    return let(k, value, body(v(k)))


# ---------------------------------------------------------------- small vocabulary
def had(a, b):
    return {"op": 9, "children": [n(a), n(b)]}


def unit(a):
    return {"op": 10, "children": [n(a)]}


def weight(m, env=None):
    """How much text this expression lowers to: a Let is written out again at every use."""
    env = env or {}
    if not isinstance(m, dict):
        return 1
    if m.get("op") == 41:
        value, body = m["children"]
        return weight(body, dict(env, **{m["var"]: weight(value, env)}))
    if m.get("op") == 1:
        return env.get(m.get("var"), 1)
    total = 1
    for term in m.get("scalarForm", {}).get("terms", []):
        total += sum(env.get(k, 1) * max(1, abs(int(p))) for k, p in term.get("factors", {}).items())
        total += sum(1 + env.get(t["var"], 1) for t in term.get("trans", []))
    return total + sum(weight(k, env) for k in m.get("children", []))


def mix(a, b, t):
    """a to b as t goes 0 to 1, written so that the lighter of a and t is the one written twice."""
    if weight(a) <= weight(t):
        return add(a, mul(t, sub(b, a)))
    return add(mul(sub(1.0, t), a), mul(t, b))


def ease(a, lo, hi):
    """Smoothstep from lo to hi."""
    return held(smoothish(a, lo, hi), lambda s: mul(s, s, sub(3.0, mul(2.0, s))))


def ln_(var, coef=1.0):
    return {"op": 0, "scalarForm": {"terms": [{"c": float(coef), "factors": {},
            "trans": [{"kind": 3, "var": var, "scale": 1.0, "shift": 0.0}]}]}}


def wave(a, scale=1.0, shift=0.0, coef=1.0):
    k = name("w")
    return let(k, a, sin_(k, scale, shift, coef))


def decay(a, rate=1.0, coef=1.0):
    """coef * exp(-rate * a), with a held in [0, 40/rate] so a zero factor never meets an infinity."""
    k = name("e")
    return let(k, clamp(a, 0.0, 40.0 / rate), exp_(k, -rate, 0.0, coef))


def rgb(*a):
    return vec3(*a)


def glsl(hexed, gain=1.0):
    h = hexed.lstrip("#")
    return vec3(*[round(int(h[i:i + 2], 16) / 255.0 * gain, 4) for i in (0, 2, 4)])


def ramp(t, *stops):
    """Colour stops [(t0, colour), ...] joined by smoothsteps."""
    out = stops[0][1]
    for (lo, _), (hi, col) in zip(stops, stops[1:]):
        out = mix(out, col, ease(t, lo, hi))
    return out


def fbm(a, b, cc, octaves=3, gain=0.5, lacunarity=2.03):
    total, amp, f = [], 1.0, 1.0
    for i in range(octaves):
        total.append(mul(amp, noise(mul(f, a), mul(f, b), add(cc, 7.3 * i))))
        amp *= gain
        f *= lacunarity
    return add(*total)


def box2(a, b, ha, hb):
    """Distance to a rectangle, exact outside and inside."""
    qa, qb = sub(abs_(a), ha), sub(abs_(b), hb)
    return add(hyp(max_(qa, 0.0), max_(qb, 0.0)), min_(max_(qa, qb), 0.0))


def box3(a, b, d, ha, hb, hd, r=0.0):
    qa, qb, qd = sub(abs_(a), ha - r), sub(abs_(b), hb - r), sub(abs_(d), hd - r)
    out = sqrt_(add(sq(max_(qa, 0.0)), sq(max_(qb, 0.0)), sq(max_(qd, 0.0))))
    return sub(add(out, min_(max_(max_(qa, qb), qd), 0.0)), r)


def mod_centre(a, period):
    """a, measured from the middle of its nearest cell."""
    cell = component(floor3(vec3(add(mul(a, 1.0 / period), 0.5), 0.0, 0.0)), "x")
    return sub(a, mul(period, cell))


# ---------------------------------------------------------------- what a surface gives back
NX, NY, NZ = (component(v("n"), k) for k in "xyz")
WO = vec3(v("wo.x"), v("wo.y"), v("wo.z"))


def mirrored_eye():
    """The direction a polished surface looks when the eye looks at it."""
    return sub(mul(2.0, dot_(v("n"), WO), v("n")), WO)


def grazing(power=5.0):
    return pow_(clamp(sub(1.0, abs_(dot_(v("n"), WO)))), power)


def answer(sky, ground, sun=None, toward=(0.0, 1.0, 0.0), where=1.0):
    """What a matt surface returns: sky above, ground below, and a sun from one side."""
    light = mix(ground, sky, add(0.5, mul(0.5, NY)))
    if sun is not None:
        ln = math.sqrt(sum(a * a for a in toward))
        facing = clamp(dot_(v("n"), vec3(*[a / ln for a in toward])))
        light = add(light, mul(where, facing, sun))
    return had(had(v("surfaceColor"), v("environmentRadiance")), light)


# ---------------------------------------------------------------- beings
def provenance(called, role, author):
    return {"displayName": pv("string", called), "radiance.role": pv("string", role),
            "authors": pv("list", [pv("string", author)]), "injected_by": pv("string", AGENT),
            "commission": pv("string", COMMISSION)}


def evaluate(m, env):
    """One number of an expression at one place: enough of OntoMath to check a shape by."""
    if not isinstance(m, dict):
        return float(m)
    op, kids = m["op"], m.get("children", [])
    if op == 0:
        total = 0.0
        for term in m["scalarForm"]["terms"]:
            x = term["c"]
            for k, p in term.get("factors", {}).items():
                x *= env[k] ** p
            for t in term.get("trans", []):
                a = t["scale"] * env[t["var"]] + t["shift"]
                x *= (math.sin, math.cos, math.exp, math.log)[t["kind"]](a)
            total += x
        return total
    if op == 1:
        return env[m["var"]]
    if op == 41:
        return evaluate(kids[1], dict(env, **{m["var"]: evaluate(kids[0], env)}))
    if op == 2:
        return tuple(evaluate(k, env) for k in kids)
    if op == 3:
        return evaluate(kids[0], env)["xyz".index(m["arg"])]
    if op == 12 and m["arg"] == "Floor":
        return tuple(math.floor(k) for k in evaluate(kids[0], env))
    x = [evaluate(k, env) for k in kids]
    if op == 4:
        return sum(x)
    if op == 6:
        return math.prod(x)
    if op == 26:
        return min(max(x[0], x[1]), x[2])
    simple = {5: lambda: x[0] - x[1], 20: lambda: min(x), 21: lambda: max(x), 23: lambda: x[0] / x[1], 24: lambda: x[0] ** x[1],
              25: lambda: abs(x[0]), 27: lambda: math.sqrt(max(x[0], 0.0))}
    if op not in simple:
        raise ValueError(f"evaluate: a shape here may not use op {op}")
    return simple[op]()


def untouchable(sdf, half):
    """True when every sample is in open air, so the mesh is empty and no click can land on it."""
    steps = [-1.0, -0.5, 0.0, 0.5, 1.0]
    return all(evaluate(sdf, {"x": i * half[0], "y": j * half[1], "z": k * half[2]}) > 1e-3
               for i in steps for j in steps for k in steps)


def scenery(handle, called, role, centre, half, sdf, author):
    """A Field to be looked at. The cell is as wide as the being, so pointing samples it at five
    places an axis. If any of them is inside the shape this refuses, rather than author something
    that could take a click meant for one of Astra's."""
    if "op" not in sdf:
        raise ValueError(f"{handle}: a shape is one expression, not pieces")
    if not untouchable(sdf, half):
        raise ValueError(f"{handle}: the pointer would find this; move its box")
    being = deep.field_object(named(handle), called, "", f"material.{named(handle)}", centre, half, sdf)
    being["authoredProperties"] = dict(provenance(called, role, author), pickPriority=pv("double", -1.0))
    being["fieldCellSize"] = 2.0 * max(half)
    return being


def at(node, by):
    """node with x, y, z read `by` farther along. A rewrite of the leaves, so it costs nothing."""
    shift = {k: float(d) for k, d in zip("xyz", by) if abs(d) > 1e-9}
    def go(m):
        if isinstance(m, dict):
            if m.get("op") == 1 and m.get("var") in shift:
                return poly((1.0, {m["var"]: 1}), (shift[m["var"]], {}))
            if "scalarForm" in m and any(set(t["factors"]) & set(shift) or any(f["var"] in shift for f in t.get("trans", []))
                                         for t in m["scalarForm"]["terms"]):
                raise ValueError("write a moved expression with X, Y, Z rather than poly on them")
            return {k: go(x) for k, x in m.items()}
        return [go(x) for x in m] if isinstance(m, list) else m
    return go(node)


def moved(node, by):
    """at(), for an expression or for one given in pieces."""
    if "pieces" not in node:
        return at(node, by)
    return dict(node, pieces=[dict(p, mathNode=at(p["mathNode"], by), **({"where": at(p["where"], by)} if "where" in p else {}))
                              for p in node["pieces"]])


def place(handle, called, role, origin, lo, hi, sdf, colour, response, author):
    """A shape and its Material, written about `origin` and needing the room from lo to hi. The box
    is that room, widened and slid along until the pointer's samples all fall in open air."""
    tries = [(0.0, 0.0)] + [(grow, slide) for grow in (0.06, 0.15, 0.3, 0.5, 0.8, 1.2, 1.8, 2.6) for slide in (0.0, 0.5, -0.5, 0.95, -0.95)]
    for axis in (None, 1, 0, 2):
        for grow, slide in tries:
            size = [0.5 * (b - a) for a, b in zip(lo, hi)]
            mid = [0.5 * (a + b) for a, b in zip(lo, hi)]
            if axis is not None:
                extra = max(size[axis] * grow, 0.4 * grow)
                size[axis] += extra
                mid[axis] += slide * extra
            if untouchable(at(sdf, mid), size):
                being = scenery(handle, called, role, [o + m for o, m in zip(origin, mid)], size, at(sdf, mid), author)
                return being, paint(handle, moved(colour, mid), moved(response, mid))
            if axis is None:
                break
    raise ValueError(f"{handle}: no box keeps the pointer's samples out of this")


def paint(handle, colour, response=None, opacity=1.0):
    m = deep.material(named(handle), 1.0, 0.0, 0.0, 1.0, colour)
    m["opacity"] = opacity
    if response is not None:
        m["environmentResponseExpr"] = response if "pieces" in response else piecewise(response)
    return m


def daylight(handle, called, role, chroma, author, origin=(0.0, 0.0, 0.0), ambient=0.2):
    """Light that only surrounds: radiance 0, so it draws no direct ray. chroma reads p and t. An
    ambient of 0.2 is unity: a white surface of ambient 1 then shows chroma exactly."""
    node = deep.light(named(handle), called, role, origin, (1, 1, 1), 1.0, ambient, 0.0, 0.0,
                      radiance=0.0, chroma=0.0)
    node["lightChroma"] = chroma if "pieces" in chroma else piecewise(chroma)
    node["authoredProperties"].update(provenance(called, role, author))
    return node


def lamp(handle, called, role, origin, colour, strength, author, gloss=0.0):
    """A directional giver for the works themselves: no ambient, and every surface authored here has
    diffuse 0, so it lights Astra's solids and nothing else."""
    node = deep.light(named(handle), called, role, origin, (1, 1, 1), 1.0, 0.0, strength, gloss,
                      radiance=1.0, chroma=vec3(*colour))
    node["authoredProperties"].update(provenance(called, role, author))
    return node


def bloom(handle, called, role, origin, half, density, colour, author):
    """A small medium that shines. Every room carries one, and it does two things: it glows, and it
    makes the renderer finish the world before it draws the controls. Without a medium or a Screen
    picture in the frame, scenery is drawn last and covers every button (EngineRender.cpp draws the
    2D beings, then WebGpuRenderer::endFrame flushes the world over them)."""
    node = deep.glow(named(handle), called, role, origin, half, density, colour)
    node["authoredProperties"].update(provenance(called, role, author))
    return node


def where(selector, node):
    """One piece of a Piecewise: node, wherever selector <= 0."""
    return {"mathNode": n(node), "where": selector}


def pieces(*ps):
    return {"input": "x", "pieces": [p if "mathNode" in p else {"mathNode": n(p)} for p in ps]}


def under(wrap, form):
    """Wrap every piece's value and region in the same bindings: Let binds within one expression."""
    return pieces(*[dict(p, mathNode=wrap(p["mathNode"]), **({"where": wrap(p["where"])} if "where" in p else {}))
                    for p in form["pieces"]])


def beyond(z, far, near):
    """far wherever a light's own z is at or below `z`, else near. A light's chroma takes intervals
    and no regions, and an interval is a real branch: nothing near ever pays for the far world."""
    return {"input": "z", "pieces": [{"mathNode": n(far), "hi": float(z)}, {"mathNode": n(near)}]}
