"""Three independent arrangements for Zach's Mosaic. Only tend the unpublished copy.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 03:31 PST.
"""
from functools import partial

import garden_continuity as room
import garden_interface as art
import garden_mosaic as mosaic
import garden_palette as palette
from garden_canvas import compare
from garden_invite import saved
from garden_layouts import STYLE, PANEL, position
from home_exhibition_trial import all_of, eq, identity, law, value
from law_projections import switch_snapshot
from law_transfers import cell

AGENT = "Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 03:31 PST"
RECORD = "garden-mosaic-pages.json"
PAGES = ("1", "2", "3")
PAGE = mosaic.STATE+"layoutPage"


def button(page):
    return "garden-mosaic-page-"+page


def applied(root):
    return (root/RECORD).is_file()


def exchange(roster, old, new, *, axes="XY"):
    # No canvas, pigment or visibility state participates in the switch.
    fields = [(key, axis) for key in roster for axis in axes]

    def path(page, field):
        key, axis = field
        return f"@{key}.seat{page}{axis}"

    return switch_snapshot(fields, partial(path, ""), partial(path, old), partial(path, new),
                           publish=[
                               cell(PAGE, "pageNumber", "copy"),
                               cell(mosaic.STATE+"moving", mosaic.STATE+"empty", "copy"),
                               cell("@"+mosaic.TIP+".displayName", mosaic.STATE+"prompt", "copy"),
                               cell("@"+button(old)+".displayName", "@"+button(old)+".pageNumber", "copy"),
                               cell("displayName", "selectedLabel", "copy")])


def seed_positions(stones):
    occupied = set()
    allowed = {mosaic.seat(i) for i in range(21)}
    for props in stones:
        coords = tuple(props["seat"+a] for a in "XY")
        point = tuple(c["v"] for c in coords)
        if any(c["t"] != "double" for c in coords) or point not in allowed or point in occupied:
            raise ValueError("Review the saved Mosaic positions before making pages")
        occupied.add(point)
        for page in PAGES:
            for axis, coord in zip("XY", coords):
                name = "seat"+page+axis
                if name in props:
                    raise ValueError("Existing Mosaic page coordinate "+name)
                props[name] = dict(coord)


def give(root):
    zone = saved(root, "zones", palette.PIXEL)
    doc = room.load(zone)
    objects = doc["world"]["objects"]
    by_id = {obj["objectID"]: obj for obj in objects}
    roster = room.load(root/mosaic.RECORD)["roster"]
    if len(roster) != 13 or len(by_id) != len(objects):
        raise ValueError("Review Mosaic identities")
    panel = by_id[mosaic.CHOOSE]["authoredProperties"]
    if "layoutPage" in panel:
        raise ValueError("Existing Mosaic page selection")
    panel["layoutPage"] = value(PAGES[0])
    seed_positions([by_id[key]["authoredProperties"] for key in roster])
    # The page strip yields its space to Cancel change while Set slot is armed.
    available = all_of(eq(STYLE, "Mosaic"), eq(PANEL+"armed", False))
    changes = {}

    def declare(name, key, condition, action, click=False):
        name = "mosaic-page-"+name
        path = root/room.law_file(name)
        if path.exists() or path in changes or name in doc["lawRefs"]:
            raise ValueError("Occupied page Law "+name)
        rec = law(name, key, all_of(identity(key), condition), [action],
                  event="object-clicked" if click else None)
        rec.update(injected_by=AGENT)
        rec["law"].update(scope=0 if click else 1, activation=0 if click else 1)
        changes[path] = rec
        doc["lawRefs"].append(name)

    for i, page in enumerate(PAGES):
        key = button(page)
        if key in by_id:
            raise ValueError("Occupied page control "+key)
        selected = "<"+page+">"
        rgb = (.23, .14, .33)
        obj = palette.object_2d(key, -400, 638, 46, 30, "", selected if i == 0 else page, rgb,
                                z=58, properties={"authoring.person": value(palette.AUTHOR),
                                    "authoring.firstMover": value(AGENT), "pageNumber": value(page),
                                    "selectedLabel": value(selected), "label.size2D": palette.number(13)})
        obj.update(authors=[palette.AUTHOR], injected_by=AGENT)
        objects.append(obj)
        art.inlay(doc, key, partial(art.ribbon, direction=0))
        for suffix, when, x in (("show", available, 22+51*i),
                                ("hide", dict(kind=5, children=[available]), -400)):
            declare(page+"-"+suffix, key, all_of(when, compare("x2D", 1, x)), position("x2D", x))
        for old in PAGES:
            if old != page:
                declare(old+"-to-"+page, key, all_of(available, eq(PAGE, old)),
                        exchange(roster, old, page), True)
    for path, rec in changes.items():
        room.store(path, rec)
    room.store(zone, doc)
    room.store(root/RECORD, dict(authors=[palette.AUTHOR], injected_by=AGENT, pages=list(PAGES)))
