"""Zach's editable palettes. Author only inside an unpublished room copy.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-24 15:48 PST
"""
import colorsys
import os
import shutil
import tempfile
import fcntl
from pathlib import Path

import garden_canvas
import garden_continuity as room
from author_basic_material_color_picker import chromatic_law, material, object_2d, rgba_texture
from author_button_layout import arrange, insertion_layouts
from garden_canvas import compare, number
from home_exhibition_trial import AUTHOR, all_of, cell, eq, identity, law, put, value

AGENT = "Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-24 15:48 PST"
PIXEL, INK, SHAPE = "PixelAtelier", "BasicPixelChanger", "ShapeGarden"
BAYS = {PIXEL: (22, 282, 148, 344), INK: (26, 258, 104, 204), SHAPE: (1060, 356, 168, 236)}
NAMES = "black white slate silver crimson coral lemon amber lime emerald teal cyan cobalt indigo purple magenta".split()


def install(root, zone, layout, *, silhouettes=None):
    path, = (root/"zones"/zone).glob("zone.*")
    doc = room.load(path)
    objects = doc["world"]["objects"]
    by_id = {obj["objectID"]: obj for obj in objects}
    prefix = "palette-" + zone.lower() + "-"
    panel = prefix+"set"
    p = "@"+panel+"."
    current = {INK: "@material-color-picker.selectedColor", PIXEL: "@atelier-chip.color",
               SHAPE: "@ShapeGarden.forge.color"}[zone]

    def add(key, rect, rgb, label="", props=None, texture=None):
        paint = ""
        if label or texture:
            paint = key+"-paint"
            doc["materials"].append(dict(material(paint, texture, rgb, 64), authors=[AUTHOR], injected_by=AGENT))
        obj = object_2d(key, *rect, paint, label, rgb, z=58, properties=props)
        obj.update(authors=[AUTHOR], injected_by=AGENT)
        objects.append(obj)
        return obj

    def declare(name, target, tests, actions, level=False):
        rec = law(prefix+name, target, all_of(identity(target), *tests), actions,
                  event=None if level else "object-clicked")
        rec["injected_by"] = AGENT
        rec["law"].update(scope=1 if level else 0, activation=1 if level else 0)
        dest = root/room.law_file(rec["identifier"])
        if dest.exists():
            raise ValueError(f"Existing Law {dest}")
        room.store(dest, rec)
        doc["lawRefs"].append(rec["identifier"])

    def apply(source):
        if zone == INK:
            return [cell(current, source, "copy"), *ink_outputs]
        if zone != PIXEL:
            return [cell(current, source, "copy")]
        brush = "@PixelAtelier.atelier-artwork.brush.astDefinition.pieces.0.mathNode.children."
        return [cell(brush+str(i)+".scalarForm.terms.0.c", source+"."+lane, "copy")
                for i, lane in enumerate("rgb")]

    if zone == INK:
        keys = ["swatch-"+n for n in NAMES]
        # The original swatch can fire on press, before our click. Restore
        # the sampled selection to every existing paint and preview destination.
        actions = room.load(root/room.law_file("law-material-color-picker-apply"))["law"]["actionModel"]["children"]
        ink_outputs = [a for a in actions if a.get("bindings") == {"c": current}]
        if len(ink_outputs) != 4:
            raise ValueError("Review Ink Studio output bindings")
    elif zone == PIXEL:
        keys = [f"atelier-ink-{i}" for i in range(12)]
        for i in range(12):
            doc["lawRefs"].remove(f"atelier-ink-pick-{i}")
    else:
        keys = [prefix+str(i) for i in range(8)]
        for i, key in enumerate(keys):
            add(key, (0, 0, 1, 1), colorsys.hsv_to_rgb(i/8, .72, .95))

    original = set(keys)
    config = dict(columns=2, rows=len(keys)//2)
    config.update(layout)
    keys = config.pop("order", keys)
    if not isinstance(keys, list) or not original.issubset(keys):
        raise ValueError("Order must retain every existing slot")
    visible = config.pop("visible", len(keys))
    colors = config.pop("colors", {})
    if type(visible) is not int or not 1 <= visible <= len(keys) or set(colors)-set(keys):
        raise ValueError("Invalid palette count or unknown swatch")
    optional = config.pop("optional", None)
    variants = None
    if optional is not None:
        if zone != PIXEL or optional in original or config.get("mode", "flow") != "flow":
            raise ValueError("Live insertion needs an extra Pixel Atelier slot in a flow grid")
        variants = insertion_layouts(keys, optional, BAYS[zone], **config)
        visible = min(visible, len(keys)-1)
    positions = arrange(keys, BAYS[zone], **config)
    for key in (k for k in keys if k not in original):
        if not key.startswith(prefix+"extra-") or not key[len(prefix+"extra-"):].isalnum() or key not in colors or key in by_id:
            raise ValueError("Give each new slot a unique palette-<zone>-extra-<name> and color")
        by_id[key] = add(key, (0, 0, 1, 1), (1., 1., 1.))
    x, y, w, _ = BAYS[zone]
    cx, cy = (712, 670) if zone == INK else (x, y-44)
    props = dict(shown=number(visible), armed=value(False), sample=value((1., 0., 0.)),
                 hue=number(0), saturation=number(1), value=number(1), selectedColor=value((1., 0., 0.)))
    if zone == SHAPE:
        props["expanded"] = value(False)
    if variants:
        props.update(inserted=value(False), fixed=value(False))
    teal = (.08, .38, .42)
    add(panel, (cx, cy, 86, 30), teal, "Set slot", props)
    if variants:
        for field, top, labels in (("inserted", 30, ("Remove", "Insert")),
                                   ("fixed", 678, ("Flow", "Fixed"))):
            for state, label in enumerate(labels):
                name = label.lower()
                button = prefix+name
                add(button, (x+76*state, top, 70, 30), teal, label)
                declare(name, button, [eq(p+field, not bool(state))],
                        [put(p+field, bool(state)), put(p+"armed", False), put(p+"displayName", "Set slot")])
        declare("limit", panel, [eq("inserted", False), compare("shown", 4, len(keys)-1)],
                [dict(kind=0, path="shown", operand=number(len(keys)-1))], True)
    # Pixel Atelier represents its eraser with an out-of-gamut brush.
    arm = [compare(current+".r", 3, 1)] if zone == PIXEL else []
    declare("arm", panel, arm, [cell("sample", current, "copy"), put("armed", True),
                                put("displayName", "Pick slot")])
    cancel = prefix+"cancel"
    cancel_x, cancel_y = {PIXEL: (22, 638), SHAPE: (1060, 602), INK: (870, 670)}[zone]
    add(cancel, (-400, cancel_y, 146, 30), (.48, .18, .22), "Cancel change")
    declare("cancel", cancel, [], [put(p+"armed", False), put(p+"displayName", "Set slot")])
    for state, left in ((True, cancel_x), (False, -400)):
        declare("cancel-"+str(state), cancel, [eq(p+"armed", state), compare("x2D", 1, left)],
                [dict(kind=0, path="x2D", operand=dict(t="float", v=left))], True)
    for sign, step, bound, offset in (("less", -1, compare(p+"shown", 4, 1), 90),
                                      ("more", 1, compare(p+"shown", 2, len(keys)), 120)):
        key = prefix+sign
        add(key, (cx+offset, cy, 26, 30), teal, "-" if step < 0 else "+")
        if variants and step > 0:
            bound = all_of(bound, dict(kind=4, children=[eq(p+"inserted", True), compare(p+"shown", 2, len(keys)-1)]))
        declare(sign, key, [bound], [dict(kind=1, path=p+"shown", operand=number(step))])

    if zone != INK:
        for name, field, rect, sample in (
                ("hues", True, (x, cy-166, w, 126), lambda u, v: colorsys.hsv_to_rgb(u, 1-v, 1)),
                ("light", False, (x, cy-34, w, 24), lambda u, v: (u, u, u))):
            key = prefix+name
            add(key, rect, (1., 1., 1.), texture=rgba_texture(64, sample))
            actions = chromatic_law(key, key, key, field)["law"]["actionModel"]["children"][:-2]
            for action in actions:
                action["path"] = action["path"].replace("@material-color-picker.", p)
                action["bindings"] = {k: v.replace("@material-color-picker.", p)
                                      for k, v in action["bindings"].items()}
            declare(name, key, [], actions+apply(p+"selectedColor"))

    def move(left):
        return dict(kind=0, path="x2D", operand=dict(t="float", v=left))

    if zone == SHAPE:
        # Keep the full sculpture viewport available. Switches trade places.
        for opened, label in ((True, "Show palette"), (False, "Hide palette")):
            key = prefix+("open" if opened else "close")
            add(key, (x if opened else -400, 100, w, 36), teal, label)
            declare(label.split()[0].lower(), key, [], [put(p+"expanded", opened), put(p+"armed", False),
                                                        put(p+"displayName", "Set slot")])
        for obj in objects:
            key = obj["objectID"]
            if not key.startswith(prefix) or key in keys or key == cancel:
                continue
            left = x if key == prefix+"close" else obj["x2D"]
            for opened in (True, False):
                location = left if opened != (key == prefix+"open") else -400
                if not opened:
                    obj["x2D"] = location
                declare(key+"-"+str(opened), key, [eq(p+"expanded", opened), compare("x2D", 1, location)],
                        [move(location)], True)

    for i, (key, rect) in enumerate(positions.items()):
        obj = by_id.get(key) or next(o for o in objects if o["objectID"] == key)
        left, top, width, height = rect
        rank = i
        if variants:
            rank, (left, top, width, height) = variants["flow"].get(key, (len(keys), rect))
        obj.update(x2D=left if rank < visible and zone != SHAPE else -400, y2D=top, materialId="", zOrder2D=58)
        obj["shapeParams"][-2:] = [width, height]
        if "shape" in obj:
            obj["shape"]["params"].update(width2D=width, height2D=height)
        props = obj["authoredProperties"]
        props.pop("displayName", None)
        if key in colors:
            raw = colors[key]
            if not isinstance(raw, str) or len(raw) != 6 or len(bytes.fromhex(raw)) != 3:
                raise ValueError("Use RRGGBB")
            props["swatchColor"] = value(tuple(c/255 for c in bytes.fromhex(raw)))
        rgb = props.setdefault("swatchColor", value(tuple(obj["faceColors"][0])))
        obj["faceColors"] = [[rgb[k] for k in "xyz"] for _ in range(6)]
        # A face write uses material.<key>. Register it before Laws bind,
        # including newly added buttons with no inherited paint.
        paint = prefix+"paint-"+str(i)
        if not any(m["name"] == key for m in doc["materials"]):
            paint = key
        obj["materialId"] = paint
        painted = dict(material(paint, color=obj["faceColors"][0]), authors=[AUTHOR], injected_by=AGENT)
        # Texture-backed silhouettes keep their alpha and detail on Set slot.
        # The ordinary face fill would erase them. Only opted-in slots use tint.
        if silhouettes:
            region, plate = silhouettes(key, left, top, width, height)
            props["interaction.region"] = region
            props["border.visible"] = value(False)
            painted["faceTextures"] = [plate]
            recolor = [cell("@material."+paint+".baseColor", p+"sample", "copy")]
        else:
            recolor = [cell("color", p+"sample", "copy"),
                       put("@material."+key+".baseColor", (1., 1., 1.))]
        doc["materials"].append(painted)
        if variants:
            for mode, members in variants.items():
                tests = [eq(p+"inserted", mode == "inserted")]
                if mode != "inserted":
                    tests.append(eq(p+"fixed", mode == "fixed"))
                if key not in members:
                    declare(f"{i}-{mode}-absent", key, tests+[compare("x2D", 1, -400)], [move(-400)], True)
                    continue
                order, (xx, yy, _, _) = members[key]
                displaced = dict(kind=4, children=[compare("x2D", 1, xx), compare("y2D", 1, yy)])
                declare(f"{i}-{mode}-place", key, tests+[compare(p+"shown", 4, order), displaced],
                        [move(xx), dict(kind=0, path="y2D", operand=dict(t="float", v=yy))], True)
                declare(f"{i}-{mode}-hide", key, tests+[compare(p+"shown", 3, order), compare("x2D", 1, -400)],
                        [move(-400)], True)
        else:
            available = compare(p+"shown", 4, i)
            if zone == SHAPE:
                available = all_of(available, eq(p+"expanded", True))
            for show, location in ((True, left), (False, -400)):
                test = available if show else dict(kind=5, children=[available])
                declare(f"{i}-{show}", key, [test, compare("x2D", 1, location)], [move(location)], True)
        if zone != INK or key not in original:
            declare(f"use-{i}", key, [eq(p+"armed", False)], apply("@"+key+".swatchColor"))
        declare(f"write-{i}", key, [eq(p+"armed", True)],
                [cell("swatchColor", p+"sample", "copy"), *recolor,
                 *apply(p+"sample"), put(p+"armed", False), put(p+"displayName", "Set slot")])
    room.store(path, doc)
    return path.relative_to(root)


def give(root, layouts, *, silhouettes=None):
    if set(layouts)-set(BAYS):
        raise ValueError("Unknown palette Zone")
    original = room.inventory(root)
    changed = {install(root, z, layouts.get(z, {}), silhouettes=(silhouettes or {}).get(z)) for z in BAYS}
    after = room.inventory(root)
    if any(after.get(path) != digest for path, digest in original.items() if path not in changed):
        raise ValueError("Unexpected change outside palette Zones")
    room.store(root/"palette.json", dict(layouts=layouts, authors=[AUTHOR], injected_by=AGENT))


def prepare(source, destination, layouts, *, silhouettes=None):
    with (source.parent/".lock").open("rb") as lock, tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
        before = room.inventory(source)
        clone = Path(temp).resolve()/"copy"
        shutil.copytree(source, clone, symlinks=True)
        if before != room.inventory(clone) or before != room.inventory(source):
            raise ValueError("Room changed during copy")
        if not garden_canvas.applied(clone):
            # Only the unpublished clone changes. The source keeps its undo stack.
            garden_canvas.install(clone)
            garden_canvas.check(source, clone)
            print(f"Undo and redo migrated for sized paintings. Original history stays in {source}.")
        give(clone, layouts, silhouettes=silhouettes)
        if destination.exists():
            raise ValueError("Destination already exists")
        os.rename(clone, destination)
