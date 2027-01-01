"""Zach's in-room control geometry pass. Apply only in One Room's unpublished copy.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 14:20 PST.
"""
from functools import partial

import garden_continuity as room
import garden_interface as art
import garden_mosaic as mosaic
import garden_mosaic_pages as pages
import garden_palette as palette
from garden_canvas import absolute, add, compare, either, mapped, number, sub, times, var
from garden_invite import saved
from garden_layouts import STYLE, position
from home_exhibition_trial import all_of, eq, identity, law, value
from law_transfers import bind_together, cell

AGENT = "Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 14:20 PST"
RECORD = "garden-stone-geometry.json"
MINIMUM, FULL, STEP = 24, 42, 6
TOOLS = (("narrow", "Width -", "W", -STEP), ("wide", "Width +", "W", STEP),
         ("reset", "Reset", "", 0), ("short", "Height -", "H", -STEP),
         ("tall", "Height +", "H", STEP))


def applied(root):
    return (root/RECORD).is_file()


def centered_axis(axis, size, shape):
    """Top-left follows the reserved seat center. The same rect drives UV picking."""
    start, span = "seat"+axis, "seat"+size
    target = axis.lower()+"2D"
    offset = add(var("origin"), times(.5, sub(FULL, var("extent"))))
    # Never keep writing the seat origin once the visible stone is inset.
    mismatch = dict(kind=6, lo=number(.5), bindings=dict(origin=start, extent=span, actual=target),
                    function=dict(input="x", pieces=[dict(mathNode=absolute(sub(offset, var("actual"))))]))
    return (mismatch, compare(shape, 1, span)), (
        mapped(target, offset, origin=start, extent=span), mapped(shape, var("extent"), extent=span))


def original_displacement(gate):
    # Native save emits an explicit empty operand beside operandPath.
    expected = either(compare("x2D", 1, "seatX"), compare("y2D", 1, "seatY"))
    if gate == expected:
        return True
    for child in expected["children"]:
        child["operand"] = {"t": "none"}
    return gate == expected


def give(root):
    zone = saved(root, "zones", palette.PIXEL)
    doc = room.load(zone)
    objects = doc["world"]["objects"]
    by_id = {obj["objectID"]: obj for obj in objects}
    roster = room.load(root/mosaic.RECORD)["roster"]
    if len(set(roster)) != 13 or len(roster) != 13:
        raise ValueError("Review Mosaic roster")
    changes = {}
    active = eq(STYLE, "Mosaic")
    picked = all_of(active, eq(mosaic.STATE+"editing", True),
                    dict(kind=5, children=[eq(mosaic.STATE+"moving", "")]))

    def declare(name, key, guard, actions, click=False):
        name = "stone-size-"+name
        path = root/room.law_file(name)
        if path.exists() or path in changes or name in doc["lawRefs"]:
            raise ValueError("Existing geometry Law "+name)
        rec = law(name, key, all_of(identity(key), guard), actions, event="object-clicked" if click else None)
        rec.update(injected_by=AGENT)
        rec["law"].update(scope=0 if click else 1, activation=0 if click else 1)
        changes[path] = rec
        doc["lawRefs"].append(name)

    # Extend both grouped transfers in each page switch. Keep the original
    # admission conditions, targets, metadata and existing page assignments.
    for old in pages.PAGES:
        for new in pages.PAGES:
            if old == new:
                continue
            path = root/room.law_file("mosaic-page-"+old+"-to-"+new)
            rec = room.load(path)
            body = rec["law"]
            if body["targets"] != [pages.button(new)] or body["actionModel"] != dict(
                    kind=5, children=[pages.exchange(roster, old, new)]):
                raise ValueError("Review changed page transfer "+rec["identifier"])
            body["actionModel"]["children"] = [pages.exchange(roster, old, new, axes="XYWH")]
            rec["geometry_by"] = AGENT
            changes[path] = rec

    shapes = ("shape.width2D", "shape.height2D")
    for i, key in enumerate(roster):
        obj = by_id[key]
        props = obj["authoredProperties"]
        fields = {"seat"+page+axis: number(FULL) for page in ("", *pages.PAGES) for axis in "WH"}
        if props.keys() & fields.keys() or obj["shapeParams"][9:11] != [FULL, FULL]:
            raise ValueError("Review existing stone dimensions on "+key)
        props.update(fields)
        path = root/room.law_file("mosaic-place-"+str(i))
        rec = room.load(path)
        body = rec["law"]
        gate = body["conditionModel"]["children"][1]["children"]
        if (body["targets"] != [key] or not original_displacement(gate[-1]) or body["actionModel"]["children"] != [
                mapped(a+"2D", var("coord"), coord="seat"+a.upper()) for a in "xy"]):
            raise ValueError("Review changed placement "+key)
        tests, writes = [], []
        for axis, size, shape in zip("XY", "WH", shapes):
            mismatch, commands = centered_axis(axis, size, shape)
            tests.extend(mismatch)
            writes.extend(commands)
        gate[-1] = either(*tests)
        body["actionModel"]["children"] = writes
        rec["geometry_by"] = AGENT
        changes[path] = rec
        # Orbit borrows these very same controls at the original diameter.
        declare("restore-"+str(i), key, all_of(eq(STYLE, "Orbit"),
                either(*(compare(s, 1, FULL) for s in shapes))), [position(s, FULL) for s in shapes])

    for index, (slug, label, axis, step) in enumerate(TOOLS):
        key = "garden-size-"+slug
        if key in by_id:
            raise ValueError("Existing size tool "+key)
        rgb = (.29, .17, .36) if not step else (.07, .31, .32) if axis == "W" else (.23, .26, .51)
        obj = palette.object_2d(key, -400, 9, 84, 40, "", label, rgb, z=58, properties={
            "authoring.person": value(palette.AUTHOR), "authoring.firstMover": value(AGENT),
            "fullSize": number(FULL), "label.size2D": number(13)})
        obj.update(authors=[palette.AUTHOR], injected_by=AGENT)
        objects.append(obj)
        art.inlay(doc, key, partial(art.ribbon, direction=0) if not step else art.cartouche)
        for suffix, when, x in (("show", picked, 196+91*index),
                                ("hide", dict(kind=5, children=[picked]), -400)):
            declare(slug+"-"+suffix, key, all_of(when, compare("x2D", 1, x)), [position("x2D", x)])
        for i, stone in enumerate(roster):
            prefix = "@"+stone+".seat"
            tests = [picked, eq(mosaic.STATE+"moving", stone)]
            if step:
                tests.append(compare(prefix+axis, 3 if step > 0 else 5,
                                     FULL-step if step > 0 else MINIMUM-step))
                action = dict(kind=1, path=prefix+axis, operand=number(step))
            else:
                action = bind_together(*(cell(prefix+a, "fullSize", "copy") for a in "WH"))
            declare(slug+"-"+str(i), key, all_of(*tests), [action], True)

    for path, rec in changes.items():
        room.store(path, rec)
    room.store(zone, doc)
    room.store(root/RECORD, dict(authors=[palette.AUTHOR], injected_by=AGENT, dimensions=["W", "H"]))
