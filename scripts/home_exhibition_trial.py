"""First Mover fixture for Zach's one-work Home. Runs only on disposable swatch output.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-12 19:50 PST
"""
from pathlib import Path
import re
import shutil
import uuid

from author_basic_material_color_picker import material, object_2d
from home_swatch_trial import AUTHOR, INJECTOR, cell, identity, law, relation, tool_document, value, write, zone


def put(path, v):
    return dict(kind=0, path=path, operand=value(v))


def eq(path, v):
    return dict(kind=0, path=path, op=0, operand=value(v))


def all_of(*conditions):
    return dict(kind=3, children=list(conditions))


def button(doc, handle, label, x, y, width, rgb, **props):
    paint = handle + "-paint"
    props.update({"authoring.person": AUTHOR, "authoring.firstMover": INJECTOR})
    obj = object_2d(handle, x, y, width, 44, paint, label, color=rgb, z=46,
                    properties={k: value(v) for k, v in props.items()})
    for item, items in [(obj, doc["world"]["objects"]), (material(paint, color=rgb), doc["materials"])]:
        item.update(authors=[AUTHOR], injected_by=INJECTOR)
        items.append(item)


def add_law(root, doc, name, subject, condition, actions, *, clicked=False):
    declaration = law(name, subject, all_of(identity(subject), condition), actions,
                      event="object-clicked" if clicked else None)
    if clicked:
        declaration["law"]["scope"] = 0
    write(root, "law", name, declaration)
    doc["lawRefs"].append(name)


def exhibit(source: Path, root: Path):
    # Stage a fresh sibling, retaining the first run byte-for-byte. Never
    # append controls to an inhabited Garden or shadow a preferred sibling.
    if not (source / ".home-swatch-trial").is_file() or root.exists():
        raise ValueError("Expected an isolated swatch run and an unused trial directory")
    original = (source / "first-solid-id.txt").read_text()
    garden = tool_document(source / "zones/ShapeGarden")
    if garden["identifier"] != "ShapeGarden" or not re.fullmatch(r"object-[0-9]+", original):
        raise ValueError("Expected the witnessed Garden birth")
    rows = garden["world"]["objects"]
    matches = [o for o in rows if o["objectID"] == original]
    if (len(matches) != 1 or not matches[0].get("field", {}).get("expr")
            or matches[0].get("authoredProperties", {}).get("shapeGardenGenerated") != value(True)):
        raise ValueError("Refuse missing, ambiguous or unrecognized Garden work")
    if ("gallery.selection" in matches[0]["authoredProperties"] or
            any(o["objectID"] in {"gallery-edit", "gallery-back"} for o in rows)):
        raise ValueError("Refuse a second installation")
    # A generated object number can recur in another save. This local
    # correlation marker distinguishes that case. It grants no authority.
    selection = str(uuid.uuid4())
    matches[0]["authoredProperties"]["gallery.selection"] = value(selection)
    root.mkdir()
    for name in ("laws", "materials", "persons"):
        if (source / name).is_dir():
            shutil.copytree(source / name, root / name)
    for name in ("data-home.json", ".home-swatch-trial"):
        if (source / name).is_file():
            shutil.copyfile(source / name, root / name)
    for name in ("home-palette", "BasicPixelChanger"):
        shutil.copytree(source / "zones" / name, root / "zones" / name)

    teal = (0.09, 0.31, 0.36)
    navy = (0.095, 0.13, 0.21)
    gold = (0.60, 0.32, 0.09)
    home = zone("SwatchHouse", [], [], [
        relation("gallery-open", "ShapeGarden", "opens-workshop"),
        relation("gallery-form", "ShapeGarden", "displays-from")])
    home.update(being="home", primary=False, name="The Garden Room")
    button(home, "gallery-open", "Open original", 398, 592, 230, teal,
           original=original, selection=selection, listed=True, editing=False, returning=False)
    button(home, "gallery-remove", "Remove from Home", 652, 592, 230, navy)
    button(home, "gallery-label", "GARDEN ROOM    /    " + original, 403, 66, 474, navy)
    # This separate local field has no source geometry baked into the seed.
    # A constant positive field has no zero surface. The original never joins
    # Home's owned Objects. Keep its placement, Material and custody in Garden.
    home["world"]["objects"].append(dict(
        objectID="gallery-form", shapeKind=0, authors=[AUTHOR], injected_by=INJECTOR,
        authoredProperties={"authoring.person": value(AUTHOR), "authoring.firstMover": value(INJECTOR)}))
    work = "@ShapeGarden." + original + "."
    link = "@SwatchHouse.gallery-open."
    present = all_of(eq(link + "listed", True), eq(link + "original", original),
                     eq(link + "selection", selection), eq(work + "gallery.selection", selection),
                     eq(work + "shapeGardenGenerated", True),
                     dict(kind=0, path=work + "field.expr", op=1, operand=value("")))
    display = all_of(present, dict(kind=2, relationType="displays-from", otherId="ShapeGarden"))
    # Refresh only on a difference. Consecutive edits can occur on adjacent
    # ticks, so a rising edge alone would leave the second edit invisible.
    paths = ("field.expr", "field.extent", "rotation", "color")
    same = all_of(*(dict(kind=0, path=key, op=0, operandPath=work + key) for key in paths))
    refresh = law("gallery-project", "gallery-form",
                  all_of(identity("gallery-form"), display, dict(kind=5, children=[same])),
                  [cell(key, work + key, "copy") for key in paths]
                  + [put("position", (0, 1, 0)), put(link + "displayName", "Open original"),
                     put("@SwatchHouse.gallery-label.displayName", "GARDEN ROOM    /    " + original)])
    refresh["law"]["activation"] = 1
    write(root, "law", "gallery-project", refresh)
    home["lawRefs"].append("gallery-project")
    add_law(root, home, "gallery-clear", "gallery-form", dict(kind=5, children=[display]),
            [put("field.expr", "1"), put(link + "editing", False),
             put("@SwatchHouse.gallery-open.displayName", "Unavailable"),
             put("@SwatchHouse.gallery-label.displayName", "GARDEN ROOM    /    No work on display")])
    add_law(root, home, "gallery-visit", "gallery-open",
            all_of(present, dict(kind=2, relationType="opens-workshop", otherId="ShapeGarden")),
            [put("editing", True), put("returning", False), dict(kind=10, eventType="presentation-requested",
                                         publishObject="ShapeGarden")], clicked=True)
    add_law(root, home, "gallery-withdraw", "gallery-remove", eq(link + "listed", True),
            [put(link + "listed", False), put("displayName", "Removed")], clicked=True)
    # Garden's continuous sidebar Law still runs during the button click.
    # Release the pair on arrival, once its last writer has actually stopped.
    # Preserve direct outputs and any replacement binding from another tool.
    release = law("gallery-release-panel", "SwatchHouse",
                  all_of(identity("SwatchHouse"), eq(link + "returning", True),
                         eq("@screen-channel.output.colorPath", "@ShapeGarden.forge.panel"),
                         eq("@screen-channel.output.opacityPath", "@ShapeGarden.forge.opacity")),
                  [dict(kind=14, path="@screen-channel", propertyName="output." + key)
                   for key in ("colorPath", "opacityPath")] + [put(link + "returning", False)],
                  event="zone-entered")
    release["law"]["scope"] = 0
    write(root, "law", "gallery-release-panel", release)
    home["lawRefs"].append("gallery-release-panel")
    # Consume a superseded return too. The event agenda runs before the
    # continuous sweep. A later arrival cannot retry stale cleanup.
    add_law(root, home, "gallery-finish-return", "gallery-open", eq("returning", True),
            [put("returning", False)])
    write(root, "home", "SwatchHouse", home)

    button(garden, "gallery-edit", "Repaint original", 490, 24, 200, gold)
    button(garden, "gallery-back", "Save & return Home", 706, 24, 218, teal)
    garden["formationRelations"].append(relation("gallery-back", "SwatchHouse", "returns-to"))
    garden["formationRelations"].append(relation("gallery-edit", original, "edits-original"))
    add_law(root, garden, "gallery-repaint", "gallery-edit",
            all_of(present, eq(link + "editing", True), dict(kind=2, relationType="edits-original",
                                                             otherId=original)),
            [cell(work + "color", "@ShapeGarden.forge.color", "copy")], clicked=True)
    add_law(root, garden, "gallery-return", "gallery-back",
            dict(kind=2, relationType="returns-to", otherId="SwatchHouse"),
            [put(link + "editing", False), put(link + "returning", True),
             dict(kind=10, eventType="save-and-return-requested", publishObject="SwatchHouse")], clicked=True)
    write(root, "zone", "ShapeGarden", garden)
