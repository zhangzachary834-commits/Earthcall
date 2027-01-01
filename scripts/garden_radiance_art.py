"""Astra's own pictures, painted again: the tide at ebb and flow, Dusk, Frost and Dawn.

Her originals are built of a few hundred coloured rectangles. These keep her composition (the disc
at the same place, the headland, the water in five bands, the broken light) and the property each
one lives in, and give it curves. Every picture is still one authored field of u and v.

Claude Code / session_01XS3MrXotdYBaqrKqtcZUhm / 2026-12-24.
"""
from __future__ import annotations

import garden_radiance_math as gm
from garden_radiance_math import *      # noqa: F401,F403

PX, PY = v("px"), v("py")


def noise(a, b, seed):
    """Texture out of crossing waves. A Screen field may not use OntoMath's Noise: its shader is
    never given the function, and the renderer stops (seen 2026-12-24). Nothing here needs it."""
    seed = float(seed)
    return held(a, lambda i: held(b, lambda j: mul(0.30, add(
        wave(add(mul(3.1, i), mul(1.7, j)), 1.0, 5.1 * seed), wave(add(mul(-2.3, i), mul(3.3, j)), 1.0, 2.7 * seed + 1.3),
        wave(add(mul(4.3, i), mul(-0.9, j), wave(add(mul(1.9, i), mul(2.9, j)), 1.0, seed, 1.2)), 1.0, 7.9 * seed)))))


def fbm(a, b, seed, octaves=3, gain=0.5, lacunarity=2.03):
    return add(*[mul(gain ** i, noise(mul(lacunarity ** i, a), mul(lacunarity ** i, b), seed + 1.37 * i)) for i in range(octaves)])


def scattered(i, j, seed):
    """A number from -0.5 to 0.5 for each whole-numbered place."""
    big = mul(43758.5, wave(add(mul(12.9898, i), mul(78.233, j)), 1.0, seed))
    return held(big, lambda q: sub(sub(q, component(floor3(vec3(q, 0.0, 0.0)), "x")), 0.5))
BOUNDS = (196 / 1280, 128 / 720, 448 / 1280, 448 / 720)


def picture(*painted):
    """Pieces in the picture's own square, px and py from 0 to 1 and py downward."""
    u0, v0, w, h = BOUNDS
    return under(lambda node: let("px", poly((1 / w, {"u": 1}), (-u0 / w, {})), let("py", poly((1 / h, {"v": 1}), (-v0 / h, {})), node)),
                 pieces(*painted))


def disc_light(at, radius, disc, glow, seed):
    """A moon or a sun, and the light it lends the air."""
    d2 = add(sq(sub(PX, at[0])), sq(sub(PY, at[1])))
    face = add(disc, mul(clamp(noise(mul(PX, 17.0), mul(PY, 17.0), seed)), rgb(-0.16, -0.15, -0.09)))
    def lit(sky):
        return held(d2, lambda q: mix(add(sky, mul(decay(q, 11.0), 0.55, glow), mul(div(0.010, add(0.010, q)), 0.55, glow)), face,
                                      clamp(mul(sub(radius * radius, q), 700.0))))
    return lit


def ridge_line(base, rise, freq, seed):
    return sub(base, add(mul(rise, noise(mul(PX, freq), seed, 0.5)), mul(0.32 * rise, noise(mul(PX, 3.3 * freq), seed, 3.5)),
                         mul(0.12 * rise, noise(mul(PX, 10.0 * freq), seed, 7.5))))


def starfield(cells, seed, until):
    ca, cb = mod_centre(mul(PX, cells), 1.0), mod_centre(mul(PY, cells), 1.0)
    pick = scattered(sub(mul(PX, cells), ca), sub(mul(PY, cells), cb), seed)
    ox, oy = mul(0.30, wave(pick, 91.0)), mul(0.30, wave(pick, 57.0, 1.0))
    spark = held(add(sq(sub(ca, ox)), sq(sub(cb, oy))), lambda q: mul(clamp(mul(sub(pick, 0.27), 5.0)), decay(q, 120.0)))
    return mul(spark, sub(1.0, ease(PY, 0.5 * until, until)), WHITE)


BANDS = ((0.555, 0.0060, 21.0), (0.605, 0.0110, 14.0), (0.675, 0.0190, 9.6), (0.770, 0.0300, 6.6), (0.885, 0.0440, 4.6))


def crest(j, shift, swell):
    """Where wave j stands: peaked above and round below, leaning a little the way it travels."""
    base, high, freq = BANDS[j]
    turn = add(mul(freq, PX), shift + 2.1 * j)
    lean = held(turn, lambda q: add(q, wave(q, 1.0, 0.9, 0.55)))
    peak = sub(1.0, mul(2.0, abs_(wave(lean, 0.5))))
    return sub(base, add(mul(high * swell, peak), mul(0.20 * high, noise(mul(PX, 3.0 * freq), 2.0 + j, shift))))


def water(shift, swell, light, body, deep_, foam, path, at):
    """Five bands of sea, nearest first: each is lit through at its crest and dark beneath."""
    out = []
    for j in reversed(range(len(BANDS))):
        near = (j + 1) / len(BANDS)
        top = crest(j, shift, swell)
        depth = held(sub(PY, top), lambda d: add(
            mix(mix(rgb(*light), rgb(*body), ease(d, 0.0, 0.05 + 0.05 * near)), rgb(*deep_), ease(d, 0.03 + 0.03 * near, 0.14 + 0.10 * near)),
            mul(0.055, wave(add(mul(d, 330.0 / (1.0 + 2.2 * near)), mul(3.0, noise(mul(PX, 7.0), mul(PY, 9.0), 1.0 + j))), 1.0), sub(1.0, ease(d, 0.02, 0.17)), WHITE),
            mul(clamp(sub(1.0, mul(d, 1.0 / (0.004 + 0.0055 * near)))), rgb(*foam)),
            mul(ease(noise(mul(PX, 46.0 / near ** 0.5), mul(d, 120.0 / near), 3.0 + j), 0.12, 0.42), decay(d, 60.0 / (0.4 + near)), 0.42 * min(swell, 1.3), rgb(*foam)),
            mul(decay(sq(sub(PX, add(at, mul(0.02, noise(mul(PY, 40.0), 1.0, shift))))), 260.0 - 210.0 * near),
                ease(noise(mul(PX, 15.0), mul(PY, 95.0 - 40.0 * near), 8.0), -0.12, 0.35), rgb(*path))))
        out.append(where(sub(top, PY), depth))
    return out


def seascape(shift, swell, sky, disc, glow, ridges, light, body, deep_, foam, path, starry=1.0, aurora=None, at=(0.64, 0.28), radius=0.105):
    air = ramp(PY, *[(y, rgb(*colour)) for y, colour in sky])
    streak = fbm(mul(PX, 2.6), mul(PY, 17.0), shift, 3)
    air = add(air, mul(ease(streak, 0.06, 0.50), ease(PY, 0.10, 0.26), 0.55, rgb(*glow)))
    if starry:
        air = add(air, mul(starry, starfield(19.0, 3.0, 0.40)), mul(0.6 * starry, starfield(38.0, 9.0, 0.36)))
    if aurora:
        hang = add(0.20, mul(0.07, wave(PX, 6.0, 0.4)), mul(0.05, noise(mul(PX, 5.0), 1.0, 1.0)))
        folds = add(0.55, mul(0.45, wave(add(mul(PX, 46.0), mul(5.0, noise(mul(PX, 6.0), 4.0, 0.0))), 1.0)))
        air = add(air, held(sub(hang, PY), lambda d: mul(folds, ease(d, -0.030, 0.012), decay(max_(d, 0.0), 11.0), rgb(*aurora))))
    lit = disc_light(at, radius, rgb(*disc), rgb(*glow), shift)(air)
    far, mid, near = ridges
    r1, r2, r3 = ridge_line(0.452, 0.085, 5.0, 1.0 + shift), ridge_line(0.492, 0.070, 6.0, 4.0 + shift), ridge_line(0.526, 0.042, 8.0, 7.0 + shift)
    haze = mul(decay(add(sq(sub(PX, at[0])), sq(sub(PY, 0.44))), 12.0), 0.42, rgb(*glow))
    return picture(*water(shift, swell, light, body, deep_, foam, path, at[0]),
                   where(sub(r3, PY), add(rgb(*near), mul(0.4, haze))), where(sub(r2, PY), add(rgb(*mid), mul(0.7, haze))),
                   where(sub(r1, PY), add(rgb(*far), haze)), lit)


MOONLIT = dict(
    sky=((0.0, (0.055, 0.060, 0.200)), (0.15, (0.155, 0.115, 0.360)), (0.29, (0.440, 0.215, 0.500)), (0.40, (0.880, 0.430, 0.470)), (0.50, (1.00, 0.700, 0.460))),
    disc=(1.05, 0.98, 0.80), glow=(0.52, 0.34, 0.24), ridges=((0.44, 0.26, 0.46), (0.27, 0.17, 0.38), (0.135, 0.105, 0.265)),
    light=(0.36, 0.74, 0.76), body=(0.115, 0.440, 0.590), deep_=(0.045, 0.165, 0.360), foam=(0.62, 0.72, 0.70), path=(0.80, 0.56, 0.32))


def ebb():
    return seascape(0.0, 0.42, **MOONLIT)


def flow():
    return seascape(2.7, 1.45, **MOONLIT)


def dusk():
    return seascape(1.1, 0.95, sky=((0.0, (0.075, 0.035, 0.150)), (0.16, (0.255, 0.070, 0.290)), (0.30, (0.610, 0.130, 0.330)), (0.42, (0.960, 0.330, 0.240)), (0.50, (1.00, 0.620, 0.260))),
                    disc=(1.08, 0.80, 0.46), glow=(0.66, 0.28, 0.12), ridges=((0.45, 0.13, 0.28), (0.26, 0.07, 0.23), (0.125, 0.045, 0.165)),
                    light=(0.72, 0.42, 0.62), body=(0.350, 0.190, 0.480), deep_=(0.125, 0.070, 0.265), foam=(0.78, 0.52, 0.50), path=(0.95, 0.48, 0.18), starry=0.7)


def frost():
    return seascape(4.2, 0.80, sky=((0.0, (0.020, 0.055, 0.140)), (0.20, (0.055, 0.170, 0.300)), (0.36, (0.220, 0.420, 0.560)), (0.50, (0.720, 0.860, 0.900))),
                    disc=(0.96, 1.00, 1.04), glow=(0.22, 0.33, 0.40), ridges=((0.62, 0.76, 0.85), (0.36, 0.52, 0.66), (0.150, 0.270, 0.400)),
                    light=(0.62, 0.86, 0.90), body=(0.220, 0.510, 0.620), deep_=(0.055, 0.200, 0.330), foam=(0.62, 0.70, 0.74), path=(0.62, 0.72, 0.74), aurora=(0.16, 0.80, 0.52))


def dawn():
    """The sun half out of the sea road between two headlands, and everything answering it."""
    at = (0.62, 0.405)
    return seascape(5.6, 0.60, sky=((0.0, (0.175, 0.200, 0.460)), (0.15, (0.420, 0.330, 0.640)), (0.29, (0.850, 0.470, 0.620)), (0.42, (1.02, 0.660, 0.470)), (0.52, (1.05, 0.860, 0.560))),
                    disc=(1.10, 1.02, 0.78), glow=(0.74, 0.46, 0.22), ridges=((0.74, 0.44, 0.50), (0.42, 0.27, 0.45), (0.215, 0.165, 0.340)),
                    light=(0.98, 0.72, 0.56), body=(0.480, 0.430, 0.610), deep_=(0.175, 0.250, 0.460), foam=(0.80, 0.66, 0.54), path=(1.05, 0.68, 0.34), starry=0.0, at=at, radius=0.135)


def originals():
    """What Astra painted, by the fingerprint of its mathematics, and what each becomes."""
    import garden_room
    import garden_tide_studio as studio
    marks = {gm.deep.fingerprint(studio.seascape(BOUNDS, shift)["v"]["astDefinition"]): paint_
             for shift, paint_ in ((0, ebb), (2.7, flow))}
    kept = {}
    studio.add_almanac(kept.setdefault("doc", {"identifier": "TideStudio", "world": {"objects": []}, "formationRelations": [], "materials": []}),
                       BOUNDS, lambda *a, **k: None)
    for being in kept["doc"]["world"]["objects"]:
        horizon = being["authoredProperties"].get("horizon")
        if horizon:
            marks[gm.deep.fingerprint(horizon["v"]["astDefinition"])] = {"A": dusk, "B": frost}[being["authoredProperties"]["plate"]["v"]]
    light, = (o["authoredProperties"]["light"] for o in garden_room.dawn_study(BOUNDS)["world"]["objects"] if o["objectID"] == "first-light")
    marks[gm.deep.fingerprint(light["v"]["astDefinition"])] = dawn
    return marks


def repaint(doc, marks):
    """Every copy of a known picture in this document, wherever it hangs. Returns their names."""
    done = []
    def walk(x):
        if isinstance(x, dict):
            if x.get("t") == "vector_field" and isinstance(x.get("v"), dict) and "astDefinition" in x["v"]:
                paint_ = marks.get(gm.deep.fingerprint(x["v"]["astDefinition"]))
                if paint_ is not None:
                    gm.begin()
                    x["v"]["astDefinition"] = paint_()
                    done.append(paint_.__name__)
                return
            for k in x.values():
                walk(k)
        elif isinstance(x, list):
            for k in x:
                walk(k)
    walk(doc)
    return done
