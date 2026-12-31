"""Zach's painted controls. First Mover only on One Room's unpublished copy.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 14:53 PST.
"""
import base64
import math
from itertools import groupby

import garden_canvas as canvas
import garden_continuity as room
import garden_interface as art
import garden_mosaic as mosaic
import garden_palette as palette
from garden_canvas import compare, number, sub, var
from garden_invite import saved
from garden_layouts import STYLE, position
from home_exhibition_trial import all_of, eq, identity, law, value
from law_transfers import bind_together, cell

AGENT = "Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 14:53 PST"
RECORD = "garden-stencil.json"
CUT = "garden-stencil-cut"
QUEUE = "@"+CUT+"."
STATUS = "garden-stencil-status"
REGION = "interaction.region"


def surface(rows):
    """Opaque texel blocks and a union of horizontal ink runs in local UV."""
    h, w = len(rows), len(rows[0])
    runs = []
    for j, row in enumerate(rows):
        for opaque, group in groupby(range(w), key=row.__getitem__):
            xs = list(group)
            if opaque:
                distances = [sub(xs[0]/w, var("u")), sub(var("u"), (xs[-1]+1)/w),
                             sub(j/h, var("v")), sub(var("v"), (j+1)/h)]
                runs.append(canvas._balanced(distances, 21)[0])
    if not runs:
        return None
    node = canvas._balanced(runs, 20)[0]
    region = dict(t="scalar_field", v=dict(mode="AST", astDefinition=art.piecewise(node)))
    # Integer replication keeps every edge on a texel boundary while resizing.
    step = math.lcm(w, h)
    side = step*((84+step-1)//step)
    pixels = b"".join(b"".join((b"\xff"*4 if p else bytes(4))*(side//w)
                               for p in row)*(side//h) for row in rows)
    return region, dict(width=side, height=side, pixelsB64=base64.b64encode(pixels).decode())


def select(doc, key):
    obj, = (o for o in doc["world"]["objects"] if o["objectID"] == key)
    return obj


def pending(root):
    if not (root/RECORD).is_file():
        return False
    doc = room.load(saved(root, "zones", palette.PIXEL))
    return bool(select(doc, CUT)["authoredProperties"]["targetStone"]["v"])


def publish(root):
    path = saved(root, "zones", palette.PIXEL)
    doc = room.load(path)
    q = select(doc, CUT)["authoredProperties"]
    key = q["targetStone"]["v"]
    if key not in room.load(root/mosaic.RECORD)["roster"] or q["operation"]["v"] not in ("cut", "round"):
        raise ValueError("Review stencil request")
    obj = select(doc, key)
    name = "garden-inlay-"+key
    if obj["materialId"] != name or sum(o.get("materialId") == name for o in doc["world"]["objects"]) != 1:
        raise ValueError("Review shared stone material "+name)
    mat, = (m for m in doc["materials"] if m["name"] == name)
    props = obj["authoredProperties"]
    record = room.load(root/RECORD)
    originals = record["originals"]
    status = "Round restored"
    if q["operation"]["v"] == "cut":
        w, h = (q[k]["v"] for k in canvas.SIZE)
        if any(d != int(d) or not 1 <= d <= canvas.SIDE for d in (w, h)):
            raise ValueError("Review stencil dimensions")
        inks = canvas.read(canvas.snapshot(root, q["imprint"]["v"]), int(w), int(h))
        result = surface([[p != canvas.PAPER for p in row] for row in inks])
        status = "Blank kept old shape"
        if result:
            originals.setdefault(key, [props[REGION], mat["faceTextures"][0]])
            props[REGION], mat["faceTextures"][0] = result
            status = "Shape applied"
    elif key in originals:
        props[REGION], mat["faceTextures"][0] = originals.pop(key)
    # A different or rectangular resolution makes Object::setTextureResolution
    # resample the plate onto material.<key>, disconnecting the palette tint Law.
    mat["textureResolution"] = obj["textureResolution"] = mat["faceTextures"][0]["width"]
    q.update(targetStone=value(""), operation=value(""), imprint=value(""))
    select(doc, STATUS)["displayName"] = status
    room.store(path, doc)
    room.store(root/RECORD, record)
    return key+" "+status


def applied(root):
    return (root/RECORD).is_file()


def give(root):
    zone = saved(root, "zones", palette.PIXEL)
    doc = room.load(zone)
    picked = all_of(eq(STYLE, "Mosaic"), eq(mosaic.STATE+"editing", True),
                    dict(kind=5, children=[eq(mosaic.STATE+"moving", "")]))
    for key, label, x, w, rgb in (
            (CUT, "Cut painting", 653, 122, (.07,.31,.32)),
            ("garden-stencil-round", "Round", 783, 86, (.29,.17,.36)),
            (STATUS, "Save + reopen", 877, 188, (.20,.24,.37))):
        if any(o["objectID"] == key for o in doc["world"]["objects"]):
            raise ValueError("Existing stencil control "+key)
        props = {"authoring.person": value(palette.AUTHOR), "authoring.firstMover": value(AGENT),
                 "label.size2D": number(13)}
        if key == CUT:
            props.update(targetStone=value(""), operation=value(""), imprint=value(""),
                         columns=number(16), rows=number(16))
        if key != STATUS:
            props.update(intent=value(key.split("-")[-1]), receipt=value(label+" / reopen"))
        obj = palette.object_2d(key, -400, 9, w, 40, "", label, rgb, z=58, properties=props)
        obj.update(authors=[palette.AUTHOR], injected_by=AGENT)
        doc["world"]["objects"].append(obj)
        art.inlay(doc, key, art.cartouche)

        def declare(suffix, guard, actions, click=False):
            name = key+"-"+suffix
            path = root/room.law_file(name)
            if path.exists() or name in doc["lawRefs"]:
                raise ValueError("Existing stencil Law "+name)
            rec = law(name, key, all_of(identity(key), guard), actions, event="object-clicked" if click else None)
            rec.update(injected_by=AGENT)
            rec["law"].update(scope=0 if click else 1, activation=0 if click else 1)
            room.store(path, rec)
            doc["lawRefs"].append(name)
        for suffix, when, left in (("show", picked, x), ("hide", dict(kind=5, children=[picked]), -400)):
            declare(suffix, all_of(when, compare("x2D", 1, left)), [position("x2D", left)])
        if key != STATUS:
            copies = [cell(QUEUE+"targetStone", mosaic.STATE+"moving", "copy"),
                      cell(QUEUE+"operation", "intent", "copy")]
            if key == CUT:
                copies.extend(cell(QUEUE+dest, "@atelier-artwork."+src, "copy")
                              for dest, src in (("columns","columns"), ("rows","rows")))
            request = bind_together(*copies, then=[cell("@"+STATUS+".displayName", "receipt", "copy")])
            if key == CUT:
                request["afterWrite"][0]["bindTogether"].append(dict(
                    kind=25, propertyName="fieldToArchive", input="@atelier-artwork.canvas", path=QUEUE+"imprint"))
            declare("request", picked, [request], True)
    room.store(zone, doc)
    room.store(root/RECORD, dict(authors=[palette.AUTHOR], injected_by=AGENT, originals={}))
