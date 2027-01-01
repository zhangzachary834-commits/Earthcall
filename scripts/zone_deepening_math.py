"""OntoMath vocabulary shared by scripts/deepen_three_zones.py.

Commissioned by Zach, 2026-12-23: "GO INTO SEVERAL ZONES AND MAKE THEM WAY COOLER", then
"DONT ADD A NEW LINE OF PRODUCTION CPP FOR THIS". Everything here emits authored data.
The constructors come from scripts/author_merry_dancers.py; what is added here is:

  bays             one authored bay becomes sixteen, or one pillar twelve
  the living sky   a sky that MOVES, with no engine change

THE LIVING SKY. The Merry Dancers record lists a still radiance-field sky as a known limit:
a Material's colorExpr binds no time coordinate, so a moving sky "needs either a time
binding on material colour (an engine change) or a Law-driven parameter". There is a third
way, and it is already in the substrate. A FieldNode light's `lightChroma` binds t, and it
reaches a surface through the ambient term, which ignores the surface normal. So the dome
is a plain white surface and its LIGHT is the sky: chroma(p, t) = L(direction, t). Two
gates keep it honest: rho = 0, so it casts no direct light and marches no shadow ray, and
a radius gate, so nothing inside the dome is tinted by it.

Claude Code / session session_01XS3MrXotdYBaqrKqtcZUhm / 2026-12-23.
"""
from __future__ import annotations

import hashlib
import json
import math
import struct

import author_merry_dancers as merry
from author_merry_dancers import (  # noqa: F401  (re-exported vocabulary)
    abs_, add, c, clamp, component, div, floor3, let, min_, mul, n, noise, piecewise,
    pow_, pv, sin_, sqrt_, sub, v, vec3)

PERSON = "Zach"
AGENT = "Claude Code / session_01XS3MrXotdYBaqrKqtcZUhm"
COMMISSION = "Zach, 2026-12-23: GO INTO SEVERAL ZONES AND MAKE THEM WAY COOLER"
X, Y, Z, T, P = v("x"), v("y"), v("z"), v("t"), v("p")
WHITE = vec3(1.0, 1.0, 1.0)


# ---------------------------------------------------------------- scalar vocabulary
def max_(a, b):
    """Op 21 is max(a, b): CSG Intersection and the scalar maximum are one formula."""
    return {"op": 21, "children": [n(a), n(b)]}


def length_(a):
    return {"op": 11, "children": [a]}


def dot_(a, b):
    return {"op": 7, "children": [a, b]}


def exp_(var, scale=1.0, shift=0.0, coef=1.0):
    return {"op": 0, "scalarForm": {"terms": [{"c": float(coef), "factors": {},
            "trans": [{"kind": 2, "var": var, "scale": float(scale), "shift": float(shift)}]}]}}


def cos_(var, scale=1.0, shift=0.0, coef=1.0):
    return {"op": 0, "scalarForm": {"terms": [{"c": float(coef), "factors": {},
            "trans": [{"kind": 1, "var": var, "scale": float(scale), "shift": float(shift)}]}]}}


def poly(*terms):
    """Sum of coefficient * product(var^power): one ScalarForm leaf, so a rotation or a
    plane costs one node rather than a tree. poly((2, {"x": 1}), (1, {})) = 2x + 1."""
    return {"op": 0, "scalarForm": {"terms": [{"c": float(k), "factors": {a: float(b) for a, b in f.items()}}
                                              for k, f in terms]}}


def leaf(*terms):
    """One ScalarForm: a sum of coefficient * product(var^power) * product(sin | cos | exp | ln).
    leaf((2, {"a": 1}, ("exp", "b", -3))) = 2 a exp(-3 b)."""
    kinds = {"sin": 0, "cos": 1, "exp": 2, "ln": 3}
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


def lets(pairs, x):
    for name, value in reversed(pairs):
        x = let(name, value, x)
    return x


def unit(a):
    """A vector's direction."""
    return {"op": 10, "children": [a]}


def powr(a, e, name="pw"):
    """a^e for a > 0, as exp(e ln a). The engine's own power is a function of seven branches, written
    into the shader at each use. Where one powr reads another, give one of them another name."""
    return let(name, a, let(name + "l", leaf((1, {}, ("ln", name, 1))), leaf((1, {}, ("exp", name + "l", e)))))


def exp_of(rate, x):
    """exp(rate * x) of any expression."""
    return let("xe", x, leaf((1, {}, ("exp", "xe", rate))))


def matrix(rows):
    return {"op": 30, "rows": len(rows), "cols": len(rows[0]), "children": [n(x) for row in rows for x in row]}


def matrix_sum(all_):
    """Added in pairs, so that the brackets nest log2 deep."""
    all_ = list(all_)
    while len(all_) > 1:
        all_ = [{"op": 32, "children": [all_[i], all_[i + 1]]} if i + 1 < len(all_) else all_[i] for i in range(0, len(all_), 2)]
    return all_[0]


def matrix_times(k, m):
    return {"op": 34, "children": [k, m]}


def matrix_product(a, b):
    return {"op": 35, "children": [a, b]}


def matrix_on(m, x):
    return {"op": 36, "children": [m, x]}


def cut_on(axis, *pieces):
    """(lo, hi, value) ... : a field cut across one coordinate, each piece worked out only where it holds."""
    return {"input": axis, "pieces": [dict({"mathNode": value}, **({} if lo is None else {"lo": float(lo)}), **({} if hi is None else {"hi": float(hi)}))
                                      for lo, hi, value in pieces]}


def sq(a):
    return pow_(a, 2.0)


def hyp(a, b):
    return sqrt_(add(mul(a, a), mul(b, b)))


def smoothish(a, lo, hi):
    """Linear ramp 0..1 over [lo, hi]."""
    return clamp(div(sub(a, lo), hi - lo))


def bays(count, offset_deg, body, a="a", b="b", xv="x", zv="z"):
    """Bind (a, b) for a count-gon about the vertical axis: a is the distance outward along
    the nearest of the count directions, b the sideways offset from it. One authored bay
    becomes count of them.

    a is the largest projection onto those directions and b = sqrt(r^2 - a^2), so nothing
    nests. That matters because Let lowers to the bound expression's TEXT at every use, and
    a chain of reflections would triple it per fold. count must be a multiple of 4 and the
    directions symmetric under |x| and |z|, which offsets 0 and 180/count both are."""
    return let("ax", abs_(v(xv)), let("az", abs_(v(zv)), let(a, _outward(count, offset_deg),
           let(b, sqrt_(max_(poly((1, {"ax": 2}), (1, {"az": 2}), (-1, {a: 2})), 0.0)), body))))


def _outward(count, offset_deg):
    """The largest projection of (ax, az) onto count evenly spaced directions."""
    step = 360.0 / count
    angles = [offset_deg + k * step for k in range(count // 4 + 1) if offset_deg + k * step <= 90.0 + 1e-6]
    flats = [poly((math.cos(math.radians(g)), {"ax": 1}), (math.sin(math.radians(g)), {"az": 1})) for g in angles]
    while len(flats) > 1:
        flats = [max_(flats[i], flats[i + 1]) if i + 1 < len(flats) else flats[i] for i in range(0, len(flats), 2)]
    return flats[0]


def from_nearest(count, radius, offset_deg=0.0):
    """The SQUARE of the distance from the nearest of count upright axes that stand in a circle of
    that radius. For the a and b of bays(), (a - R)^2 + b^2 = r^2 + R^2 - 2Ra, so a is written once
    and b not at all. Anything round about each axis needs no more than this: gold rings on twelve
    stones took 890 operations with bays() and take 115 with it."""
    return let("ax", abs_(X), let("az", abs_(Z), max_(add(mul(v("ax"), v("ax")), mul(v("az"), v("az")), radius * radius, mul(-2.0 * radius, _outward(count, offset_deg))), 0.0)))


def noise_at(place):
    """Noise at a place given as one vector. noise(x, y, z) writes whatever pushes the place about
    three times over; here it is written once, and in a chain of octaves that is the difference
    between 582 noises and 90."""
    return {"op": 29, "children": [place]}


# ---------------------------------------------------------------- what was there before
ABSENT = {"@@absent": True}


def was_print(mark):
    return {"@@print": mark}


def one_of(*values):
    """Any of these was there before: the seed's value first, then each earlier version's."""
    return {"@@any": list(values)}


def single(x):
    """x as the 32-bit float the engine holds and writes."""
    return struct.unpack("<f", struct.pack("<f", x))[0]


def fingerprint(x):
    """The same for a value as it was authored and as Save Zone writes it back: numbers are
    compared as the 32-bit floats the engine holds, defaults it leaves unsaid or says aloud (a
    TransFactor's scale and shift, a function's input) make no difference, and neither does the
    order of a product's factors, which the engine sorts."""
    def plain(x):
        if isinstance(x, bool) or x is None or isinstance(x, str):
            return x
        if isinstance(x, (int, float)):
            return struct.pack("<f", float(x) + 0.0).hex()
        if isinstance(x, list):
            return [plain(y) for y in x]
        tacit = {"scale": 1, "shift": 0} if "kind" in x and "var" in x else {"input": "x"} if "pieces" in x else {}
        out = {k: plain(y) for k, y in x.items() if not (k in tacit and y == tacit[k])}
        if isinstance(out.get("trans"), list):
            out["trans"].sort(key=lambda f: json.dumps(f, sort_keys=True))
        return out
    return hashlib.sha256(json.dumps(plain(x), sort_keys=True).encode()).hexdigest()[:16]


# ---------------------------------------------------------------- beings
def provenance(name, role):
    return {"displayName": pv("string", name), "deepening.role": pv("string", role),
            "authors": pv("list", [pv("string", PERSON)]), "injected_by": pv("string", AGENT),
            "commission": pv("string", COMMISSION)}


def field_object(oid, name, role, material_id, center, extent, sdf, props=None):
    o = merry.field_object(oid, name, material_id, center, extent, sdf)
    o["authoredProperties"] = dict(provenance(name, role), **(props or {}))
    return o


def material(name, ambient, diffuse, specular, shininess, color, base=(1, 1, 1)):
    return merry.material(name, base, ambient, diffuse, specular, shininess, color)


def _node(node_id, origin, scale, ap):
    return {"id": node_id, "origin": [float(a) for a in origin], "scale": [float(a) for a in scale],
            "field": {"amplitude": 1.0, "baseDensity": 1.0, "frequency": 1.0, "mode": "Procedural"},
            "vectorField": {"amplitude": 0.0, "baseFlowX": 0.0, "baseFlowY": 0.0, "baseFlowZ": 0.0,
                            "frequency": 1.0, "mode": "Procedural"},
            "authoredProperties": ap}


def light(node_id, name, role, origin, color, intensity, ambient, diffuse, specular,
          radiance=None, chroma=None, angular=None, props=None, reach=None):
    """A FieldNode that illuminates. radiance/chroma/angular read p relative to origin.
    reach ends its colour at that distance. A sky dome answers ambient light alone, so any
    light without a reach would wash the whole sky with its own colour."""
    if reach is not None:
        chroma = mul(clamp(mul(sub(float(reach), length_(P)), 0.02)), chroma)
    node = _node(node_id, origin, (1, 1, 1), dict(provenance(name, role), **{
        "light.source": pv("bool", True), "light.enabled": pv("bool", True),
        "light.color": {"t": "vec3", "x": float(color[0]), "y": float(color[1]), "z": float(color[2])},
        "light.intensity": pv("float", float(intensity)), "light.ambient": pv("float", float(ambient)),
        "light.diffuse": pv("float", float(diffuse)), "light.specular": pv("float", float(specular))},
        **(props or {})))
    node["field"]["mode"] = "AST"
    node["field"]["astDefinition"] = piecewise(n(1.0 if radiance is None else radiance))
    if chroma is not None:
        node["lightChroma"] = piecewise(chroma)
    if angular is not None:
        node["lightAngular"] = piecewise(angular)
    return node


def glow(node_id, name, role, origin, half, density, emission, props=None):
    """A self-luminous medium: it shines, scatters nothing and casts no shadow."""
    node = _node(node_id, origin, half, dict(provenance(name, role), **(props or {})))
    node.update({"volumeDensity": piecewise(n(density)), "volumeExtinction": piecewise(c(0.00002)),
                 "volumeScattering": piecewise(c(0.0)), "volumeChroma": piecewise(WHITE),
                 "volumeEmission": piecewise(emission)})
    return node


# ---------------------------------------------------------------- the living sky
def dome(prefix, radius, name):
    mat = f"{prefix}.sky"
    being = field_object(f"{prefix}.sky", name, "a plain white dome; its light is the sky", f"material.{mat}",
                         (0, 0, 0), (radius,) * 3, sub(radius, length_(P)))
    # Drawing marches the exact field. Pointing reads a mesh of it, built on the first pointer
    # ray, and at the default resolution that took a 700 m dome about 3 s. A sky needs no more.
    being["fieldCellSize"] = radius / 12.0
    return (being,
            material(mat, 1.0, 0.0, 0.0, 1.0, WHITE))


def living_sky(prefix, radius, name, role, radiance_of_direction, inside=(0.0, 0.0, 0.0), mirrored=0.0,
               stand=(0.0, 0.0, 0.0), solids=0.2):
    """radiance_of_direction reads dx, dy, dz (unit direction from the Zone's centre) and t.
    inside is what the same light gives everything within the dome: a colour, or a field of
    dx, dy, dz where that should vary from place to place. mirrored > 0
    makes the lower hemisphere the reflection of the upper at that gain: the still water these
    Zones stand on.

    stand is where the light itself is; it may be anywhere without moving the sky. solids is its
    ambient, which the sky's own colour divides out. Both were chosen in 2026-12 when a polyhedron,
    such as the Temple's cube, read one light's position and coefficients and never its fields. A
    polyhedron now takes every light's fields as a Field does (74f9fdcd1), so neither matters to it."""
    k, (ox, oy, oz) = 1.0 / radius, stand
    gain = 0.2 / solids
    seen = radiance_of_direction
    if mirrored:
        seen = mul(add(mirrored, mul(1.0 - mirrored, clamp(poly((1, {"y": 1}), (oy, {}))))), seen)
    dy = poly((k, {"y": 1}), (k * oy, {}))
    far_ = clamp(mul(sub(sqrt_(poly((1, {"dx": 2}), (1, {"dy": 2}), (1, {"dz": 2}))), 0.97), 100.0))
    body = let("dx", poly((k, {"x": 1}), (k * ox, {})), let("dy", abs_(dy) if mirrored else dy,
           let("dz", poly((k, {"z": 1}), (k * oz, {})), let("gate", far_,
           add(mul(v("gate"), gain, seen), mul(sub(1.0, v("gate")), gain, inside if isinstance(inside, dict) else vec3(*inside)))))))
    return light(f"{prefix}.sky-light", name, role, stand, (1, 1, 1), 1.0, solids, 0.8, 0.3,
                 radiance=0.0, chroma=body)


def wheel(body, tilt_deg, rate, out=("sx", "sy", "sz")):
    """Turn the heavens. Tilts the pole away from vertical, then rotates about it by
    rate * t, so stars wheel instead of sliding."""
    ti = math.radians(tilt_deg)
    ct, st = math.cos(ti), math.sin(ti)
    return let("ty", poly((ct, {"dy": 1}), (st, {"dz": 1})), let("tz", poly((-st, {"dy": 1}), (ct, {"dz": 1})),
           let("ca", cos_("t", rate), let("sa", sin_("t", rate),
           let(out[0], poly((1, {"dx": 1, "ca": 1}), (-1, {"tz": 1, "sa": 1})),
           let(out[1], v("ty"),
           let(out[2], poly((1, {"dx": 1, "sa": 1}), (1, {"tz": 1, "ca": 1})), body)))))))


def stars(cells, radius, density=0.30, steep=26.0, gain=1.0):
    """One round star per cell of a stereographic plane, with a steep magnitude law: many are
    faint dust and few are bright. The construction is The Merry Dancers'; this one reads
    (sx, sy, sz) so it can wheel, and it keeps its comparisons in star radii because OntoMath's
    Div guards tiny denominators.

    The hashes are 1 - |sin| rather than fract(sin * big): even near 1, where magnitude is
    decided, and half the shader text, since fract writes its argument twice."""
    # The products matter. A key linear in the cell steps the hash by a constant along every row,
    # and the faint stars line up in visible arcs.
    key = poly((1.9898, {"cx": 1}), (7.233, {"cz": 1}), (0.5713, {"cx": 1, "cz": 1}), (0.2197, {"cx": 2}))
    r2 = mul(add(sq(sub(sub(v("gx"), v("cx")), poly((0.15, {}), (0.7, {"h2": 1})))),
                 sq(sub(sub(v("gz"), v("cz")), poly((0.15, {}), (0.7, {"h3": 1}))))),
             sq(mul(v("lift"), 1.0 / (cells * radius))))
    # one power of the hash gives the magnitude; the kernel widens a little for the brightest
    kernel = sq(clamp(sub(1.0, div(r2, poly((1, {}), (5, {"mag": 1}))))))
    shine = mul(poly((0.05 * gain, {}), (0.26 * gain, {"h2": 1}), (0.95 * gain, {"mag": 1})), kernel)
    colour = vec3(poly((0.80, {}), (0.45, {"h3": 1})), 0.94, poly((1.22, {}), (-0.45, {"h3": 1})))
    lit = clamp(mul(sub(v("h1"), density), 40.0))
    body = mul(lit, let("mag", pow_(v("h1"), steep), shine), colour)
    h = lambda k, ph: sub(1.0, abs_(sin_("key", k, ph)))
    body = let("h1", h(3.171, 0.37), let("h2", h(2.391, 1.7), let("h3", h(1.733, 3.1), body)))
    return let("lift", add(1.0, abs_(v("sy"))),
           let("gx", mul(div(v("sx"), v("lift")), cells), let("gz", mul(div(v("sz"), v("lift")), cells),
           let("cx", component(floor3(vec3(v("gx"), 0.0, 0.0)), "x"), let("cz", component(floor3(vec3(v("gz"), 0.0, 0.0)), "x"),
           let("key", key, body))))))


# ---------------------------------------------------------------- Laws
def cond(path, op, value=None, kind="bool", operand_path=None):
    node = {"kind": 0, "path": path, "op": op}
    if operand_path:
        node["operandPath"] = operand_path
    else:
        node["operand"] = pv(kind, value)
    return node


def all_(*conditions):
    return {"kind": 3, "children": list(conditions)}


def map_(path, bindings, node):
    return {"kind": 8, "path": path, "bindings": bindings, "function": {"pieces": [{"mathNode": node}]}}


def sound(freq_path, amp_path, timbre="sine"):
    return {"kind": 18, "path": freq_path, "input": amp_path, "propertyName": timbre}


def sequence(*children):
    return {"kind": 5, "children": list(children)}


def law(lid, name, activation, scope, condition, action, triggers, stamp):
    """activation: 0 OnEvent, 1 WhileTrue, 2 OnBecomeTrue. scope: 0 Subject, 1 Everyone."""
    return {"identifier": lid,
            "injected_by": {"agent": "Claude Code", "session": "session_01XS3MrXotdYBaqrKqtcZUhm", "timestamp": stamp},
            "authors": [PERSON],
            "law": {"id": lid, "name": name, "enabled": True, "authority": 0, "activation": activation,
                    "scope": scope, "drives": False, "retrigger": 0, "conditionMode": "all",
                    "authors": [PERSON], "conditionSubjects": [], "targets": [], "applicationLog": [],
                    "conditionModel": condition, "actionModel": action,
                    "provenance": [{"entityA": lid, "entityB": PERSON, "type": "authored-by", "directed": True,
                                    "weight": 1.0, "events": []}]},
            "triggers": triggers}
