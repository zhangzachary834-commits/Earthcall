"""Zach's Button Garden in the continuing room. Apply only inside One Room's checked copy.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 00:54 PST.
"""
import base64
import operator
from functools import partial

from author_home_neighbors import _pointer_in_rect
from author_merry_dancers import abs_, add, mul, piecewise, sub, v
import garden_continuity as room
import garden_herbarium as herb
import garden_invite as invite
import garden_palette as palette
from law_transfers import cell

AGENT = "Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 00:54 PST"
RECORD = "garden-interface.json"


def ribbon(x, y, direction, *, symbolic=False):
    """Opposite folded ribbons and a central oval seal. Negative inside."""
    plus, minus, times, magnitude = (add, sub, mul, abs_) if symbolic else (
        operator.add, operator.sub, operator.mul, abs)
    dy = minus(y, .5)
    if not direction:
        dx = minus(x, .5)
        return minus(plus(times(dx, dx), times(dy, dy)), .232)
    # Shear both edges outward at the midline. The trailing notch passes clicks through.
    u = minus(1., x) if direction < 0 else x
    offset = minus(minus(u, .57), times(-.32, magnitude(dy)))
    a, b = minus(magnitude(offset), .413), minus(magnitude(dy), .47)
    return times(.5, plus(plus(a, b), magnitude(minus(a, b))))


def orbit(x, y, top, *, symbolic=False):
    """Two halves of the Observatory's history dial, facing the shared opening."""
    plus, minus, times, magnitude = (add, sub, mul, abs_) if symbolic else (
        operator.add, operator.sub, operator.mul, abs)
    dx = times(2.24, minus(x, .5))
    dy = minus(1.14, y if top else minus(1., y))
    r2 = plus(times(dx, dx), times(dy, dy))
    band = minus(magnitude(minus(r2, .685)), .539)
    rim = minus(.17, dy)
    return times(.5, plus(plus(band, rim), magnitude(minus(band, rim))))


def cartouche(x, y, *, symbolic=False):
    """Soft corners leave space for the long changing labels."""
    plus, minus, times = (add, sub, mul) if symbolic else (operator.add, operator.sub, operator.mul)
    def quartic(t):
        d = minus(t, .5)
        square = times(d, d)
        return times(square, square)
    return minus(plus(quartic(x), quartic(y)), .054)


def inlay(doc, key, field, *, stars=None):
    obj, = [b for b in doc["world"]["objects"] if b["objectID"] == key]
    w, h = obj["shapeParams"][9:11]
    texture = enamel(int(2*w), int(2*h), obj["faceColors"][0], field, stars=stars)
    dress(doc, key, field, texture, [1., 1., 1.])


def enamel(w, h, rgb, field, *, stars=None):
    """Sample the pick field, adding gilt piping and a highlight inside the edge."""
    pixels = bytearray()
    for j in range(h):
        y = (j+.5)/h
        for i in range(w):
            x = (i+.5)/w
            d = field(x, y)
            if d > 0:
                pixels.extend((0, 0, 0, 0))
                continue
            # Estimate distance in texels so the rim keeps its width around the point.
            slope = max(abs(field(x+1/w, y)-d), abs(field(x, y+1/h)-d), 1e-6)
            depth = -d/slope
            if stars is not None and (
                    abs(abs(x-.5)-.322) + .68*abs(y-stars) < .031):
                color = (255, 224, 155)
            elif depth < 2.5:
                color = (240, 200, 125)
            elif depth < 5:
                color = (24, 38, 44)
            else:
                gleam = max(0, 1-abs(y-.22)*5)
                color = tuple(min(255, round(c*(300-95*y)+20*gleam)) for c in rgb)
            pixels.extend((*color, 255))
    return dict(width=w, height=h, pixelsB64=base64.b64encode(pixels).decode())


def dress(doc, key, field, texture, tint):
    obj, = [b for b in doc["world"]["objects"] if b["objectID"] == key]
    name = "garden-inlay-"+key
    props = obj["authoredProperties"]
    if "interaction.region" in props or any(m["name"] == name for m in doc["materials"]):
        raise ValueError("Existing authored control surface "+key)
    # Keep the previous Material intact, including any existing Radiance plate.
    mat = palette.material(name, color=tint)
    mat.update(faceTextures=[texture], authors=[palette.AUTHOR], injected_by=AGENT)
    doc["materials"].append(mat)
    obj["materialId"] = name
    props["border.visible"] = palette.value(False)
    props["interaction.region"] = dict(t="scalar_field", v=dict(
        mode="AST", astDefinition=piecewise(field(v("u"), v("v"), symbolic=True))))
    return name


def follow_press(record, button, old_rect):
    """Retain the enabled, lock, down, canvas and history gates. Replace only the old box."""
    def predicates(node):
        yield node
        for child in node.get("children", []):
            yield from predicates(child)
    gates = [node for node in predicates(record["law"]["conditionModel"]) if node == old_rect]
    if len(gates) != 1:
        raise ValueError("Review changed pointer conditions for "+button)
    gates[0]["children"][-4:] = [palette.eq("@interaction-channel.pressedId", button)]


def applied(root):
    return (root/RECORD).is_file()


def give(root):
    layout = room.load(root/"palette.json")["layouts"][palette.PIXEL]
    order = layout["order"]
    if (layout["columns"], layout["rows"]) != (2, 7) or len(set(order)) != len(order):
        raise ValueError("Review the authored branch layout")
    path = invite.saved(root, "zones", palette.PIXEL)
    doc = room.load(path)
    # Use the same orientation as first-seeded Herbarium. The optional slot
    # uses its inserted location. Other leaves keep their flow identity.
    slots = palette.insertion_layouts(order, layout["optional"], palette.BAYS[palette.PIXEL],
                                      columns=2, rows=7, gap=layout.get("gap", 4))
    changes = {}
    for i, key in enumerate(order):
        obj, = [b for b in doc["world"]["objects"] if b["objectID"] == key]
        rgb = obj["authoredProperties"]["swatchColor"]
        w, h = obj["shapeParams"][9:11]
        if (w, h) != (72, 45):
            raise ValueError("Unexpected leaf size "+key)
        _, rect = slots["flow"].get(key, slots["inserted"][key])
        left = rect[0] == palette.BAYS[palette.PIXEL][0]
        name = dress(doc, key, partial(herb.leaf, left=left),
                     herb.plate(int(w*2), int(h*2), left), [rgb[k] for k in "xyz"])
        file = root/room.law_file("palette-pixelatelier-write-"+str(i))
        record = room.load(file)
        law = record["law"]
        actions = law["actionModel"]["children"]
        sample = "@palette-pixelatelier-set.sample"
        if law["targets"] != [key] or actions[:3] != [
                cell("swatchColor", sample, "copy"), cell("color", sample, "copy"),
                palette.put("@material."+key+".baseColor", (1., 1., 1.))]:
            raise ValueError("Review changed swatch Law "+key)
        actions[1:3] = [cell("@material."+name+".baseColor", sample, "copy")]
        changes[file] = record
    herb.vine(doc)
    inlay(doc, "atelier-undo", partial(orbit, top=True), stars=.81)
    inlay(doc, "atelier-redo", partial(orbit, top=False), stars=.19)
    for tool, y0, y1 in (("undo", .153, .247), ("redo", .283, .377)):
        file = root/room.law_file("atelier-tool-"+tool)
        record = room.load(file)
        follow_press(record, "atelier-"+tool, _pointer_in_rect(.84, y0, .945, y1))
        changes[file] = record
    for suffix in ("remove", "insert", "flow", "fixed", "less", "more", "set", "cancel"):
        inlay(doc, "palette-pixelatelier-"+suffix, cartouche)
    shape_path = invite.saved(root, "zones", palette.SHAPE)
    shape = room.load(shape_path)
    controls = {"solid-previous": -1, "solid-next": 1, "solid-away": 0}
    for key, direction in controls.items():
        inlay(shape, key, partial(ribbon, direction=direction))
    for file, record in changes.items():
        record["interface_by"] = AGENT
        room.store(file, record)
    room.store(path, doc)
    room.store(shape_path, shape)
    room.store(root/RECORD, dict(authors=[palette.AUTHOR], injected_by=AGENT,
                                leaves=order, navigation=controls))
