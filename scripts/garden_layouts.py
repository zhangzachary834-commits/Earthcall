"""Zach's three Button Garden arrangements. First Mover for a checked One Room copy.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 01:52 PST.
"""
import base64
import math
import operator

from author_merry_dancers import abs_, add, mul, sub
import garden_interface as art
import garden_palette as p
from garden_continuity import law_file, load, store
from garden_invite import saved
from home_exhibition_trial import all_of, eq, identity, law, put, value
from law_transfers import cell

AGENT = "Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 01:52 PST"
RECORD = "garden-palettes.json"
PREFIX = "palette-pixelatelier-"
PANEL = "@"+PREFIX+"set."
STYLE = PANEL+"arrangement"


def stone(x, y, *, symbolic=False):
    plus, minus, times = (add, sub, mul) if symbolic else (operator.add, operator.sub, operator.mul)
    u, v = minus(x, .5), minus(y, .5)
    return minus(plus(times(u, u), times(v, v)), .23)


def nib(x, y, *, symbolic=False):
    plus, minus, times, mag = (add, sub, mul, abs_) if symbolic else (
        operator.add, operator.sub, operator.mul, abs)
    # A broad ink shoulder, with a point aimed down towards the canvas.
    dx = mag(minus(x, .5))
    side = minus(dx, .455)
    end = minus(plus(y, times(.68, dx)), .98)
    edge = times(.5, plus(plus(side, end), mag(minus(side, end))))
    top = minus(.04, y)
    return times(.5, plus(plus(edge, top), mag(minus(edge, top))))


def dial_plate():
    """A non-pickable instrument behind the two rings. Vacant bearings stay legible."""
    raw = bytearray()
    for j in range(656):
        for i in range(312):
            x, y = (i+.5)/2-78, (j+.5)/2-78
            lower = y > 85.5
            y -= 171 if lower else 0
            r = math.hypot(x, y)
            angle = math.atan2(x, -y)
            count = 7 if lower else 6
            tick = abs(math.remainder(angle, 2*math.pi/(count*6)))*r
            star = min(abs(x)+.24*abs(y), abs(y)+.24*abs(x))
            gold = (247, 202, 119, 255)
            ink = (33, 39, 55, 245)
            color = (0, 0, 0, 0)
            if r < 63:
                color = ink
                if min(abs(r-54), abs(r-61), abs(r-29), abs(r-7)) < .56:
                    color = gold
                if 44 < r < 50 and tick < .48:
                    color = gold
                if star < 5 or abs(abs(x)-abs(y)) < 1 and r < 13:
                    color = gold
                if r < 2.6:
                    color = ink
            raw.extend(color)
    return dict(width=312, height=656, pixelsB64=base64.b64encode(raw).decode())


def pigment_plate(w, h, field):
    """Keep the pigment true across the broad face. The nib slit is engraved."""
    plate = art.enamel(w, h, (1., 1., 1.), field)
    raw = bytearray(base64.b64decode(plate["pixelsB64"]))
    for j in range(h):
        for i in range(w):
            k = 4*(j*w+i)
            if not raw[k+3]:
                continue
            dx, y = abs((i+.5)/w-.5), (j+.5)/h
            if field is nib:
                eye = math.hypot(dx, .74*(y-.55))
                if eye < .055 or dx < .012 and y > .55 or .115 < y < .15:
                    raw[k:k+3] = bytes([45]*3)
                elif eye < .073 or .15 <= y < .20:
                    raw[k:k+3] = bytes([248]*3)
            elif math.hypot(dx, y-.5) < .405:
                shade = 255 if y < .63 else round(255-260*(y-.63))
                raw[k:k+3] = bytes([shade]*3)
    return dict(plate, pixelsB64=base64.b64encode(raw).decode())


def bearings(i):
    # Six upper and seven lower bearings leave the optional thirteenth seat.
    ring = int(i >= 6)
    angle = 2*math.pi*(i-6*ring)/(6+ring)
    return round(75+54*math.sin(angle)), round(340+171*ring-54*math.cos(angle)), 42, 42


def strip(i):
    return 196+66*i, 5, 62, 46


def position(axis, n):
    return dict(kind=0, path=axis, operand=dict(t="float", v=float(n)))


def applied(root):
    return (root/RECORD).is_file()


def give(root):
    zone = saved(root, "zones", p.PIXEL)
    doc = load(zone)
    objects = doc["world"]["objects"]
    by_id = {o["objectID"]: o for o in objects}
    layout = load(root/"palette.json")["layouts"][p.PIXEL]
    order = layout["order"]
    optional = layout["optional"]
    if len(order) != 13 or order != load(root/art.RECORD)["leaves"]:
        raise ValueError("Review changed pigment order before placing the dials")
    props = by_id[PREFIX+"set"]["authoredProperties"]
    if "arrangement" in props:
        raise ValueError("Palette already has an arrangement")
    props["arrangement"] = value("Leaves")
    updates = {}

    def slot_law(op, index, key):
        rec = load(root/law_file(f"{PREFIX}{op}-{index}"))
        body = rec["law"]
        expected = all_of(identity(key), eq(PANEL+"armed", op == "write"))
        if (rec["triggers"] != ["object-clicked"] or body["targets"] != [key] or
                body["conditionModel"] != expected or not body["enabled"] or
                body["scope"] != 0 or body["activation"] != 0 or body["authority"] != 0 or
                body["authors"] != [p.AUTHOR]):
            raise ValueError("Review changed pigment jurisdiction for "+key)
        return rec

    def declare(name, key, condition, actions, click=False, *, event=None):
        name = "garden-layout-"+name
        path = root/law_file(name)
        if path.exists() or path in updates or name in doc["lawRefs"]:
            raise ValueError("Layout Law already present "+name)
        rec = law(name, key, all_of(identity(key), condition), actions,
                  event="object-clicked" if click else event)
        rec.update(injected_by=AGENT)
        rec["law"].update(scope=0 if click or event else 1, activation=0 if click or event else 1)
        updates[path] = rec
        doc["lawRefs"].append(name)

    def control(key, rect, field, tint, label=""):
        if key in by_id:
            raise ValueError("Layout control already present "+key)
        obj = p.object_2d(key, *rect, "", label, tint, z=58, properties={
            "authoring.person": value(p.AUTHOR), "authoring.firstMover": value(AGENT)})
        obj.update(authors=[p.AUTHOR], injected_by=AGENT)
        objects.append(obj)
        by_id[key] = obj
        w, h = rect[2:]
        plate = art.enamel(2*w, 2*h, tint, field) if label else pigment_plate(2*w, 2*h, field)
        return art.dress(doc, key, field, plate, [1., 1., 1.] if label else tint)

    def place(name, key, when, x, y=None):
        moves = [position("x2D", x)]
        tests = [p.compare("x2D", 1, x)]
        if y is not None:
            moves.append(position("y2D", y))
            tests.append(p.compare("y2D", 1, y))
        declare(name, key, all_of(when, dict(kind=4, children=tests)), moves)

    def other(style):
        return dict(kind=5, children=[eq(STYLE, style)])

    views = {"Orbit": (bearings, stone), "Nibs": (strip, nib)}
    for index, style in enumerate(("Leaves", *views)):
        key = "garden-choose-"+style.lower()
        control(key, (692+116*index, 62, 106, 38), art.cartouche,
                [(.08,.34,.27), (.20,.23,.47), (.46,.18,.19)][index], style)
        declare("choose-"+style.lower(), key, other(style), [put(STYLE, style)], True)
    place("stem-on", "herbarium-stem", eq(STYLE, "Leaves"), 90)
    place("stem-off", "herbarium-stem", other("Leaves"), -400)

    dial = "garden-orbit-guide"
    if dial in by_id or any(m["name"] == dial for m in doc["materials"]):
        raise ValueError("Occupied compass identity")
    guide = p.object_2d(dial, -400, 283, 156, 328, dial, z=57, properties={
        "pickPriority": dict(t="double", v=-1.), "border.visible": value(False)})
    guide.update(authors=[p.AUTHOR], injected_by=AGENT)
    objects.append(guide)
    doc["materials"].append(dict(p.material(dial), authors=[p.AUTHOR], injected_by=AGENT,
                                 faceTextures=[dial_plate()]))
    place("guide-on", dial, eq(STYLE, "Orbit"), 18)
    place("guide-off", dial, other("Orbit"), -400)

    variants = p.insertion_layouts(order, optional, p.BAYS[p.PIXEL], columns=2, rows=7)
    for i, key in enumerate(order):
        # Preserve the original Flow / Fixed ranks, including Fixed's vacant seat.
        place(f"park-{i}", key, other("Leaves"), -400)
        for mode, members in variants.items():
            if key not in members:
                continue
            file = root/law_file(f"{PREFIX}{i}-{mode}-place")
            rec = load(file)
            if rec["law"]["targets"] != [key]:
                raise ValueError("Unexpected placement target "+key)
            rec["law"]["conditionModel"] = all_of(eq(STYLE, "Leaves"), rec["law"]["conditionModel"])
            rec["arranged_by"] = AGENT
            updates[file] = rec

        swatch = by_id[key]["authoredProperties"]["swatchColor"]
        rgb = [swatch[c] for c in "xyz"]
        file = root/law_file(PREFIX+"write-"+str(i))
        rec = slot_law("write", i, key)
        actions = rec["law"]["actionModel"]["children"]
        sample = PANEL+"sample"
        if actions[:2] != [
                cell("swatchColor", sample, "copy"),
                cell("@material.garden-inlay-"+key+".baseColor", sample, "copy")]:
            raise ValueError("Review changed Set slot actions for "+key)
        use = slot_law("use", i, key)["law"]
        aliases = {}
        for style, (coords, field) in views.items():
            alias = "garden-"+style.lower()+"-"+str(i)
            _, y, w, h = coords(i)
            paint = control(alias, (-400, y, w, h), field, rgb)
            aliases[style] = alias
            actions.insert(2, cell("@material."+paint+".baseColor", sample, "copy"))
            visible = []
            for mode, members in variants.items():
                if key not in members:
                    continue
                rank, _ = members[key]
                seat = i if mode == "fixed" else rank
                tests = [eq(STYLE, style), eq(PANEL+"inserted", mode == "inserted"),
                         p.compare(PANEL+"shown", 4, rank)]
                if mode != "inserted":
                    tests.append(eq(PANEL+"fixed", mode == "fixed"))
                eligible = all_of(*tests)
                visible.append(eligible)
                place(alias+"-"+mode, alias, eligible, *coords(seat)[:2])
            place(alias+"-park", alias, dict(kind=5, children=[dict(kind=4, children=visible)]), -400)
        # A vec3 isn't a scalar bindTogether copy. Ask for readback, including
        # after refusal. Equal RGB proves the requested value, not who wrote it.
        event = f"garden-pigment-{i}-requested"
        check = dict(kind=10, eventType=event, publishSubject=key)
        stored = "@"+key+".swatchColor"
        matches = all_of(eq(PANEL+"armed", True),
                         *(p.compare(stored+"."+c, 0, sample+"."+c) for c in "rgb"))
        for action in actions[1:4]:
            action["bindings"]["_cell_src"]["path"] = stored
        declare(f"confirm-{i}", key, matches, actions[1:], event=event)
        rec["law"]["actionModel"]["children"] = [actions[0], check]
        rec["arranged_by"] = AGENT
        updates[file] = rec
        for style, alias in aliases.items():
            # All three views edit and read the same pigment. No duplicate palette book.
            writes = [cell(stored, sample, "copy"), check]
            for armed, suffix, commands in [(False, "use", use["actionModel"]["children"]),
                                             (True, "write", writes)]:
                declare(alias+"-"+suffix, alias, all_of(eq(STYLE, style), eq(PANEL+"armed", armed)),
                        commands, True)
    for path, rec in updates.items():
        store(path, rec)
    store(zone, doc)
    store(root/RECORD, dict(authors=[p.AUTHOR], injected_by=AGENT, slots=order))
