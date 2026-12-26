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
from pathlib import Path
import tempfile

import living_ink_picture as p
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
FRESH = "fresh.astDefinition.pieces.0.mathNode"

# What a press lands on. Paper is 0 and bare desk is -1.
WIDTH_OF, PAGE, SURE, TURN, SOUND, PACE_OF, TIME = 11, 20, 22, 21, 23, 31, 40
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


# ---- the Laws ------------------------------------------------------------------------------------

def laws(places, pen, pool, easel=p.FULL_PAGE):
    made = []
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
    for name, when, ready in (("arrive", [has("colorPath"), has("timePath")], []),
                              ("arrive-timeless", [has("colorPath"), lacks("timePath")], [make("timePath", screen + "still")]),
                              ("arrive-first", [lacks("colorPath")], [make("timePath", CLOCK), make("colorPath", "")])):
        declare(name, every(this(ZONE), *when), cell(PICTURE, f"@{ZONE}.{INK}.canvas", "weak"), *ready,
                bind_together(cell(SCREEN + ".output.timePath", screen + "clock", "copy"), cell(SCREEN + ".output.colorPath", screen + "picture", "copy"),
                              then=[dict(kind=14, path=SCREEN, propertyName="output." + k) for k in ("opacityPath", "opacity", "time")]),
                event="zone-entered", on=ZONE)

    # Time.
    declare("time-flows", every(shown, is_("sliding", 0, 0), either(is_("pace", 4, 0), every(is_("pace", 2, 0), is_("clock", 4, 1)))),
            dict(kind=9, path="clock", function=dict(input="pace", pieces=[dict(mathNode=var("pace"))]), bindings=dict(pace="pace")), level=True)
    declare("time-begins", every(is_("pace", 2, 0), is_("clock", 3, 1)), put("clock", 1), put("pace", STILL),
            put(on_canvas(places["paceAt"]), p.PACE_AT[STILL]))

    # A press: what is under the pointer?
    disc = lambda x, y, r: sub(n(15, vec(ACROSS, var("V"), 0), vec(x, y, 0)), r)
    buttons = [(k + 1, disc(p.LEFT/2, y, .031)) for k, y in enumerate(p.INK_AT.values())]
    buttons += [(WIDTH_OF + k, disc(p.LEFT/2, y, .032)) for k, y in enumerate(p.WIDTH_AT)]
    buttons += [(TURN, disc(p.LEFT/2, p.WHEEL_AT, .034)), (SOUND, disc(p.LEFT/2, p.SOUND_AT, .032))]
    buttons += [(PACE_OF + k, disc(x, p.TIME_AT, .027)) for k, x in enumerate(p.PACE_AT.values())]
    on_page = disc(p.LEFT/2, p.PAGE_AT, .036)
    on_track = larger(sub(p.TRACK[0] - .02, ACROSS), larger(sub(ACROSS, sub(over(var("w"), var("h")), p.TRACK[1] - .02)), sub(1 - p.BELOW, var("V"))))
    on_paper = larger(sub(p.LEFT, ACROSS), sub(var("V"), 1 - p.BELOW))
    if easel.edges:
        left, top, right, bottom = easel.edges
        on_paper = larger(larger(sub(left, var("U")), sub(var("U"), right)), larger(sub(top, var("V")), sub(var("V"), bottom)))
    declare("press", every(shown, is_(POINTER + "leftDown", 0, True), is_(POINTER + "pointerLocked", 0, False)),
            reckon("touched", (p.num(0), on_paper), *((p.num(k), region) for k, region in buttons),
                   (add(PAGE, times(SURE - PAGE, var("asked"))), on_page), (p.num(TIME), on_track), p.num(-1), asked="asked", **WINDOW),
            say("living-ink-pressed"))

    def pressed(name, when, *actions):
        declare(name, when, *actions, event="living-ink-pressed")

    # The desk.
    chosen = lambda first, options: [(p.num(v), sub(size(sub(var("k"), first + i)), .25)) for i, v in enumerate(options)]
    pressed("choose-ink", every(is_("touched", 5, 1), is_("touched", 3, len(p.INKS))),
            *(reckon("fresh." + pool[c], *chosen(1, [ink[i]/p.SOAK for ink in p.INKS.values()]), k="touched") for i, c in enumerate("rgb")),
            put("dipped", 1), reckon(on_canvas(places["inkAt"]), *chosen(1, p.INK_AT.values()), k="touched"))
    pressed("choose-brush", every(is_("touched", 5, WIDTH_OF), is_("touched", 3, WIDTH_OF + 2)),
            reckon("width", *chosen(WIDTH_OF, [w/p.GRAIN for w in p.WIDTHS]), k="touched"),
            reckon(on_canvas(places["widthAt"]), *chosen(WIDTH_OF, p.WIDTH_AT), k="touched"))
    pressed("choose-pace", every(is_("touched", 5, PACE_OF), is_("touched", 3, PACE_OF + 2)),
            reckon("pace", *chosen(PACE_OF, p.PACE_AT), k="touched"),
            reckon(on_canvas(places["paceAt"]), *chosen(PACE_OF, p.PACE_AT.values()), k="touched"))
    # The wheel starts or stops where it stands: spin * t + lean must not jump.
    pressed("turn-wheel", is_("touched", 0, TURN),
            reckon("nextSpin", (p.num(p.SOME), sub(WHEEL/2, var("spin"))), p.num(WHEEL), spin="spin"),
            reckon("lean", add(var("lean"), times(sub(var("spin"), var("next")), var("t"))), next="nextSpin", **WHEELS),
            cell("spin", "nextSpin", "copy"),
            *(reckon(on_canvas(path), var(k), **{k: k}) for k in ("spin", "lean") for path in places[k]))
    # A fresh page asks twice, since it cannot be undone.
    pressed("ask-page", is_("touched", 0, PAGE), put("asked", 1), put(on_canvas(places["warn"]), 1))
    pressed("fresh-page", is_("touched", 0, SURE), *(cell(on_canvas(slot), FRESH, "copy") for slot in places["pools"]), *silent(range(p.POOLS*p.EACH)),
            put("clock", 1), put("ear", 1 - EAR), put("pace", ON), put(on_canvas(places["paceAt"]), p.PACE_AT[ON]), put("slot", p.POOLS*p.EACH - 1))
    pressed("never-mind", every(is_("asked", 0, 1), either(is_("touched", 2, PAGE), is_("touched", 4, PAGE))),
            put("asked", 0), put(on_canvas(places["warn"]), p.SOME))
    # The timeline is t = 1 + 60 f/(1 - f): the beginning at its left, one minute in at its middle, and the far future at its right.
    along = n(26, over(sub(ACROSS, p.TRACK[0]), sub(over(var("w"), var("h")), sum(p.TRACK))), 0, 0.985)
    there = reckon("clock", where(add(1, over(times(p.HALF_LIFE, var("f")), sub(1, var("f")))), f=along), **WINDOW)
    listen = reckon("ear", sub(var("t"), EAR), t="clock")
    pressed("take-time", is_("touched", 0, TIME), there, listen, put("sliding", 1))
    declare("slide-time", every(shown, is_("sliding", 0, 1), is_(POINTER + "leftDown", 0, True)), there, listen, level=True)

    declare("leave-time", every(is_("sliding", 0, 1), is_(POINTER + "leftDown", 0, False)), put("sliding", 0))

    # The hand. held: 0 up, 1 drawing, 2 lifted with its last ink still to lay.
    now = [reckon("nowX", pointed("x", easel), **WINDOW, **WHEELS), reckon("nowY", pointed("y", easel), **WINDOW, **WHEELS)]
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
    fill = [reckon("pen." + pen[k], numbers(fills[k]), **A, width="width", t="clock") for k in p.KEYS]

    # The mark's score, from living_ink_picture.pitch and loudness.
    whole = lambda x: n(3, n(12, vec(x, 0, 0), arg="Floor"), arg="x")
    step = n(26, times(5*p.OCTAVES, sub(.5, times(add(var("ay"), var("by")), .5*p.GRAIN/(1 - p.BELOW)))), 0, 5*p.OCTAVES)
    fill += [reckon("bornNow", sub(var("t"), 1/p.DAWN), t="clock"), reckon("loudNow", add(p.SOFT, times(p.FULL, w)), width="width"),
             reckon("noteNow", times(p.LOWEST, p.power(2, times(whole(times(whole(step), 12/5)), 1/12))), ay="fromY", by="nowY")]

    # The next place on the page: beside the last, or the oldest pool when this one is full or the ink is new.
    first = times(p.EACH, n(3, n(12, vec(over(var("slot"), p.EACH), 0, 0), arg="Floor"), arg="x"))
    full = smaller(sub(p.EACH - 1.5, sub(var("slot"), first)), sub(.5, var("dipped")))
    advance = [reckon("opening", (p.num(1), full), p.num(0), slot="slot", dipped="dipped"),
               reckon("slot", (add(var("slot"), 1), sub(var("full"), .5)), (p.num(0), sub(p.EACH*(p.POOLS - 1) - .5, var("slot"))), add(first, p.EACH),
                      slot="slot", full="opening"),
               put("dipped", 0), put("gap", 0), put("bend", 0), put("headX", 0), put("headY", 0)]
    pressed("touch-paper", is_("touched", 0, 0), *now, bind_together(cell("fromX", "nowX", "copy"), cell("fromY", "nowY", "copy"),
            then=[put("tipX", 1e6), put("moved", 0), *advance, put("held", 1)]))     # its tip is far away, so a dot is laid at once
    declare("follow", every(shown, is_("held", 0, 1), is_(POINTER + "leftDown", 0, True)), *now, *fill,
            reckon("moved", distance("x", "y", "a", "b"), x="nowX", y="nowY", a="tipX", b="tipY"),
            reckon("gap", distance("ax", "ay", "bx", "by"), **A),
            reckon("bend", over(size(sub(times(var("hx"), sub(var("by"), var("ay"))), times(var("hy"), sub(var("bx"), var("ax"))))), add(var("g"), 1e-5)),
                   g="gap", hx="headX", hy="headY", **A), level=True)
    # A mark's heading is taken once it is long enough to have one; the bend is measured from it.
    declare("heading", every(is_("held", 0, 1), is_("gap", 5, SHORT), is_("headX", 0, 0), is_("headY", 0, 0)),
            reckon("headX", over(sub(var("bx"), var("ax")), var("g")), bx="nowX", ax="fromX", g="gap"),
            reckon("headY", over(sub(var("by"), var("ay")), var("g")), by="nowY", ay="fromY", g="gap"), level=True)
    declare("lift", every(is_("held", 0, 1), is_(POINTER + "leftDown", 0, False)), *now, *fill, put("moved", 1e6), put("held", 2))
    nib = "pen.astDefinition.pieces.0.mathNode"
    for pool_at, slot in enumerate(places["pools"]):
        for mark_at, inside in enumerate(pool["marks"]):
            declare(f"lay-{pool_at*p.EACH + mark_at}", every(is_("held", 5, 1), is_("opening", 0, 0), is_("slot", 0, pool_at*p.EACH + mark_at), is_("moved", 5, STEP)),
                    bind_together(*(cell(f"{k}.{pool_at*p.EACH + mark_at}", k + "Now", "copy") for k in ("note", "loud", "born")),
                                  cell("tipX", "nowX", "copy"), cell("tipY", "nowY", "copy"),
                                  then=[cell(on_canvas(slot + inside), nib, "copy"), put("moved", 0)]), level=True)
    declare("next-mark", every(is_("held", 0, 1), either(is_("gap", 5, LONGEST), every(is_("gap", 5, 1.6*SHORT), is_("bend", 5, BEND)))),
            bind_together(cell("fromX", "tipX", "copy"), cell("fromY", "tipY", "copy"), then=advance), level=True)
    for pool_at, slot in enumerate(places["pools"]):
        declare(f"open-{pool_at}", every(is_("opening", 0, 1), is_("slot", 0, pool_at*p.EACH)), 
                bind_together(cell(f"sung.{pool_at}", "voice", "copy"),
                              then=[cell(on_canvas(slot), FRESH, "copy"), *silent(range(pool_at*p.EACH, (pool_at + 1)*p.EACH)), put("opening", 0)]), level=True)
    declare("rest", every(is_("held", 0, 2), is_("moved", 0, 0)), put("held", 0))

    # Sound. The Zone is what sounds, and not the being that holds the painting, which stands nowhere near the Person
    # and would be heard from there.
    mine = f"@{ZONE}.{INK}."
    declare("listen", is_("pace", 1, 0), listen, level=True)
    pressed("quiet", is_("touched", 0, SOUND), reckon("sound", sub(1, var("on")), on="sound"),
            reckon(on_canvas(places["sound"]), larger(var("on"), p.SOME), on="sound"))
    for i, name in enumerate(p.INKS):
        pressed(f"voice-{name}", is_("touched", 0, i + 1), cell("voice", "voice." + name, "copy"))
    for at in range(p.POOLS*p.EACH):
        born = f"{mine}born.{at}"
        declare(f"sing-{at}", every(is_(mine + "sound", 0, 1),
                                    dict(kind=0, path=born, op=3, operandPath=mine + "clock"), dict(kind=0, path=born, op=4, operandPath=mine + "ear"),
                                    either(is_(mine + "pace", 1, 0), is_(mine + "sliding", 0, 1), every(is_(mine + "held", 5, 1), is_(mine + "slot", 0, at)))),
                bind_together(cell(mine + "acoustic.form", mine + f"sung.{at//p.EACH}", "copy"),      # in its own voice, or not at all
                              then=[dict(kind=18, path=f"{mine}note.{at}", input=f"{mine}loud.{at}", propertyName=INK)]), on=ZONE)
    return made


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


def score(pools):
    """What `lay` would have left beside each mark of these pools."""
    said = {}
    for at in range(p.POOLS*p.EACH):
        marks = pools[at//p.EACH][1] if at//p.EACH < len(pools) else []
        m = marks[at % p.EACH] if at % p.EACH < len(marks) else None
        made = m and m["born"] < p.UNBORN/2
        said.update({f"born.{at}": m["born"] if made else p.UNBORN, f"note.{at}": p.pitch(m) if made else p.LOWEST, f"loud.{at}": p.loudness(m) if made else 0})
    return said


def nearest(colour):
    """The name of the ink a colour is, or is most like."""
    return min(p.INKS, key=lambda k: sum((a - b)**2 for a, b in zip(colour, p.INKS[k])))


def seed(pools=None, easel=p.FULL_PAGE):
    pools = opening() if pools is None else pools
    canvas, places = p.canvas([p.pool(*x)[0] for x in pools], easel=easel)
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
    words.update({"acoustic.form": p.voice("blue"), "acoustic.timeVariable": "t"})
    being = data_object(INK, {})
    being["injected_by"] = AGENT
    being["authoredProperties"].update({k: dict(t="double", v=float(v)) for k, v in state.items()},
                                       canvas=canvas, pen=small(nib), fresh=small(well),
                                       **{k: dict(t="string", v=v) for k, v in words.items()})
    being["authoredProperties"]["authoring.firstMover"] = value(AGENT)
    rules = laws(places, pen, pool, easel)
    room = zone(ZONE, [being], [r["identifier"] for r in rules], [])
    room.update(name=NAME, injected_by=AGENT)
    return room, rules


def files(pools=None):
    """Every new file by its place under the data home. The Zone is last."""
    room, rules = seed(pools)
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
