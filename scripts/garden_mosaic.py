"""Zach's fourth arrangement, edited inside the continuing Pixel Atelier.
First Mover for One Room's unpublished copy only.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 02:28 PST.
"""
import base64
import math

import garden_continuity as room
import garden_interface as art
import garden_layouts as layouts
import garden_palette as p
from garden_canvas import compare, either, mapped, number, var
from garden_invite import saved
from garden_layouts import STYLE, PREFIX, PANEL, position
from home_exhibition_trial import all_of, eq, identity, law, put, value
from law_transfers import bind_together, cell

AGENT = "Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 02:28 PST"
RECORD = "garden-mosaic.json"
CHOOSE = "garden-choose-mosaic"
STATE = "@"+CHOOSE+"."
REQUEST = "mosaic-placement-requested"
TIP = "garden-mosaic-tip"
HALO = "garden-mosaic-halo"
PROMPT = "Choose a stone, then an empty ring"
# A staggered trail with eight gaps. Identities, including hidden pigments, retain seats.
START = (0, 1, 2, 4, 6, 8, 9, 11, 13, 15, 17, 18, 20)


def seat(i):
    return 24 + 51*(i % 3), 282 + 50*(i // 3)


def socket(*, highlight=False):
    raw = bytearray()
    for j in range(84):
        for i in range(84):
            x, y = (i-41.5)/2, (j-41.5)/2
            r = math.hypot(x, y)
            rgba = (0, 0, 0, 0)
            if r <= 21*math.sqrt(.92):
                rgba = (38, 32, 43, 168)
                if 18.5 < r < 19.7 or abs(x)+abs(y) < 4:
                    rgba = (255, 215, 139, 255)
            if highlight:
                rgba = (0, 0, 0, 0)
                if 16.75 <= r <= 21:
                    rgba = (255, 218, 112, 255) if 17.8 <= r < 20.3 else (66, 32, 15, 255)
            raw.extend(rgba)
    return dict(width=84, height=84, pixelsB64=base64.b64encode(raw).decode())


def applied(root):
    return (root/RECORD).is_file()


def give(root):
    zone = saved(root, "zones", p.PIXEL)
    doc = room.load(zone)
    objects = doc["world"]["objects"]
    by_id = {obj["objectID"]: obj for obj in objects}
    slots = room.load(root/layouts.RECORD)["slots"]
    layout = room.load(root/"palette.json")["layouts"][p.PIXEL]
    if len(slots) != len(START) or layout["order"] != slots:
        raise ValueError("Review the changed pigment roster")
    roster = ["garden-orbit-"+str(i) for i in range(len(slots))]
    variants = p.insertion_layouts(slots, layout["optional"], p.BAYS[p.PIXEL], columns=2, rows=7)
    changes = {}
    active = eq(STYLE, "Mosaic")
    editing = all_of(active, eq(STATE+"editing", True))
    painting = all_of(active, eq(STATE+"editing", False))

    def control(key, rect, label, rgb, props=None, ring=False):
        if key in by_id:
            raise ValueError("Occupied mosaic identifier "+key)
        obj = p.object_2d(key, *rect, "", label, rgb, z=56 if ring else 58,
                          properties={"authoring.person": value(p.AUTHOR),
                                      "authoring.firstMover": value(AGENT), **(props or {})})
        obj.update(authors=[p.AUTHOR], injected_by=AGENT)
        objects.append(obj)
        by_id[key] = obj
        if ring:
            art.dress(doc, key, layouts.stone, socket(), [1., 1., 1.])
        else:
            art.inlay(doc, key, art.cartouche)

    def declare(name, key, condition, actions, event="object-clicked"):
        name = "mosaic-"+name
        path = root/room.law_file(name)
        if path.exists() or path in changes or name in doc["lawRefs"]:
            raise ValueError("Occupied mosaic Law "+name)
        rec = law(name, key, all_of(identity(key), condition), actions, event=event)
        rec.update(injected_by=AGENT)
        rec["law"].update(scope=0 if event else 1, activation=0 if event else 1)
        changes[path] = rec
        doc["lawRefs"].append(name)

    def toggle(key, when, x):
        for present, at in ((True, x), (False, -400)):
            test = when if present else dict(kind=5, children=[when])
            declare(key+("-show" if present else "-hide"), key, all_of(test, compare("x2D", 1, at)),
                    [position("x2D", at)], None)

    control(CHOOSE, (1075, 62, 134, 38), "Mosaic", (.31, .18, .39), {
        "editing": value(False), "moving": value(""), "empty": value(""),
        "targetX": number(-400), "targetY": number(-400), "prompt": value(PROMPT)})
    declare("choose", CHOOSE, dict(kind=5, children=[active]), [put(STYLE, "Mosaic")])
    control(TIP, (-400, 321, 338, 38), PROMPT, (.18, .15, .23),
            {"pickPriority": number(-1), "label.size2D": number(12)})
    toggle(TIP, editing, 692)
    clear = [put(STATE+"moving", ""), put("@"+TIP+".displayName", PROMPT)]
    for label, when in (("Arrange", painting), ("Done", editing)):
        key = "garden-mosaic-"+label.lower()
        control(key, (-400, 678, 148, 30), label, (.26, .16, .34))
        toggle(key, when, 22)
        declare(label.lower(), key, when, [*clear, put(STATE+"editing", label == "Arrange")])
    declare("exit", CHOOSE, all_of(dict(kind=5, children=[active]), eq("editing", True)),
            [*clear, put("editing", False)], None)
    for name, x in (("flow", 22), ("fixed", 98)):
        toggle(PREFIX+name, dict(kind=5, children=[active]), x)

    # The focus ring follows the selected pigment and never intercepts the pointer.
    if HALO in by_id or any(m["name"] == HALO for m in doc["materials"]):
        raise ValueError("Occupied focus ring identifier")
    halo = p.object_2d(HALO, -400, 0, 42, 42, HALO, z=59, properties={
        "pickPriority": number(-1), "border.visible": value(False),
        "focusX": number(-400), "focusY": number(-400)})
    halo.update(authors=[p.AUTHOR], injected_by=AGENT)
    objects.append(halo)
    doc["materials"].append(dict(p.material(HALO), faceTextures=[socket(highlight=True)],
                                 authors=[p.AUTHOR], injected_by=AGENT))
    moving = all_of(editing, dict(kind=5, children=[eq(STATE+"moving", "")]))
    def follow(name, key, when, prefix):
        declare(name, key, all_of(when, either(compare("x2D", 1, prefix+"X"),
                                              compare("y2D", 1, prefix+"Y"))),
                [mapped(axis+"2D", var("coord"), coord=prefix+axis.upper()) for axis in "xy"], None)
    follow("highlight", HALO, moving, "focus")
    declare("unhighlight", HALO, all_of(dict(kind=5, children=[moving]), compare("x2D", 1, -400)),
            [position("x2D", -400)], None)

    # A socket is lower than its pigment. Check occupancy independently too,
    # so a missing or refused pick region cannot evict an existing resident.
    for n in range(21):
        x, y = seat(n)
        key = "garden-socket-"+str(n)
        control(key, (-400, y, 42, 42), "", (1., 1., 1.),
                {"seatX": number(x), "seatY": number(y)}, ring=True)
        toggle(key, editing, x)
        request = bind_together(cell(STATE+"targetX", "seatX", "copy"),
                                cell(STATE+"targetY", "seatY", "copy"),
                                then=[dict(kind=10, eventType=REQUEST, publishSubject=CHOOSE)])
        declare("request-"+str(n), key, moving, [request])

    # Recheck immediately at publication. An old or repeated request cannot
    # take a seat that is occupied now, even by a hidden stone.
    free = [either(compare("@"+stone+".seatX", 1, "targetX"),
                   compare("@"+stone+".seatY", 1, "targetY")) for stone in roster]
    valid = either(*(all_of(compare("targetX", 0, x), compare("targetY", 0, y))
                     for x, y in map(seat, range(21))))

    for i, key in enumerate(roster):
        props = by_id[key]["authoredProperties"]
        x, y = seat(START[i])
        attrs = dict(seatX=number(x), seatY=number(y), moveKey=value(key),
                     notice=value(f"Stone {i+1}  /  Pick an empty ring"))
        if props.keys() & attrs.keys():
            raise ValueError("Existing seat data on "+key)
        props.update(attrs)
        # Keep the original Orbit gates and tint/brush actions. Only extend
        # the display alternatives, and suppress the old parking rule in Mosaic.
        for suffix in ("use", "write", "park"):
            path = root/room.law_file("garden-layout-"+key+"-"+suffix)
            rec = room.load(path)
            body = rec["law"]
            if body["targets"] != [key]:
                raise ValueError("Unexpected stone target "+key)
            if suffix == "park":
                body["conditionModel"] = all_of(dict(kind=5, children=[active]), body["conditionModel"])
            else:
                gates = body["conditionModel"]["children"][1]["children"]
                if gates != [eq(STYLE, "Orbit"), eq(PANEL+"armed", suffix == "write")]:
                    raise ValueError("Review stone click jurisdiction "+key)
                gates[0] = either(gates[0], painting)
            rec["mosaic_by"] = AGENT
            changes[path] = rec

        visible = either(*(all_of(eq(PANEL+"inserted", mode == "inserted"),
                                  compare(PANEL+"shown", 4, members[slots[i]][0]))
                           for mode, members in variants.items() if mode != "fixed" and slots[i] in members))
        shown = either(editing, all_of(painting, visible))
        follow(f"place-{i}", key, shown, "seat")
        declare(f"hide-{i}", key, all_of(painting, dict(kind=5, children=[visible]), compare("x2D", 1, -400)),
                [position("x2D", -400)], None)
        declare(f"pick-{i}", key, editing, [bind_together(
            cell("@"+HALO+".focusX", "seatX", "copy"), cell("@"+HALO+".focusY", "seatY", "copy"),
            cell(STATE+"moving", "moveKey", "copy"), cell("@"+TIP+".displayName", "notice", "copy"))])
        # Both saved coordinates, the selection and the prompt commit together.
        declare(f"move-{i}", CHOOSE, all_of(editing, eq("moving", key), valid, *free), [bind_together(
            cell("@"+key+".seatX", "targetX", "copy"), cell("@"+key+".seatY", "targetY", "copy"),
            cell("moving", "empty", "copy"), cell("@"+TIP+".displayName", "prompt", "copy"))], REQUEST)

    for path, record in changes.items():
        room.store(path, record)
    room.store(zone, doc)
    room.store(root/RECORD, dict(authors=[p.AUTHOR], injected_by=AGENT, roster=roster))
