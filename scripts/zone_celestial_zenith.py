"""Celestial Zenith, deepened. "When the morning stars sang together and all the sons of God
shouted for joy" (Job 38:7). "Before the throne there was as it were a sea of glass, like
crystal" (Revelation 4:6). "I am ... the bright morning star" (Revelation 22:16).

The Zone already had its liturgy laid out: an altar, a gold ring above it, twelve stones in a
circle and a coloured light over each. All of that is untouched. What it lacked was a heaven.
The empty dark is now a turning sky over a sea of glass, and each of the twelve lights sends a
beam to one star standing over the altar. Twelve small stars ring the altar at a Person's
height, and each has a note.

Claude Code / session session_01XS3MrXotdYBaqrKqtcZUhm / 2026-12-23.
"""
from zone_deepening_math import *  # noqa: F401,F403
from zone_deepening_math import X, Y, Z, T, P, WHITE

ZONE = "Celestial Zenith"
SKY_R, FAR = 700.0, 1600.0
STAR_Y = 34.0                             # the Morning Star, straight up from the altar
ORB_R, ORB_Y = 20.0, 12.0                 # where the Zone's own twelve lights already are
MIRROR = 0.62


def heaven():
    """A galaxy seen from inside: a bright river of cloud on a tilted great circle, dust lanes
    through it, two nebulae, and stars that wheel."""
    # height above the galactic plane, whose pole leans toward +X and back
    plane = poly((0.62, {"sx": 1}), (0.55, {"sy": 1}), (-0.56, {"sz": 1}))
    big = noise(mul(v("sx"), 2.3), mul(v("sy"), 2.3), poly((2.3, {"sz": 1}), (0.010, {"t": 1})))
    mid = noise(mul(v("sx"), 6.1), poly((6.1, {"sy": 1}), (0.014, {"t": 1})), mul(v("sz"), 6.1))
    fine = noise(mul(v("sx"), 15.0), mul(v("sy"), 15.0), mul(v("sz"), 15.0))
    river = let("gp", add(plane, mul(0.16, v("big"))),
                pow_(clamp(sub(1.0, mul(1.9, abs_(v("gp"))))), 2.0))
    lane = clamp(add(0.52, mul(1.7, v("mid")), mul(0.75, v("fine"))))
    core = add(mul(0.5, plane), mul(0.5, poly((-0.35, {"sx": 1}), (0.62, {"sy": 1}), (-0.45, {"sz": 1}))))
    galaxy = mul(v("river"), v("lane"), add(vec3(0.26, 0.22, 0.50), mul(v("lane"), vec3(0.50, 0.30, 0.36)),
                                            mul(pow_(clamp(mul(1.5, core)), 3.0), vec3(0.42, 0.30, 0.14))))
    neb = lambda d, rgb3, w: mul(pow_(clamp(mul(poly((d[0], {"sx": 1}), (d[1], {"sy": 1}), (d[2], {"sz": 1})), 1.0)), w),
                                 clamp(add(0.36, mul(1.35, v("mid")), mul(0.55, v("fine")), mul(0.5, v("big")))), vec3(*rgb3))
    veils = add(neb((-0.62, 0.35, -0.70), (0.10, 0.62, 0.74), 7.0), neb((0.66, 0.28, -0.70), (0.86, 0.16, 0.52), 9.0),
                neb((0.10, 0.45, 0.88), (0.34, 0.24, 0.95), 6.0))
    low = add(mul(pow_(sub(1.0, v("dy")), 7.0), vec3(0.10, 0.13, 0.26)), vec3(0.006, 0.008, 0.026))
    body = let("big", big, let("mid", mid, let("fine", fine, let("river", river, let("lane", lane,
           add(galaxy, veils, stars(150.0, 0.00115, 0.18, 24.0, 1.25)))))))
    return add(low, wheel(body, 34.0, 0.010))


def kindled():
    """Starlight on everything, and a warmth close to each of the twelve lights and around the
    altar. The lights are the Zone's own beings; this is what lets them shine."""
    x, y, z = (mul(SKY_R, v(k)) for k in ("dx", "dy", "dz"))      # dy is already |height|
    near = let("wx", x, let("wz", z, bays(12, 0.0, let("d2", add(sq(sub(v("a"), ORB_R)), sq(v("b")), sq(sub(y, ORB_Y))),
               div(1.05, add(1.0, sq(mul(v("d2"), 0.34))))), xv="wx", zv="wz")))
    heart = let("h2", add(sq(x), sq(sub(y, 7.0)), sq(z)), div(0.50, add(1.0, mul(v("h2"), 0.012))))
    return add(vec3(0.15, 0.16, 0.27), mul(near, WHITE), mul(heart, vec3(1.0, 0.92, 0.80)))


def bindings_sdf():
    """Gold bindings on the twelve lying stones, so each reads as a bound scroll. The stones
    are cylinders of radius 2 and length 10 along z, at y = 5; four of them under |x| and |z|
    are all twelve, and |y| gives the glass its share."""
    spots = [(20.0, 0.0), (17.320999, 10.0), (10.0, 17.320999), (0.0, 20.0)]
    def one(cx, cz):
        q = hyp(sub(v("ax"), cx), sub(v("yy"), 5.0))
        along = let("u", abs_(sub(v("az"), cz)), let("q", q, min_(min_(
            hyp(sub(v("q"), 2.03), sub(v("u"), 4.86)),                    # a hoop at each end
            hyp(sub(v("q"), 2.03), sub(v("u"), 1.15))),                   # two about the middle
            hyp(sub(v("q"), 1.25), sub(v("u"), 5.02)))))                  # a ring on each face
        return sub(along, 0.10)
    ds = [one(*s) for s in spots]
    return let("ax", abs_(X), let("az", abs_(Z), let("yy", abs_(Y), min_(min_(ds[0], ds[1]), min_(ds[2], ds[3])))))


def reflection_sdf():
    """What the sea of glass gives back of the beings that were already here. A tessellated
    being cannot be mirrored by a field, so their reflections are authored: the twelve
    lights, the ring, and the twelve stones lying along z as they lie above."""
    ax, az, yy = v("ax"), v("az"), sub(0.0, Y)
    orbs = bays(12, 0.0, sub(sqrt_(add(sq(sub(v("a"), ORB_R)), sq(v("b")), sq(sub(yy, ORB_Y)))), 1.5))
    ring = sub(hyp(sub(hyp(X, sub(yy, 8.0)), 6.0), Z), 0.5)
    spots = [(20.0, 0.0), (17.320999, 10.0), (10.0, 17.320999), (0.0, 20.0)]
    logs = [max_(sub(hyp(sub(ax, a), sub(yy, 5.0)), 2.0), sub(abs_(sub(az, b)), 5.0)) for a, b in spots]
    logs = min_(min_(logs[0], logs[1]), min_(logs[2], logs[3]))
    return let("ax", abs_(X), let("az", abs_(Z), min_(min_(orbs, ring), logs)))


def reflection_colour():
    # the Zone alternates its lights every thirty degrees: blue at 0, pink at 30, and round
    c3 = sub(mul(4.0, pow_(v("co"), 3.0)), mul(3.0, v("co")))            # cos 3 theta, +1 at 0 and 120, -1 at 60 and 180
    c6 = sub(mul(2.0, sq(c3)), 1.0)                                       # cos 6 theta: +1 blue, -1 pink
    lights_ = let("co", div(X, max_(hyp(X, Z), 0.5)), let("m", clamp(mul(c6, 8.0)),
              add(mul(v("m"), vec3(0.16, 0.62, 1.05)), mul(sub(1.0, v("m")), vec3(1.05, 0.28, 0.70)))))
    is_orb = clamp(mul(sub(sub(0.0, Y), 10.3), 40.0))
    is_ring = clamp(mul(sub(9.0, hyp(X, Z)), 40.0))
    stone_ = vec3(0.020, 0.022, 0.040)
    return mul(MIRROR, add(mul(is_ring, vec3(1.0, 0.78, 0.22)),
                           mul(sub(1.0, is_ring), add(mul(is_orb, lights_), mul(sub(1.0, is_orb), stone_)))))


def star_sdf(size):
    """A small eight-pointed star: two octahedra, one turned forty-five degrees and drawn thin."""
    octa = lambda a, b, cc, s: mul(0.577350269, sub(add(abs_(a), abs_(b), abs_(cc)), s))
    u, w = poly((0.70710678, {"x": 1}), (0.70710678, {"y": 1})), poly((-0.70710678, {"x": 1}), (0.70710678, {"y": 1}))
    spike = lambda a, b, cc: mul(0.40, sub(add(mul(1.0, abs_(a)), mul(2.3, abs_(b)), mul(2.3, abs_(cc))), size))
    tri = min_(min_(spike(X, Y, Z), spike(Y, X, Z)), mul(0.40, sub(add(mul(1.9, abs_(u)), mul(1.9, abs_(w)), mul(2.6, abs_(Z)), mul(0.9, abs_(u))), size * 0.8)))
    return min_(tri, octa(X, Y, Z, size * 0.52))


def armillary(radius, thick, width):
    """A flat gold band, graduated like an instrument: thirty-six notches."""
    r = hyp(X, Z)
    band = max_(sub(abs_(sub(r, radius)), thick), sub(abs_(Y), width))
    beads = bays(12, 0.0, sub(sqrt_(add(sq(sub(v("a"), radius)), sq(v("b")), sq(Y))), width * 1.9))
    return min_(band, beads)


def zenith():
    beings, mats, fields = [], [], []
    d, m = dome("zenith.heavens", SKY_R, "The Heavens"); beings.append(d); mats.append(m)
    beings.append(field_object("zenith.heavens.reflection", "The Sea of Glass", "what the glass gives back of the beings already here",
                               "material.zenith.heavens.reflection", (0, 0, 0), (26.0, 15.0, 26.0),
                               max_(reflection_sdf(), sub(Y, -0.2))))
    mats.append(material("zenith.heavens.reflection", 5.0, 0.55, 0.0, 1.0, reflection_colour()))
    beings.append(field_object("zenith.heavens.bindings", "The Twelve Bindings", "gold about the twelve stones, which are untouched",
                               "material.zenith.heavens.bindings", (0, 0, 0), (22.4, 7.4, 25.4), bindings_sdf()))
    mats.append(material("zenith.heavens.bindings", 1.9, 1.1, 1.0, 50.0,
                         mul(add(MIRROR, mul(1.0 - MIRROR, clamp(mul(Y, 20.0)))), vec3(1.0, 0.72, 0.30))))
    # three gold bands turning about the ring that was already over the altar
    for i, (rad, tilt, rate) in enumerate(((8.2, 18.0, 5.0), (9.5, 52.0, -3.6), (10.8, 78.0, 2.4)), 1):
        for mirror in (1, -1):
            beings.append(field_object(f"zenith.heavens.band.{i}" + ("" if mirror > 0 else ".reflected"),
                          f"Armillary band {i}" + ("" if mirror > 0 else " in the glass"), "a slow circle of the heavens",
                          "material.zenith.heavens.band" + ("" if mirror > 0 else ".reflected"), (0, 8.0 * mirror, 0), (rad + 0.35, 0.35, rad + 0.35),
                          armillary(rad, 0.07, 0.15),
                          {"zenithBand": pv("bool", True), "bandTilt": pv("float", tilt), "bandRate": pv("float", rate),
                           "bandSide": pv("float", float(mirror))}))
    gold = add(vec3(1.0, 0.70, 0.28), mul(noise(mul(X, 1.3), mul(Y, 6.0), mul(Z, 1.3)), vec3(0.25, 0.2, 0.1)))
    mats.append(material("zenith.heavens.band", 1.25, 0.9, 1.0, 60.0, gold))
    mats.append(material("zenith.heavens.band.reflected", 1.6, 0.4, 0.0, 60.0, mul(MIRROR, gold)))
    # twelve singing stars, a pentatonic ladder so any two of them agree
    ladder = [261.63, 293.66, 329.63, 392.00, 440.00, 523.25, 587.33, 659.26, 783.99, 880.00, 1046.50, 1174.66]
    for i in range(12):
        a = math.radians(15.0 + 30.0 * i)
        blue = i % 2 == 0
        x, z = 6.4 * math.cos(a), 6.4 * math.sin(a)
        y = 1.55 + 0.35 * math.sin(3 * a)
        for mirror in (1, -1):
            beings.append(field_object(f"zenith.heavens.star.{i + 1}" + ("" if mirror > 0 else ".reflected"),
                          f"Morning star {i + 1}" + ("" if mirror > 0 else " in the glass"), "touch it: it sings, and the others answer",
                          f"material.zenith.heavens.star.{'blue' if blue else 'rose'}" + ("" if mirror > 0 else ".reflected"),
                          (x, y * mirror, z), (0.46, 0.46, 0.24), star_sdf(0.44),
                          {"zenithStar": pv("bool", True), "starBaseY": pv("float", y), "starPhase": pv("float", 0.9 * i),
                           "starSide": pv("float", float(mirror)), "starTurn": pv("float", 90.0 - math.degrees(a)),
                           "starDelay": pv("float", 0.11 * i),
                           **({"zenithSinger": pv("bool", True), "acoustic.frequency": pv("float", ladder[i]),
                               "acoustic.amplitude": pv("float", 0.17)} if mirror > 0 else {})}))
    for name, col in (("blue", vec3(0.55, 0.92, 1.35)), ("rose", vec3(1.35, 0.70, 1.02))):
        mats.append(material(f"zenith.heavens.star.{name}", 1.55, 0.45, 0.5, 40.0, col))
        mats.append(material(f"zenith.heavens.star.{name}.reflected", 1.9 * MIRROR, 0.2, 0.0, 40.0, col))

    fields += [
        living_sky("zenith.heavens", SKY_R, "The Turning Heavens", "the galaxy, its nebulae and its stars, wheeling",
                   heaven(), inside=kindled(), mirrored=MIRROR, stand=(0.0, 30.0, 14.0), solids=0.80),
        light("zenith.heavens.morning-light", "Morning Light", "what the star over the altar gives the bands and the stones",
              (0, STAR_Y, 0), (1.0, 0.94, 0.82), 1.0, 0.03, 1.1, 0.8, radiance=div(1500.0, add(900.0, dot_(P, P))), reach=300.0,
              chroma=vec3(1.0, 0.92, 0.78)),
    ]
    fields += media()
    # The song: a ring of light opened by a touched star. Its height is the time since the touch.
    fields.append(light("zenith.heavens.song", "The Song", "a wave across the bands when a star is touched", (0, -1000.0, 0),
                        (1, 1, 1), 0.0, 1.0, 0.0, 0.0, radiance=0.0,
                        chroma=let("behind", max_(sub(mul(0.8, Y), hyp(X, Z)), 0.0),
                                   mul(clamp(mul(v("behind"), 1.2)), exp_("behind", -0.26), vec3(1.0, 0.86, 1.0))),
                        props={"sungAt": pv("float", -100.0), "zenithSong": pv("bool", True)}))
    return beings, mats, fields


def beam_field(sign):
    """Twelve beams from the twelve lights to the star. In one bay it is a single line in the
    (outward, up) plane, so its distance is one linear form. The pulses run inward."""
    dx, dy = -ORB_R, STAR_Y - ORB_Y
    ln = math.hypot(dx, dy)
    ux, uy = dx / ln, dy / ln
    yy = mul(sign, Y) if sign < 0 else Y
    # box centre is at height c0, so y here is measured from it
    c0 = 0.5 * (ORB_Y + STAR_Y)
    along = add(mul(ux, sub(v("a"), ORB_R)), mul(uy, add(yy, c0 - ORB_Y)))
    across = add(mul(-uy, sub(v("a"), ORB_R)), mul(ux, add(yy, c0 - ORB_Y)))
    d2 = add(sq(across), sq(v("b")))
    pulse = let("ph", poly((0.30, {"s": 1}), (-1.9, {"t": 1})), sin_("ph", 1.0, 0.0, 0.5))
    beam = let("s", along, let("d2", d2, mul(clamp(mul(v("s"), 2.0)), clamp(mul(sub(ln, v("s")), 2.0)),
               add(mul(0.52, exp_("d2", -16.0)), mul(0.050, exp_("d2", -1.5))), add(0.75, pulse),
               add(0.55, mul(0.020, v("s"))))))
    return beam, c0


def media():
    out = []
    rr2 = add(sq(X), sq(Y), sq(Z))
    for sign, tail, gain in ((1, "", 1.0), (-1, ".reflected", MIRROR * 0.8)):
        beam, c0 = beam_field(sign)
        half = 0.5 * (STAR_Y - ORB_Y)
        # The cheap gate: a cone shell around the beams, everywhere else in the box is empty.
        slope = ORB_R / (STAR_Y - ORB_Y)
        shell = sub(1.6, abs_(sub(hyp(X, Z), mul(slope, sub(half, Y if sign > 0 else mul(-1.0, Y))))))
        out.append(glow(f"zenith.heavens.beams{tail}", "The Twelve Beams" + (" in the glass" if tail else ""),
                        "each of the Zone's twelve lights answering one star", (0, c0 * sign, 0), (ORB_R + 0.6, half, ORB_R + 0.6),
                        clamp(mul(shell, 8.0)), mul(gain, bays(12, 0.0, beam), vec3(0.92, 0.95, 1.20))))
        # The Morning Star: a core, a glow, and eight long rays in the plane a Person looks up through.
        body = let("r2", rr2, let("tw", add(0.92, sin_("t", 1.3, 0.0, 0.08)),
               mul(v("tw"), clamp(mul(0.14, sub(7.6, sqrt_(v("r2"))))),
                   add(mul(div(0.055, add(0.09, v("r2"))), vec3(1.0, 0.92, 0.78)), mul(exp_("r2", -1.6, 0.0, 2.6), vec3(1.0, 0.98, 0.94)),
                       mul(long_ray(X, Z), vec3(1.0, 0.86, 0.66)), mul(long_ray(Z, X), vec3(1.0, 0.86, 0.66)),
                       mul(0.6, long_ray(poly((0.7071, {"x": 1}), (0.7071, {"z": 1})), poly((0.7071, {"x": 1}), (-0.7071, {"z": 1}))), vec3(0.8, 0.9, 1.2)),
                       mul(0.6, long_ray(poly((0.7071, {"x": 1}), (-0.7071, {"z": 1})), poly((0.7071, {"x": 1}), (0.7071, {"z": 1}))), vec3(0.8, 0.9, 1.2))))))
        out.append(glow(f"zenith.heavens.morning-star{tail}", "The Morning Star" + (" in the glass" if tail else ""),
                        "one star standing over the altar", (0, STAR_Y * sign, 0), (7.6, 7.6, 7.6), 1.0, mul(gain, body)))
    # the sea of glass: a twelvefold inlay of light at the waterline
    line = lambda e, w: clamp(sub(1.0, mul(abs_(e), 1.0 / w)))
    figure = let("rr", hyp(X, Z), add(
        mul(0.9, line(sub(v("rr"), 9.0), 0.10)), mul(0.9, line(sub(v("rr"), 9.5), 0.05)), mul(0.8, line(sub(v("rr"), 26.0), 0.16)),
        mul(0.8, line(sub(v("rr"), 5.2), 0.07)),
        bays(12, 0.0, add(mul(line(v("b"), 0.08), clamp(mul(sub(v("a"), 9.35), 6.0)), clamp(mul(sub(26.0, v("a")), 6.0))),
                          mul(0.75, line(sub(add(mul(0.30, v("a")), v("b")), 7.8 * 0.72), 0.09), clamp(mul(sub(v("a"), 9.35), 6.0)))))))
    wave = let("rr", hyp(X, Z), let("ph", poly((0.55, {"rr": 1}), (-1.1, {"t": 1})), add(0.60, sin_("ph", 1.0, 0.0, 0.40))))
    out.append(glow("zenith.heavens.sea", "The Glass", "a twelvefold figure drawn in light on the sea of glass", (0, 0, 0), (60.0, 0.03, 60.0),
                    1.0, add(vec3(0.010, 0.014, 0.030), mul(wave, figure, clamp(mul(0.05, sub(46.0, hyp(X, Z)))), vec3(4.6, 3.3, 1.6)))))
    return out


def long_ray(a, b):
    """One long thin ray along a, tapering: 1 / (1 + (width-scaled offset)^2), faded along a."""
    off2 = add(sq(b), sq(Y))
    return mul(div(0.0050, add(0.0040, off2)), sq(clamp(sub(1.0, mul(abs_(a), 1.0 / 7.4)))), 0.50)


def laws(stamp):
    since = clamp(poly((1, {"t": 1}), (-1, {"sung": 1})), 0.0, 9.0)
    # one star is touched and all twelve answer, a little after one another round the circle
    late = clamp(poly((1, {"t": 1}), (-1, {"sung": 1}), (-1, {"delay": 1})), 0.0, 9.0)
    leap = let("e", late, mul(0.62, exp_("e", -1.3), abs_(sin_("e", 5.2))))
    return [
        law("law-zenith-star-sing", "Celestial Zenith: touch one star and it sings", 0, 0, cond("zenithSinger", 0, True),
            sequence(sound("acoustic.frequency", "acoustic.amplitude", "sine"),
                     map_("@zenith.heavens.song.sungAt", {"t": "time"}, v("t")),
                     map_("@zenith.heavens.song.origin.x", {"a": "position.x"}, v("a")),
                     map_("@zenith.heavens.song.origin.z", {"a": "position.z"}, v("a"))),
            ["object-clicked"], stamp),
        law("law-zenith-stars-breathe", "Celestial Zenith: the twelve stars breathe, and all answer the one that was touched", 1, 1, cond("zenithStar", 0, True),
            sequence(map_("position.y", {"base": "starBaseY", "ph": "starPhase", "side": "starSide", "delay": "starDelay",
                                         "sung": "@zenith.heavens.song.sungAt", "t": "time"},
                          mul(v("side"), add(v("base"), let("w", poly((0.8, {"t": 1}), (1, {"ph": 1})), sin_("w", 1.0, 0.0, 0.10)), leap))),
                     map_("rotation", {"turn": "starTurn", "ph": "starPhase", "t": "time"},
                          vec3(0.0, let("w", poly((0.5, {"t": 1}), (1, {"ph": 1})), add(v("turn"), sin_("w", 1.0, 0.0, 24.0))), 0.0))),
            [], stamp),
        law("law-zenith-bands-turn", "Celestial Zenith: the bands turn about the gold ring", 1, 1, cond("zenithBand", 0, True),
            sequence(map_("rotation", {"tilt": "bandTilt", "rate": "bandRate", "side": "bandSide", "t": "time"},
                          vec3(poly((1, {"tilt": 1, "side": 1}), (0.4, {"rate": 1, "side": 1, "t": 1})), poly((1, {"rate": 1, "t": 1})), 0.0))),
            [], stamp),
        law("law-zenith-song", "Celestial Zenith: the song crosses the bands as light", 1, 1, cond("zenithClock", 0, True),
            sequence(map_("@zenith.heavens.song.origin.y", {"t": "time", "sung": "@zenith.heavens.song.sungAt"}, mul(-15.0, since)),
                     map_("@zenith.heavens.song.light.intensity", {"t": "time", "sung": "@zenith.heavens.song.sungAt"},
                          let("e", since, mul(0.55, exp_("e", -0.45), clamp(sub(9.0, v("e"))))))),
            [], stamp),
    ]


def build(stamp):
    beings, mats, fields = zenith()
    for b in beings:
        if b["objectID"] == "zenith.heavens.reflection":
            b["authoredProperties"]["zenithClock"] = pv("bool", True)
    return {"zone": ZONE, "objects": beings, "materials": mats, "spatialFields": fields,
            "rootProperties": {"view.farPlane": pv("float", FAR)}, "laws": laws(stamp)}
