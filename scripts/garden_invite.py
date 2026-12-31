"""Invite one more workshop into a Garden Room that is already saved, from the offer the workshop declares.

The Garden Room, its offers and every Law written here for an offer are Astra's (Codex / GPT-6.3 Astra;
garden_room.py, screen_offers and connect_atelier). Her compiler writes them when a room is first seeded. This
writes the same ones into a room that a Person has already lived in, and changes nothing that is there: it
adds beings, Relations, Laws and routes, and refuses if a name is taken. tests/zones/garden_invite_test.py gives
it Tide Studio's own declaration and asks for the Laws she wrote.

One thing is new. Her contract, screen-vector-v2, offers a field that stands still. A work may also live in
time, and then its picture means nothing without a moment to see it at. screen-vector-v3 is v2 with three more words:

    offer.clock     the name of a number on the presenting being: the moment the work is at in its workshop
    offer.begins    the work's first moment
    offer.lingers   how many seconds past that moment it is worth watching

The wall borrows the picture and keeps time of its own. It starts at the moment the work was left at, runs on for
as long as the work lingers, runs back three times as fast to where the work begins, and then forwards again. So
nobody who looks can move the maker's clock, and a work that has been hung is never used up. A workshop with a v3
offer shows its own picture at home, since there the picture and the clock must change together.

Claude Code / Claude Opus 5.6 / session 6c2bd01e-f5ce-44bb-8cec-0d52f456ffc2 / 2026-12-24.
"""
from __future__ import annotations

import copy
from pathlib import Path

import author_home_neighbors as art
import garden_continuity as room
import garden_room as gr
import home_exhibition_trial as ex
import home_swatch_trial as sw
from law_projections import observe_then
from home_exhibition_trial import all_of, eq, put
from home_swatch_trial import cell, identity, law, relation, value

HOME, EXHIBIT, HOLDER = "SwatchHouse", "atelier-exhibit", "atelier-presentation"
PICTURE, SCREEN = f"@{HOME}.{EXHIBIT}.", "@screen-channel"
REQUEST, BOUND = "painting-observation-requested", "painting-observation-bound"
V3, BACK = value("screen-vector-v3"), 3.0
RIGHT, HIDDEN = 1108.0, -300.0                          # where her second column of buttons stands, and where one waits


def number(v): return dict(t="double", v=float(v))
def compare(path, op, v): return dict(kind=0, path=path, op=op, operand=number(v))      # 1 is not equal, 2 below, 3 at most, 4 above, 5 at least


def saved(root, kind, name):
    found = [p for p in (root/kind/name).glob("*") if p.suffix in (".json", ".ecform") and p.stem in ("zone", "home")]
    if len(found) != 1:
        raise ValueError(f"Expected one saved {name}")
    return found[0]


def offer_of(doc):
    """The one offer a workshop declares, read by Astra's own reader. Returns (token, spec, living)."""
    plain, living = copy.deepcopy(doc), None
    for edge in plain["formationRelations"]:
        props = edge.get("authoredProperties", {})
        if props.get("offer.contract") != V3:
            continue
        clock, begins, lingers = (props.pop("offer." + k, {}) for k in ("clock", "begins", "lingers"))
        source, = (o for o in doc["world"]["objects"] if o["objectID"] == edge["entityB"])
        if (clock.get("t") != "string" or source["authoredProperties"].get(clock["v"], {}).get("t") != "double"
                or begins.get("t") != "double" or lingers.get("t") != "double" or not lingers["v"] > 0):
            raise ValueError("A living offer names a clock that is a number, where it begins, and how long it lingers")
        living = (clock["v"], begins["v"], lingers["v"])
        props["offer.contract"] = value("screen-vector-v2")
    offers = gr.screen_offers([plain])
    if len(offers) != 1 or len(offers[0][1]) != 8:
        raise ValueError("Expected one scoped offer")
    return *offers[0], living


def places(root, home):
    """Which rows of the right column are taken, by any button that stands there or will."""
    objects = {o["objectID"]: o for o in home["world"]["objects"]}
    taken = {o["y2D"] for o in objects.values() if o.get("x2D") == RIGHT}
    for name in home["lawRefs"]:
        if name.endswith("-position-false") or name.endswith("-position-true"):
            for act in room.load(root/room.law_file(name))["law"]["actionModel"].get("children", ()):
                handle = act.get("path", "").removeprefix(f"@{HOME}.").removesuffix(".x2D")
                if act.get("operand", {}).get("v") == RIGHT:
                    taken.add(objects[name.rsplit("-position", 1)[0] if handle == "x2D" else handle]["y2D"])
    free = lambda rows: next((y for y in rows if not any(abs(y - t) < 50 for t in taken)), None)
    pin, door = free(range(128, 400, 56)), free(range(418, 560, 56))
    if pin is None or door is None:
        raise ValueError("Home needs another page of offer controls")
    return float(pin), float(door)


def offer_laws(token, spec, living, home, workshop, manifest, at, laws, agent):
    """Astra's Laws, buttons, Relations and routes for one offer, and the wall's time if the work has any."""
    caption, provider, role, field, member, gate, label, back = spec
    gate, wants = f"@{provider}.{member}.{gate}", PICTURE + "wantsPainting"
    TEAL, ask = gr.TEAL, dict(kind=10, eventType=REQUEST, publishSubject=EXHIBIT)
    sw.INJECTOR = ex.INJECTOR = agent

    def declare(doc, name, target, condition, actions, event=None, level=False, plain=False):
        record = law(name, target, condition if plain else all_of(identity(target), condition), actions, event=event)
        if event:
            record["law"]["scope"] = 0
        if level:
            record["law"]["activation"] = 1
        laws[name] = record
        doc["lawRefs"].append(name)

    def route(doc, handle, destination, condition=None, **more):
        doc["formationRelations"].append(relation(handle, destination, "opens-view"))
        allowed = dict(kind=2, relationType="opens-view", otherId=destination)
        event = more.get("event", "visit-requested")
        declare(doc, handle + "-route", handle, all_of(allowed, condition) if condition else allowed,
                [dict(kind=10, eventType=event, publishObject=destination)], "object-clicked")
        manifest["routes"].append(dict(dict(source=doc["identifier"], button=handle, destination=destination, event=event,
                                            save=[], arrival="", checkpoint=False, release=""), **more))

    door = "room-open-" + token
    ex.button(home, door, label, RIGHT, at[1], 150, TEAL)
    route(home, door, provider)
    route(workshop, back, HOME, save=[provider])
    if not living:
        shown = (("colorPath", field), ("opacityPath", "offerMask"))
        source, = (o for o in workshop["world"]["objects"] if o["objectID"] == member)
        source["authoredProperties"].setdefault("offerMask", next(
            o for o in home["world"]["objects"] if o["objectID"] == EXHIBIT)["authoredProperties"]["frame"])
        declare(workshop, "offer-view-" + token, provider, identity(provider),
                [dict(kind=12, path=SCREEN, propertyName="output." + k, operand=value(f"@{provider}.{member}.{v}")) for k, v in shown], "zone-entered")
        declare(workshop, "offer-release-" + token, provider, all_of(*(eq(f"{SCREEN}.output.{k}", f"@{provider}.{member}.{v}") for k, v in shown)),
                [dict(kind=14, path=SCREEN, propertyName="output." + k) for k, _ in shown], "zone-exited")

    home["formationRelations"].append(relation(EXHIBIT, provider, "offer-" + token))
    record = law("atelier-pin-" + token, EXHIBIT, all_of(identity(EXHIBIT), eq("wantsPainting", True), eq("pin", token),
                                                         dict(kind=2, relationType="offer-" + token)), [], event=REQUEST)
    record["law"].update(scope=0, actionModel=observe_then(
        "canvas", f"@viaZone(offer-{token}).via.{role}.{field}", dict(kind=10, eventType=BOUND, publishSubject=EXHIBIT)))
    laws[record["identifier"]] = record
    home["lawRefs"].append(record["identifier"])

    pin = "room-pin-" + token
    ex.button(home, pin, caption, HIDDEN, at[0], 150, TEAL)
    allowed = all_of(eq(wants, False), eq(gate, True))
    for wanted, condition in ((True, art._any(eq("wantsPainting", True), eq(gate, False))), (False, allowed)):
        declare(home, f"{pin}-position-{str(wanted).lower()}", EXHIBIT, condition,
                [dict(kind=0, path=f"@{HOME}.{pin}.x2D", operand=dict(t="float", v=HIDDEN if wanted else RIGHT))], BOUND)
    hang = next(r for r in manifest["routes"] if r["button"] == "room-hang")["requireEvent"]
    route(home, pin, HOME, allowed, checkpoint=True, event=pin + "-requested", arrival=pin + "-started",
          requireEvent=dict(hang, requester=pin + "-change", whenTrue="atelier-pin-" + token))
    declare(home, pin + "-change", HOME, allowed, [put(PICTURE + "pin", token), put(wants, True), ask], pin + "-started")

    if living:
        clock, begins, lingers = living
        # Act VI, The Small Difference That Carries the World (repo root)
        # docs/Reflections on Earthcall's Progression/The_Small_Difference_That_Carries_the_World.md#act-vi--the-hand-finds-what-another-hand-has-made
        # Borrow the field, copy the starting moment. In garden_living_ink_walk.py
        # Home must change its picture while the paused studio keeps its time.
        # The moment it was left at, each time the wall takes hold of it.
        declare(home, "wall-time-of-" + token, EXHIBIT, all_of(eq("wantsPainting", True), eq("pin", token)),
                [cell("wallTime", f"@{provider}.{member}.{clock}", "copy"), sum_to("wallUntil", "wallTime", lingers),
                 dict(kind=0, path="wallFrom", operand=number(begins)), dict(kind=0, path="wallPace", operand=number(1))], BOUND)
    return declare


def sum_to(path, source, more):
    """path = source + more"""
    return dict(kind=8, path=path, bindings=dict(v=source), function=dict(input="x", pieces=[dict(mathNode=dict(op=0, scalarForm=dict(
        terms=[dict(c=1.0, factors=dict(v=1.0)), dict(c=float(more), factors={})])))]))


def wall_time(home, holder, declare, token):
    """The wall's own clock: once for a room, however many living works are offered."""
    exhibit, = (o for o in home["world"]["objects"] if o["objectID"] == EXHIBIT)
    mine, props = PICTURE + "wallTime", exhibit["authoredProperties"]
    if "wallTime" in props:
        return
    props.update(wallTime=number(1), wallPace=number(0), wallFrom=number(1), wallUntil=number(1), wallClock=value(mine))
    has = dict(kind=0, path=SCREEN + ".output.timePath", op=1, operand=value(""))
    # A slot that exists is written, so that a rule on the Screen is asked. Only one that does not is granted.
    declare(home, "wall-time-shown", HOME, has, [cell(SCREEN + ".output.timePath", PICTURE + "wallClock", "copy")], "zone-entered")
    declare(home, "wall-time-shown-first", HOME, dict(kind=5, children=[has]),
            [dict(kind=12, path=SCREEN, propertyName="output.timePath", operand=value(mine))], "zone-entered")
    declare(holder, "wall-time-released", HOME, eq(SCREEN + ".output.timePath", mine),
            [dict(kind=14, path=SCREEN, propertyName="output.timePath")], "zone-exited")
    seen = eq(SCREEN + ".output.colorPath", PICTURE + "canvas")
    declare(home, "wall-time-flows", EXHIBIT, all_of(seen, eq("wantsPainting", True), compare("wallPace", 1, 0)),
            [dict(kind=9, path="wallTime", bindings=dict(pace="wallPace"),
                  function=dict(input="pace", pieces=[dict(mathNode=dict(op=1, var="pace"))]))], level=True)
    for name, away, ahead, pace in (("back", 4, 5, -BACK), ("on", 2, 3, 1)):
        declare(home, "wall-time-turns-" + name, EXHIBIT,
                all_of(compare("wallPace", away, 0), dict(kind=0, path="wallTime", op=ahead, operandPath="wallUntil" if ahead == 5 else "wallFrom")),
                [dict(kind=0, path="wallPace", operand=number(pace))])


def stills(home, declare, tokens):
    """A work that has no time of its own stops the wall's clock."""
    declare(home, "wall-time-stops", EXHIBIT, dict(kind=5, children=[art._any(*(eq("pin", t) for t in tokens)) if len(tokens) > 1 else eq("pin", tokens[0])]),
            [dict(kind=0, path="wallPace", operand=number(0))], BOUND)


def invite(root, workshop, rules, agent):
    """Add `workshop`, a Zone that declares an offer, and its Laws to the room saved under `root`. Returns what was added."""
    root = Path(root)
    name = workshop["identifier"]
    if (root/"zones"/name).exists():
        raise ValueError(f"{name} is in this room already")
    files = {k: saved(root, *k) for k in (("homes", HOME), ("zones", HOLDER))}
    home, holder = (room.load(f) for f in files.values())
    manifest, workshop, laws = room.load(root/room.MANIFEST), copy.deepcopy(workshop), {r["identifier"]: r for r in rules}
    token, spec, living = offer_of(workshop)
    before = [len(home["world"]["objects"]), len(home["lawRefs"]), len(manifest["routes"])]
    signed = sw.INJECTOR, ex.INJECTOR
    try:
        declare = offer_laws(token, spec, living, home, workshop, manifest, places(root, home), laws, agent)
        if living:
            if any(n.startswith("wall-time-") for n in home["lawRefs"][:before[1]]):
                raise ValueError("A second living offer needs wall-time-stops to name both")
            wall_time(home, holder, declare, token)
            stills(home, declare, [token])
    finally:
        sw.INJECTOR, ex.INJECTOR = signed
    manifest["offerProviders"] = sorted({*manifest["offerProviders"], name})
    manifest["heldZones"].append(name)                  # its Laws and its original stay while the Person is elsewhere
    taken = [n for n in laws if (root/room.law_file(n)).exists()]
    if taken:
        raise ValueError(f"Laws of these names are in the room already: {taken[:3]}")
    for n, record in laws.items():
        room.store(root/room.law_file(n), record)
    room.store(root/"zones"/name/"zone.json", workshop)
    for file, doc in zip(files.values(), (home, holder)):
        room.store(file, doc)
    room.store(root/room.MANIFEST, manifest)
    return dict(token=token, laws=sorted(laws), beings=[o["objectID"] for o in home["world"]["objects"][before[0]:]],
                routes=[r["button"] for r in manifest["routes"][before[2]:]])
