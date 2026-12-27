"""Seed the Universal Art Math Simulation Zone: Living Ink, the first version of Zach's AMS.

    python3 scripts/living_ink.py bundle FOLDER       write the Zone and its Laws to an empty folder, to test or read
    python3 scripts/living_ink.py install --dry-run   say what would be added to the data home
    python3 scripts/living_ink.py install             add it

Zach, 2026-12-24: "PLZZZZZZZ MAKE THE FIRST VERSION", "WITHOUT A SINGLE LINE OF NEW PRODUCTION CPP". So there
is none: the Zone is one data being and the Laws below, over operations the engine already has. The picture
is living_ink_picture.py. The Zone is its own and not in the Sanctum, which Zach is building by hand.

A Zone installed before it had sound is given it by living_ink_sound.py, which keeps what is painted there.

Installing only ever adds: it refuses if any being of these names exists, stages everything beside its
final place, and puts the Zone last, so that a Zone never appears without its Laws.

How a stroke is made. An event said by one Law is heard by others a frame later, so as little as possible
passes between them. While the button is down `follow` writes one mark into the `pen`, every frame: from
where the mark began to the pointer, on the turning paper. When the pointer has moved a little, the `lay` Law
of the mark's place on the page copies the pen there, so the ink stays about two frames behind the hand.
When the mark is long enough, or the hand has bent, `next-mark` begins another where the ink now ends. There
is a `lay` Law for each of the 96 places because a path cannot yet be chosen by a number.

How it sounds. A painting is its own score. `sing` says of each place: when the clock passes the birth of the
mark there, sound it, its height on the paper as the note and its ink as the voice. So a mark sings as it is
made, a page run again is heard again, and one run backwards is heard backwards. No sound is recorded. Each
`lay` leaves its mark's birth, note and loudness as plain numbers in `born.N`, `note.N` and `loud.N`: they follow
from the mark, but reading one number out of the canvas reads all of it, and 96 Laws asking cost 450 ms a frame.

Claude Code / Claude Opus 5.6 / 2026-12-24.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from dataclasses import dataclass
from pathlib import Path
import tempfile
from typing import Callable

import living_ink_picture as p
import living_ink_space as space
from earthcall_data_home import data_root
from home_swatch_trial import AUTHOR, data_object, law, value, zone
from law_transfers import bind_together, cell
from living_ink_picture import add, larger, n, over, size, smaller, sub, times, var, vec, wave, where

AGENT = "Claude Code / Claude Opus 5.6 / Living Ink first seed / 2026-12-24"
ZONE, NAME, INK = "UniversalArtMathSimulation", "Universal Art Math Simulation", "living-ink"
# The Screen sees the canvas through a weak view held by the Law of arriving. A Zone's Laws are taken away when it is
# left, before any of them could hear it, and the view goes with them; so the picture leaves with the Person. The clock
# is named directly, so that it can still be read then: a time that does not resolve would refuse the next Zone's picture.
PICTURE, CLOCK = "@living-ink-arrive.picture", f"@{ZONE}.{INK}.clock"
POINTER, SCREEN = "@interaction-channel.", "@screen-channel"

# In GRAINs: how far the hand moves before the mark is laid again, the longest mark, and the shortest that may bend.
STEP, LONGEST, SHORT = 0.010/p.GRAIN, 0.16/p.GRAIN, 0.018/p.GRAIN
BEND = 0.09                                             # radians between a mark's first heading and its present one
WHEEL = 0.8                                             # radians a second
BACK, STILL, ON = -2, 0, 1
FRESH = ".astDefinition.pieces.0.mathNode"

# What a press lands on. Paper is 0 and bare desk is -1.
WIDTH_OF, PAGE, SURE, TURN, SOUND, PACE_OF, TIME = 11, 20, 22, 21, 23, 31, 40
LEAF, STIR, PETAL_OF, SHAPE = (24, 26), 25, 51, 60       # on a desk with a second sheet: LEAF is turned from the first, or back
EAR = 0.2                                               # a mark sings while the clock is within this many seconds after its birth


# ---- the small language the Laws are written in ----------------------------------------------------

def is_(path, op, other):
    """op: 0 is equal, 2 below, 3 at most, 4 above, 5 at least."""
    kind = "bool" if isinstance(other, bool) else "string" if isinstance(other, str) else "double"
    return dict(kind=0, path=path, op=op, operand=dict(t=kind, v=other if kind != "double" else float(other)))


def every(*c): return dict(kind=3, children=list(c))
def either(*c): return dict(kind=4, children=list(c))
def this(being): return dict(kind=8, otherId=being)
def put(path, v): return dict(kind=0, path=path, operand=dict(t="double", v=float(v)))
def say(event): return dict(kind=10, eventType=event)


def reckon(path, *pieces, **reads):
    """Set `path` to an expression of what is read. Pieces are (node, region or None); the first that holds counts."""
    made = [dict(mathNode=x[0], **({"where": x[1]} if x[1] else {})) if isinstance(x, tuple) else dict(mathNode=x) for x in pieces]
    return dict(kind=8, path=path, function=dict(input="x", pieces=made), bindings=reads)


WINDOW = dict(U=POINTER + "pointerU", V=POINTER + "pointerV", w=POINTER + "windowWidth", h=POINTER + "windowHeight")
WHEELS = dict(t="clock", spin="spin", lean="lean")
ACROSS = over(times(var("U"), var("w")), var("h"))      # the pointer in frame heights from the left


def pointed(axis, easel):
    """The pointer's place on the paper: living_ink_picture.place, said to a Law."""
    aside = times(sub(sub(ACROSS, over(var("w"), times(1/easel.across, var("h")))), easel.beside), 1/(p.GRAIN*easel.zoom))
    down = times(sub(var("V"), easel.down), 1/(p.GRAIN*easel.zoom))
    c, s = wave(1, "a"), wave(0, "a")
    body = add(times(c, var("px")), times(s, var("py"))) if axis == "x" else sub(times(c, var("py")), times(s, var("px")))
    return where(body, a=add(times(var("spin"), var("t")), var("lean")), px=aside, py=down)


def distance(ax, ay, bx, by):
    return n(15, vec(var(ax), var(ay), 0), vec(var(bx), var(by), 0))


def mirrored(axis):
    """The pointer's place in the first tile of the folded sheet: living_ink_space.place and folded, said to a Law."""
    across = times(sub(ACROSS, over(var("w"), times(2, var("h")))), 1/p.GRAIN)
    x, y, m, S = var("px"), var("py"), space.said(), var("S")
    turn = add(add(times(var("spin"), var("t")), var("lean")),
               over(add(times(var("whirl"), n(26, var("t"), var("from"), var("until"))), var("wound")), add(1, times(1/space.EDDY**2, var("far")))))
    steps, v = {}, var("v0")
    for i in range(space.FOLDS):
        for a in "ABE":
            steps[f"v{i}{a}"], v = p.turned(m[a], size(v)), var(f"v{i}{a}")
    return where(times(S, size(p.part(v, axis))), px=across, py=times(sub(var("V"), space.EASEL.down), 1/p.GRAIN), far=add(times(x, x), times(y, y)),
                 angle=turn, cos=wave(1, "angle"), sin=wave(0, "angle"), S=times(space.TILE, larger(1, var("C"))), D=sub(1, times(var("C"), var("C"))),
                 bulge=times(over(var("D"), times(S, S)), times(.25, var("far"))), down=add(1, var("bulge")),
                 v0=vec(over(add(times(var("cos"), x), times(var("sin"), y)), times(S, var("down"))),
                        over(sub(times(var("cos"), y), times(var("sin"), x)), times(S, var("down"))), over(sub(1, var("bulge")), var("down"))), **steps)


LENS = {k: "lens." + k for k in "csC"}
WATER = {k: k for k in ("whirl", "from", "until", "wound")}


@dataclass(frozen=True, eq=False)
class Sheet:
    """A side of the paper: which Properties hold it, and how the hand finds its place there."""
    mine: str               # the ending of the names of its Laws
    canvas: str
    pen: str
    fresh: str
    places: dict            # the numbers in each of the three that a Law writes
    nib: dict
    pool: dict
    first: int              # the number of its first mark, and how many pools it has
    pools: int
    spot: Callable          # axis -> the pointer's place
    reads: dict             # and what that must read


# ---- the Laws ------------------------------------------------------------------------------------

def laws(places, pen, pool, easel=p.FULL_PAGE, second=None):
    """The Laws of the desk and of its sheet, and of a `second` sheet if there is one."""
    made = []
    front = Sheet("", "canvas", "pen", "fresh", places, pen, pool, 0, p.POOLS, lambda axis: pointed(axis, easel), {})
    sheets = [front] + ([second] if second else [])
    track = p.LEAF_TRACK if second else p.TRACK
    # Only while this sheet is up. With one sheet nothing needs to be asked.
    up = lambda sheet, being="": [is_(being + "sheet", 0, sheets.index(sheet))] if second else []

    def on_desks(key, write):
        """The same write on the desk of every sheet."""
        paths = lambda x: [x] if isinstance(x, str) else x
        return [write(f"{sheet.canvas}.{path}") for sheet in sheets for path in paths(sheet.places[key])]
    shown = is_(SCREEN + ".output.colorPath", 0, PICTURE)

    def declare(name, when, *actions, event=None, level=False, on=INK):
        """Heard on an event, or on a condition becoming true, or (level) for as long as it is true."""
        record = law("living-ink-" + name, on, when, list(actions), event=event)
        record["injected_by"] = AGENT
        record["law"]["activation"] = 0 if event else 1 if level else 2
        made.append(record)

    on_canvas = lambda path: "canvas." + path
    silent = lambda which: [put(f"born.{at}", p.UNBORN) for at in which]

    # Arriving. The picture is made ready first, where nobody sees it. Then the Screen's clock and its picture change
    # together or not at all (Astra's bind_together), so a refusal can never leave another Zone's picture running on
    # this Zone's clock. Only then is what the last Zone left cleared. A group writes to slots that exist, so one that
    # does not is made just before, holding what changes nothing that is seen.
    has = lambda k: is_(SCREEN + ".output." + k, 1, "")
    lacks = lambda k: dict(kind=5, children=[has(k)])
    make = lambda k, v: dict(kind=12, path=SCREEN, propertyName="output." + k, operand=dict(t="string", v=v))
    screen = f"@{ZONE}.{INK}.screen."
    ways = (("arrive", [has("colorPath"), has("timePath")], []),
            ("arrive-timeless", [has("colorPath"), lacks("timePath")], [make("timePath", screen + "still")]),
            ("arrive-first", [lacks("colorPath")], [make("timePath", CLOCK), make("colorPath", "")]))
    for sheet, (name, when, ready) in ((sheet, way) for sheet in sheets for way in ways):
        declare(name + sheet.mine, every(this(ZONE), *when, *up(sheet, f"@{ZONE}.{INK}.")), cell(PICTURE, f"@{ZONE}.{INK}.{sheet.canvas}", "weak"), *ready,
                bind_together(cell(SCREEN + ".output.timePath", screen + "clock", "copy"), cell(SCREEN + ".output.colorPath", screen + "picture", "copy"),
                              then=[dict(kind=14, path=SCREEN, propertyName="output." + k) for k in ("opacityPath", "opacity", "time")]),
                event="zone-entered", on=ZONE)

    # Time.
    declare("time-flows", every(shown, is_("sliding", 0, 0), either(is_("pace", 4, 0), every(is_("pace", 2, 0), is_("clock", 4, 1)))),
            dict(kind=9, path="clock", function=dict(input="pace", pieces=[dict(mathNode=var("pace"))]), bindings=dict(pace="pace")), level=True)
    declare("time-begins", every(is_("pace", 2, 0), is_("clock", 3, 1)), put("clock", 1), put("pace", STILL),
            *on_desks("paceAt", lambda at: put(at, p.PACE_AT[STILL])))

    # A press: what is under the pointer?
    disc = lambda x, y, r: sub(n(15, vec(ACROSS, var("V"), 0), vec(x, y, 0)), r)
    buttons = [(k + 1, disc(p.LEFT/2, y, .031)) for k, y in enumerate(p.INK_AT.values())]
    buttons += [(WIDTH_OF + k, disc(p.LEFT/2, y, .032)) for k, y in enumerate(p.WIDTH_AT)]
    buttons += [(TURN, disc(p.LEFT/2, p.WHEEL_AT, .034)), (SOUND, disc(p.LEFT/2, p.SOUND_AT, .032))]
    buttons += [(PACE_OF + k, disc(x, p.TIME_AT, .027)) for k, x in enumerate(p.PACE_AT.values())]
    on_page = disc(p.LEFT/2, p.PAGE_AT, .036)
    on_track = larger(sub(track[0] - .02, ACROSS), larger(sub(ACROSS, sub(over(var("w"), var("h")), track[1] - .02)), sub(1 - p.BELOW, var("V"))))
    on_paper = larger(sub(p.LEFT, ACROSS), sub(var("V"), 1 - p.BELOW))
    if easel.edges:
        left, top, right, bottom = easel.edges
        on_paper = larger(larger(sub(left, var("U")), sub(var("U"), right)), larger(sub(top, var("V")), sub(var("V"), bottom)))
    papers = {front: (on_paper, [])}
    if second:
        from_right = lambda x: sub(over(var("w"), var("h")), x)
        leaf = lambda i: [(LEAF[i], disc(from_right(p.LEAF_AT), p.TIME_AT, .031))]
        papers[front] = on_paper, leaf(0)
        side = [(PETAL_OF + i, disc(from_right(p.LEFT/2), y, .032)) for i, y in enumerate(space.PETALS_AT.values())]
        side += [(STIR, disc(from_right(p.LEFT/2), space.STIR_AT, .032)),
                 (SHAPE, larger(sub(size(sub(from_right(p.LEFT/2), ACROSS)), .034), sub(size(sub(var("V"), sum(space.BEND_AT)/2)), (space.BEND_AT[1] - space.BEND_AT[0])/2 + .02)))]
        papers[second] = larger(on_paper, sub(ACROSS, from_right(p.LEFT))), side + leaf(1)
    for sheet, (paper, more) in papers.items():
        declare("press" + sheet.mine, every(shown, *up(sheet), is_(POINTER + "leftDown", 0, True), is_(POINTER + "pointerLocked", 0, False)),
                reckon("touched", (p.num(0), paper), *((p.num(k), region) for k, region in [*buttons, *more]),
                       (add(PAGE, times(SURE - PAGE, var("asked"))), on_page), (p.num(TIME), on_track), p.num(-1), asked="asked", **WINDOW),
                say("living-ink-pressed"))

    def pressed(name, when, *actions):
        declare(name, when, *actions, event="living-ink-pressed")

    # The desk.
    chosen = lambda first, options: [(p.num(v), sub(size(sub(var("k"), first + i)), .25)) for i, v in enumerate(options)]
    pressed("choose-ink", every(is_("touched", 5, 1), is_("touched", 3, len(p.INKS))),
            *(reckon(f"{sheet.fresh}." + sheet.pool[c], *chosen(1, [ink[i]/p.SOAK for ink in p.INKS.values()]), k="touched") for sheet in sheets for i, c in enumerate("rgb")),
            put("dipped", 1), *on_desks("inkAt", lambda at: reckon(at, *chosen(1, p.INK_AT.values()), k="touched")),
            *([reckon("inkIs", var("k"), k="touched")] if second else []))
    pressed("choose-brush", every(is_("touched", 5, WIDTH_OF), is_("touched", 3, WIDTH_OF + 2)),
            reckon("width", *chosen(WIDTH_OF, [w/p.GRAIN for w in p.WIDTHS]), k="touched"),
            *on_desks("widthAt", lambda at: reckon(at, *chosen(WIDTH_OF, p.WIDTH_AT), k="touched")))
    pressed("choose-pace", every(is_("touched", 5, PACE_OF), is_("touched", 3, PACE_OF + 2)),
            reckon("pace", *chosen(PACE_OF, p.PACE_AT), k="touched"),
            *on_desks("paceAt", lambda at: reckon(at, *chosen(PACE_OF, p.PACE_AT.values()), k="touched")))
    # The wheel starts or stops where it stands: spin * t + lean must not jump.
    pressed("turn-wheel", is_("touched", 0, TURN),
            reckon("nextSpin", (p.num(p.SOME), sub(WHEEL/2, var("spin"))), p.num(WHEEL), spin="spin"),
            reckon("lean", add(var("lean"), times(sub(var("spin"), var("next")), var("t"))), next="nextSpin", **WHEELS),
            cell("spin", "nextSpin", "copy"),
            *(write for k in ("spin", "lean") for write in on_desks(k, lambda at: reckon(at, var(k), **{k: k}))))
    # A fresh page asks twice, since it cannot be undone.
    pressed("ask-page", is_("touched", 0, PAGE), put("asked", 1), *on_desks("warn", lambda at: put(at, 1)))
    for sheet in sheets:
        size_of = sheet.pools*p.EACH
        pressed("fresh-page" + sheet.mine, every(is_("touched", 0, SURE), *up(sheet)) if second else is_("touched", 0, SURE),
                *(cell(f"{sheet.canvas}.{slot}", sheet.fresh + FRESH, "copy") for slot in sheet.places["pools"]), *silent(range(sheet.first, sheet.first + size_of)),
                put("clock", 1), put("ear", 1 - EAR), put("pace", ON), *on_desks("paceAt", lambda at: put(at, p.PACE_AT[ON])), put("slot", sheet.first + size_of - 1),
                *(still_water(sheet) if sheet is second else []))
    pressed("never-mind", every(is_("asked", 0, 1), either(is_("touched", 2, PAGE), is_("touched", 4, PAGE))),
            put("asked", 0), *on_desks("warn", lambda at: put(at, p.SOME)))
    # The timeline is t = 1 + 60 f/(1 - f): the beginning at its left, one minute in at its middle, and the far future at its right.
    along = n(26, over(sub(ACROSS, track[0]), sub(over(var("w"), var("h")), sum(track))), 0, 0.985)
    there = reckon("clock", where(add(1, over(times(p.HALF_LIFE, var("f")), sub(1, var("f")))), f=along), **WINDOW)
    listen = reckon("ear", sub(var("t"), EAR), t="clock")
    pressed("take-time", is_("touched", 0, TIME), there, listen, put("sliding", 1))
    declare("slide-time", every(shown, is_("sliding", 0, 1), is_(POINTER + "leftDown", 0, True)), there, listen, level=True)

    declare("leave-time", every(is_("sliding", 0, 1), is_(POINTER + "leftDown", 0, False)), put("sliding", 0))

    # The hand. held: 0 up, 1 drawing, 2 lifted with its last ink still to lay.
    now = {sheet: [reckon("now" + axis.upper(), sheet.spot(axis), **WINDOW, **WHEELS, **sheet.reads) for axis in "xy"] for sheet in sheets}
    A = dict(ax="fromX", ay="fromY", bx="nowX", by="nowY")

    # living_ink_picture.drawn, said to a Law: the ten numbers of a mark from A to B.
    def numbers(body):
        """`body` with c, s the heading (1, 0 when the hand is still), mx, my the middle and g the gap."""
        return where(add(body, p.SOME), g=distance("ax", "ay", "bx", "by"),
                     c=over(add(sub(var("bx"), var("ax")), 1e-5), add(var("g"), 1e-5)), s=over(sub(var("by"), var("ay")), add(var("g"), 1e-5)),
                     mx=times(.5, add(var("ax"), var("bx"))), my=times(.5, add(var("ay"), var("by"))))
    c, s, mx, my, g, w = map(var, ("c", "s", "mx", "my", "g", "width"))
    wide = times(w, w)
    fills = dict(sx=c, sy=s, s0=sub(0, add(times(c, mx), times(s, my))), hx=s, hy=sub(0, c), h0=sub(times(c, my), times(s, mx)),
                 l0=sub(sub(var("t"), times(p.REACH**2, times(g, g))), wide), w0=sub(var("t"), wide), born=sub(var("t"), 1/p.DAWN),
                 mass=add(times(times(g, w), 1/math.sqrt(math.pi)), times(p.DOT, wide)))
    fill = {sheet: [reckon(f"{sheet.pen}." + sheet.nib[k], numbers(fills[k]), **A, width="width", t="clock") for k in p.KEYS] for sheet in sheets}

    # The mark's score, from living_ink_picture.pitch and loudness.
    whole = lambda x: n(3, n(12, vec(x, 0, 0), arg="Floor"), arg="x")
    step = n(26, times(5*p.OCTAVES, sub(.5, times(add(var("ay"), var("by")), .5*p.GRAIN/(1 - p.BELOW)))), 0, 5*p.OCTAVES)
    tune = lambda step, **reads: [reckon("bornNow", sub(var("t"), 1/p.DAWN), t="clock"), reckon("loudNow", add(p.SOFT, times(p.FULL, w)), width="width"),
             reckon("noteNow", times(p.LOWEST, p.power(2, times(whole(times(whole(step), 12/5)), 1/12))), **reads)]
    fill[front] += tune(step, ay="fromY", by="nowY")
    if second:          # its strokes are all in one small tile, so the note is how high the hand is
        fill[second] += tune(n(26, times(5*p.OCTAVES, sub(1, times(var("v"), 1/(1 - p.BELOW)))), 0, 5*p.OCTAVES), v=POINTER + "pointerV")

    # The next place on the page: beside the last, or the oldest pool when this one is full or the ink is new.
    first = times(p.EACH, n(3, n(12, vec(over(var("slot"), p.EACH), 0, 0), arg="Floor"), arg="x"))
    full = smaller(sub(p.EACH - 1.5, sub(var("slot"), first)), sub(.5, var("dipped")))
    last = lambda sheet: sheet.first + p.EACH*(sheet.pools - 1) - .5          # past this, a full pool is followed by the sheet's first
    again = [(p.num(0), sub(last(front), var("slot")))]
    if second:
        again = [(p.num(second.first), sub(last(second), var("slot"))), (p.num(0), larger(sub(last(front), var("slot")), sub(var("slot"), second.first - .5)))]
    advance = [reckon("opening", (p.num(1), full), p.num(0), slot="slot", dipped="dipped"),
               reckon("slot", (add(var("slot"), 1), sub(var("full"), .5)), *again, add(first, p.EACH),
                      slot="slot", full="opening"),
               put("dipped", 0), put("gap", 0), put("bend", 0), put("headX", 0), put("headY", 0)]
    for sheet in sheets:
        pressed("touch-paper" + sheet.mine, every(is_("touched", 0, 0), *up(sheet)) if second else is_("touched", 0, 0), *now[sheet], bind_together(cell("fromX", "nowX", "copy"), cell("fromY", "nowY", "copy"),
                then=[put("tipX", 1e6), put("moved", 0), *advance, put("held", 1)]))     # its tip is far away, so a dot is laid at once
        declare("follow" + sheet.mine, every(shown, *up(sheet), is_("held", 0, 1), is_(POINTER + "leftDown", 0, True)), *now[sheet], *fill[sheet],
                reckon("moved", distance("x", "y", "a", "b"), x="nowX", y="nowY", a="tipX", b="tipY"),
                reckon("gap", distance("ax", "ay", "bx", "by"), **A),
                reckon("bend", over(size(sub(times(var("hx"), sub(var("by"), var("ay"))), times(var("hy"), sub(var("bx"), var("ax"))))), add(var("g"), 1e-5)),
                       g="gap", hx="headX", hy="headY", **A), level=True)
    # A mark's heading is taken once it is long enough to have one; the bend is measured from it.
    declare("heading", every(is_("held", 0, 1), is_("gap", 5, SHORT), is_("headX", 0, 0), is_("headY", 0, 0)),
            reckon("headX", over(sub(var("bx"), var("ax")), var("g")), bx="nowX", ax="fromX", g="gap"),
            reckon("headY", over(sub(var("by"), var("ay")), var("g")), by="nowY", ay="fromY", g="gap"), level=True)
    for sheet in sheets:
        declare("lift" + sheet.mine, every(is_("held", 0, 1), is_(POINTER + "leftDown", 0, False), *up(sheet)), *now[sheet], *fill[sheet], put("moved", 1e6), put("held", 2))
        for pool_at, slot in enumerate(sheet.places["pools"]):
            for mark_at, inside in enumerate(sheet.pool["marks"]):
                at = sheet.first + pool_at*p.EACH + mark_at
                declare(f"lay-{at}", every(is_("held", 5, 1), is_("opening", 0, 0), is_("slot", 0, at), is_("moved", 5, STEP)),
                        bind_together(*(cell(f"{k}.{at}", k + "Now", "copy") for k in ("note", "loud", "born")),
                                      cell("tipX", "nowX", "copy"), cell("tipY", "nowY", "copy"),
                                      then=[cell(f"{sheet.canvas}.{slot + inside}", sheet.pen + FRESH, "copy"), put("moved", 0)]), level=True)
    declare("next-mark", every(is_("held", 0, 1), either(is_("gap", 5, LONGEST), every(is_("gap", 5, 1.6*SHORT), is_("bend", 5, BEND)))),
            bind_together(cell("fromX", "tipX", "copy"), cell("fromY", "tipY", "copy"), then=advance), level=True)
    for sheet in sheets:
        for pool_at, slot in enumerate(sheet.places["pools"], sheet.first//p.EACH):
            declare(f"open-{pool_at}", every(is_("opening", 0, 1), is_("slot", 0, pool_at*p.EACH)),
                    bind_together(cell(f"sung.{pool_at}", "chord" if sheet is second else "voice", "copy"),
                                  then=[cell(f"{sheet.canvas}.{slot}", sheet.fresh + FRESH, "copy"), *silent(range(pool_at*p.EACH, (pool_at + 1)*p.EACH)), put("opening", 0)]), level=True)
    declare("rest", every(is_("held", 0, 2), is_("moved", 0, 0)), put("held", 0))

    # Sound. The Zone is what sounds, and not the being that holds the painting, which stands nowhere near the Person
    # and would be heard from there.
    mine = f"@{ZONE}.{INK}."
    declare("listen", is_("pace", 1, 0), listen, level=True)
    pressed("quiet", is_("touched", 0, SOUND), reckon("sound", sub(1, var("on")), on="sound"),
            *on_desks("sound", lambda at: reckon(at, larger(var("on"), p.SOME), on="sound")))
    for i, name in enumerate(p.INKS):
        pressed(f"voice-{name}", is_("touched", 0, i + 1), cell("voice", "voice." + name, "copy"))
    for sheet, at in ((sheet, sheet.first + i) for sheet in sheets for i in range(sheet.pools*p.EACH)):
        born = f"{mine}born.{at}"
        declare(f"sing-{at}", every(is_(mine + "sound", 0, 1), *up(sheet, mine),
                                    dict(kind=0, path=born, op=3, operandPath=mine + "clock"), dict(kind=0, path=born, op=4, operandPath=mine + "ear"),
                                    either(is_(mine + "pace", 1, 0), is_(mine + "sliding", 0, 1), every(is_(mine + "held", 5, 1), is_(mine + "slot", 0, at)))),
                bind_together(cell(mine + "acoustic.form", mine + f"sung.{at//p.EACH}", "copy"),      # in its own voice, or not at all
                              then=[dict(kind=18, path=f"{mine}note.{at}", input=f"{mine}loud.{at}", propertyName=INK)]), on=ZONE)
    if second:
        folded_laws(declare, pressed, on_desks, chosen, shown, second)
    return made


def still_water(sheet):
    """The whirlpool as it was before the first stir."""
    calm = dict(whirl=p.SOME, wound=p.SOME, **{"from": p.SOME}, until=1.0)
    return [write for k, v in calm.items() for write in (put(k, v), *(put(f"{sheet.canvas}.{at}", v) for at in sheet.places[k]))]


def folded_laws(declare, pressed, on_desks, chosen, shown, sheet):
    """What the second sheet can do. Two numbers are meant for any other Law to write, a Person's own included:
    `cornersTo` and `petalsTo`. Space goes there by itself, and everything painted goes with it."""
    on_sheet = lambda key, write: [write(f"{sheet.canvas}.{at}") for at in ([sheet.places[key]] if isinstance(sheet.places[key], str) else sheet.places[key])]

    # Turning the page. Each sheet keeps a clock and a next place of its own, and both are changed over at once.
    # Its picture goes up in the same act, or the one that is leaving would be seen for a frame at the other's time.
    for i, canvas in enumerate((sheet.canvas, "canvas")):
        pressed(f"turn-page-{i}", is_("touched", 0, LEAF[i]), cell(PICTURE, f"@{ZONE}.{INK}.{canvas}", "weak"),
                *(cell(a, b, "copy") for k in ("clock", "slot") for a, b in (("turn." + k, k), (k, "away." + k), ("away." + k, "turn." + k))),
                reckon("ear", sub(var("t"), EAR), t="clock"), put("dipped", 1), put("held", 0), put("sheet", 1 - i))

    # The shape of space. The slider is taken as the timeline is; let go, it finds the nearest whole number.
    pressed("choose-petals", every(is_("touched", 5, PETAL_OF), is_("touched", 3, PETAL_OF + 2)), reckon("petalsTo", *chosen(PETAL_OF, space.PETALS), k="touched"),
            put("dipped", 1))
    top, bottom = space.BEND_AT
    few, many = space.CORNERS[0], space.CORNERS[-1]
    there = reckon("cornersTo", add(few, times((many - few)/(bottom - top), sub(n(26, var("v"), top, bottom), top))), v=POINTER + "pointerV")
    pressed("take-space", is_("touched", 0, SHAPE), there, put("bending", 1))
    declare("bend-space", every(shown, is_("bending", 0, 1), is_(POINTER + "leftDown", 0, True)), there, level=True)
    declare("leave-space", every(is_("bending", 0, 1), is_(POINTER + "leftDown", 0, False)), put("bending", 0),
            reckon("cornersTo", p.part(n(12, vec(add(var("q"), .5), 0, 0), arg="Floor"), "x"), q="cornersTo"))
    # Asked both ways round, because a Law that compares two Properties of its own being is woken only by the first.
    unlike = lambda *pairs: either(*(dict(kind=0, path=a, op=1, operandPath=b) for pair in pairs for a, b in (pair, pair[::-1])))
    near = lambda k: reckon(k, (var("to"), sub(size(sub(var("to"), var("at"))), .004)), add(var("at"), times(.14, sub(var("to"), var("at")))), at=k, to=k + "To")
    declare("space-goes", unlike(("corners", "cornersTo"), ("petals", "petalsTo")), near("corners"), near("petals"), level=True)
    # living_ink_space.lens, said to a Law. Fewer than two to a corner is no space at all, whatever a Law may have written.
    a, b = over(math.pi, larger(2, var("petals"))), over(math.pi, larger(2, var("corners")))
    numbers = dict(c=where(wave(1, "a"), a=a), s=where(wave(0, "a"), a=a), C=where(over(wave(1, "b"), wave(0, "a")), a=a, b=b))
    declare("space-is", unlike(("corners", "bentCorners"), ("petals", "bentPetals")),
            *(reckon("lens." + k, add(node, p.SOME), petals="petals", corners="corners") for k, node in numbers.items()),
            *on_sheet("C", lambda at: cell(at, "lens.C", "copy")),
            *on_sheet("cornersAt", lambda at: reckon(at, n(26, add(top - few*(bottom - top)/(many - few), times((bottom - top)/(many - few), var("q"))), top, bottom), q="corners")),
            cell("bentCorners", "corners", "copy"), cell("bentPetals", "petals", "copy"), level=True)
    first, step = space.PETALS_AT[4], (space.PETALS_AT[8] - space.PETALS_AT[4])/4       # the ring goes with the number, whoever wrote it
    declare("tile-is", dict(kind=0, path="lens.c", op=1, operandPath="tiled"), *(write for k in "cs" for write in on_sheet(k, lambda at: cell(at, "lens." + k, "copy"))),
            *on_sheet("petalsAt", lambda at: reckon(at, n(26, add(first - 4*step, times(step, var("q"))), first, first + 4*step), q="petals")),
            cell("tiled", "lens.c", "copy"), level=True)

    # A stir: the water turns for three seconds of the sheet's own time, from however it lies now. Time must run for that.
    turned = add(times(var("whirl"), n(26, var("t"), var("from"), var("until"))), var("wound"))
    pressed("stir", is_("touched", 0, STIR), reckon("wound", sub(turned, times(space.STIR, var("t"))), t="clock", **WATER), put("whirl", space.STIR),
            cell("from", "clock", "copy"), reckon("until", add(var("t"), space.STIRS), t="clock"),
            *(write for k in WATER for write in on_sheet(k, lambda at: reckon(at, var("v"), v=k))), put("pace", ON), *on_desks("paceAt", lambda at: put(at, p.PACE_AT[ON])))

    # More mirrors, fuller chords: a fifth, a triad, a seventh.
    for i, ink in enumerate(p.INKS, 1):
        for petals in space.PETALS:
            declare(f"chord-{ink}-{petals}", every(is_("inkIs", 0, i), is_("petalsTo", 0, petals)), cell("chord", f"chord.{ink}.{petals}", "copy"))


# ---- the Zone ------------------------------------------------------------------------------------

def opening():
    """What the page shows first: six arms that draw themselves as the clock starts, since a page is also its own film."""
    pools = []
    for k, ink in enumerate(p.INKS.values()):
        marks, last = [], None
        for i in range(p.EACH + 1):
            turn, out = k*math.tau/6 + 2.6*(i/p.EACH)**.8, (.045 + .30*(i/p.EACH))/p.GRAIN
            here = out*math.cos(turn), out*math.sin(turn)
            if last:
                marks.append(p.drawn(*last, *here, 1.4 + .42*i + .05*k, (.007 + .010*i/p.EACH)/p.GRAIN))
            last = here
        pools.append((ink, marks))
    return pools


def score(pools, first=0, size_of=p.POOLS*p.EACH):
    """What `lay` would have left beside each mark of these pools."""
    said = {}
    for at in range(size_of):
        marks = pools[at//p.EACH][1] if at//p.EACH < len(pools) else []
        m = marks[at % p.EACH] if at % p.EACH < len(marks) else None
        made = m and m["born"] < p.UNBORN/2
        note = p.step_note(3 + 3*(at//p.EACH) + (at % p.EACH)//2) if first else p.pitch(m) if made else p.LOWEST       # a folded sheet's opening climbs
        said.update({f"born.{first + at}": m["born"] if made else p.UNBORN, f"note.{first + at}": note if made else p.LOWEST, f"loud.{first + at}": p.loudness(m) if made else 0})
    return said


def behind(pools):
    """The second sheet: its state for the being that holds the desk, and how the Laws find their way in it."""
    canvas, places = space.canvas([space.pool(*x) [0] for x in pools])
    at = "astDefinition.pieces.0.mathNode"
    small = lambda node: dict(t="vector_field", v=dict(mode="AST", astDefinition=dict(input="x", pieces=[dict(mathNode=node)])))
    nib, pen = p.located(space.mark())
    well, pool = space.pool(p.INKS["blue"])
    first = p.POOLS*p.EACH
    sheet = Sheet("-mirror", "mirror", "mirrorPen", "mirrorFresh", places, {k: at + v for k, v in pen.items()},
                  dict({k: at + pool[k] for k in "rgb"}, marks=pool["marks"]), first, space.POOLS, mirrored, dict(LENS, **WATER))
    petals, corners = 6, 4
    state = {"sheet": 0, "away.clock": 1, "away.slot": first + (len(pools)*p.EACH - 1) % (space.POOLS*p.EACH), "turn.clock": 1, "turn.slot": 0, "bending": 0, "inkIs": 2,
             "petals": petals, "petalsTo": petals, "bentPetals": petals, "corners": corners, "cornersTo": corners, "bentCorners": corners, "tiled": space.lens(petals, corners)["c"],
             "whirl": p.SOME, "wound": p.SOME, "from": p.SOME, "until": 1, **{"lens." + k: v or p.SOME for k, v in space.lens(petals, corners).items()}}
    state.update(score(pools, first, space.POOLS*p.EACH))
    chord = lambda ink, petals: p.voice(ink, CHORDS[petals])
    words = {f"chord.{ink}.{petals}": chord(ink, petals) for ink in p.INKS for petals in space.PETALS}
    words.update({f"sung.{p.POOLS + i}": chord(nearest(pools[i][0]) if i < len(pools) else "blue", petals) for i in range(space.POOLS)}, chord=chord("blue", petals))
    return sheet, dict(mirror=canvas, mirrorPen=small(nib), mirrorFresh=small(well)), state, words


CHORDS = {4: (1, 3/2), 6: (1, 5/4, 3/2), 8: (1, 5/4, 3/2, 15/8)}


def nearest(colour):
    """The name of the ink a colour is, or is most like."""
    return min(p.INKS, key=lambda k: sum((a - b)**2 for a, b in zip(colour, p.INKS[k])))


def seed(pools=None, easel=p.FULL_PAGE, folded=None):
    """The Zone and its Laws. `folded` is what is painted on its second sheet; None is a desk without one."""
    pools = opening() if pools is None else pools
    canvas, places = p.canvas([p.pool(*x)[0] for x in pools], easel=easel, leaf=folded is not None)
    second, fields, more, spoken = (None, {}, {}, {}) if folded is None else behind(folded)
    at = "astDefinition.pieces.0.mathNode"
    nib, pen = p.located(p.mark())
    well, pool = p.pool(p.INKS["blue"])
    pen = {k: at + v for k, v in pen.items()}
    pool = dict({k: at + pool[k] for k in "rgb"}, marks=pool["marks"])
    # `pen` is one mark and `fresh` an empty pool of the chosen ink. Only Laws read them, so the names a mark
    # expects need no meaning there.
    small = lambda node: dict(t="vector_field", v=dict(mode="AST", astDefinition=dict(input="x", pieces=[dict(mathNode=node)])))
    state = dict(clock=1, pace=ON, sliding=0, spin=p.SOME, nextSpin=p.SOME, lean=p.SOME, touched=-1, asked=0, held=0,
                 width=p.WIDTHS[1]/p.GRAIN, dipped=1, opening=0, slot=((len(pools) - 1) % p.POOLS)*p.EACH + p.EACH - 1,
                 nowX=0, nowY=0, fromX=0, fromY=0, tipX=0, tipY=0, moved=0, gap=0, headX=0, headY=0, bend=0, ear=1 - EAR, sound=1, bornNow=p.UNBORN, noteNow=p.LOWEST, loudNow=0)
    state.update(score(pools))
    state.update({"acoustic.referenceFrequency": p.LOWEST, "acoustic.duration": p.RINGS})
    inks = list(p.INKS)
    words = {"voice." + k: p.voice(k) for k in inks}
    words.update({f"sung.{i}": p.voice(nearest(pools[i][0]) if i < len(pools) else inks[i % len(inks)]) for i in range(p.POOLS)}, voice=p.voice("blue"))
    words.update({"screen.clock": CLOCK, "screen.picture": PICTURE})
    state["screen.still"] = 0
    state.update(more)
    words.update({"acoustic.form": p.voice("blue"), "acoustic.timeVariable": "t"}, **spoken)
    being = data_object(INK, {})
    being["injected_by"] = AGENT
    being["authoredProperties"].update({k: dict(t="double", v=float(v)) for k, v in state.items()},
                                       canvas=canvas, pen=small(nib), fresh=small(well), **fields,
                                       **{k: dict(t="string", v=v) for k, v in words.items()})
    being["authoredProperties"]["authoring.firstMover"] = value(AGENT)
    rules = laws(places, pen, pool, easel, second)
    room = zone(ZONE, [being], [r["identifier"] for r in rules], [])
    room.update(name=NAME, injected_by=AGENT)
    return room, rules


def files(pools=None, folded=None):
    """Every new file by its place under the data home. The Zone is last."""
    room, rules = seed(pools, folded=folded)
    named = {f"laws/{r['identifier']}/law.json": r for r in rules}
    named[f"zones/{ZONE}/zone.json"] = room
    return {k: (json.dumps(v, indent=1, allow_nan=False) + "\n").encode() for k, v in named.items()}


def install(base, dry_run):
    new = files()
    for name in new:                                    # any file at all in a being's folder means that it exists
        folder = (base/name).parent
        if folder.exists() and any(folder.iterdir()):
            raise SystemExit(f"Something already stands at {folder}. Nothing was changed.")
    print(f"{'Would add' if dry_run else 'Adding'} to {base}:")
    print(f"  zones/{ZONE}  \"{NAME}\", holding one data being, {INK}")
    print(f"  {len(new) - 1} Laws, laws/living-ink-*")
    print(f"  author {AUTHOR} (Zach); injected by {AGENT}")
    if dry_run:
        return
    for name, content in new.items():
        target = base/name
        target.parent.mkdir(parents=True, exist_ok=True)
        handle, staged = tempfile.mkstemp(prefix=".living-ink-", suffix=".part", dir=target.parent)
        try:
            with os.fdopen(handle, "wb") as out:
                out.write(content)
                out.flush()
                os.fsync(out.fileno())
            if Path(staged).read_bytes() != content:
                raise SystemExit(f"{staged} did not hold what was written to it.")
            os.link(staged, target)                     # atomic, and fails if something has just appeared there
        finally:
            os.unlink(staged)
    wrong = [k for k, v in new.items() if hashlib.sha256((base/k).read_bytes()).digest() != hashlib.sha256(v).digest()]
    if wrong:
        raise SystemExit(f"These do not read back as written: {wrong}")
    print(f"Added {len(new)} files and read them all back. No existing file was opened for writing.")


def main():
    options = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    options.add_argument("act", choices=("bundle", "install"))
    options.add_argument("folder", nargs="?", type=Path)
    options.add_argument("--dry-run", action="store_true")
    options.add_argument("--blank", action="store_true", help="bundle: an empty page, for the tests")
    said = options.parse_args()
    if said.act == "install":
        return install(said.folder or data_root(), said.dry_run)
    if not said.folder or (said.folder.exists() and any(said.folder.iterdir())):
        raise SystemExit("Name an empty folder for the bundle.")
    for name, content in files([] if said.blank else None).items():
        (said.folder/name).parent.mkdir(parents=True, exist_ok=True)
        (said.folder/name).write_bytes(content)


if __name__ == "__main__":
    main()
