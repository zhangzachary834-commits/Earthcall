"""Zach's Law-only painted control. First Mover declarations, no runtime hooks.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 17:45 PST.
"""
import base64

import garden_canvas as c
import garden_continuity as room
import garden_interface as art
import garden_palette as palette
from garden_canvas import absolute, add, floored, largest, let, mapped, sub, times, unit, var
from garden_invite import saved
from home_exhibition_trial import identity, law, put, value
from law_transfers import cell

AGENT = "Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 17:45 PST"
RECORD = "garden-ink-stamp.json"
STAMP, MAKE, RESET = "atelier-ink-stamp", "atelier-stamp-make", "atelier-stamp-reset"
X, Y, SIDE = 1102, 385, 80
PREFIX = "@"+STAMP+"."
EASEL = "@atelier-artwork."


def applied(root):
    return (root/RECORD).is_file()


def total(items):
    return c._balanced(items, 4)[0]


def match(axis, n):
    return unit(sub(1, absolute(sub(var(axis), n))))


def surface(mask):
    # The picker supplies local UV and the control's width. Screen supplies
    # normalized viewport UV and framebuffer width. The same bit has opposite
    # polarity for signed membership (<=0) and alpha (1 is opaque).
    local = unit(sub(SIDE+1, var("width")))
    rect = c.art._rect_where_node
    canvas = largest(rect(c.U,c.V,c.U+c.W,c.V+c.H), sub(local,.5))
    area = rect(X/1280,Y/720,(X+SIDE)/1280,(Y+SIDE)/720)
    within = sub(area, times(2, local))
    return dict(t="scalar_field", v=dict(mode="AST", astDefinition=dict(input="u", pieces=[
        dict(mathNode=c.num(1), where=canvas),
        dict(mathNode=let("local", local, absolute(sub(mask, var("local")))), where=within),
        dict(mathNode=c.num(0))])))


def coordinate(axis, start, extent):
    at = add(times(var("local"), var(axis)),
             times(sub(1, var("local")), times(sub(var(axis), start/extent), extent/SIDE)))
    # At the inclusive picker edge, choose the final cell rather than wrap.
    return c.n(20, at, 1-2**-20)


def pattern():
    # Pack 16 binary decisions per scalar. The extra high bit keeps a zero
    # row addressable through the ScalarForm codec. All integers fit f32.
    def slot(tag):
        return dict(c.num(65536), tag=tag)
    words = total([times(match("word", i), slot(i)) for i in range(64)])
    reciprocal = total([times(match("bit", i), 2.0**-i) for i in range(16)])
    result = let("shifted", floored(times(words, reciprocal)),
                 sub(var("shifted"), times(2, floored(times(.5, var("shifted"))))))
    for name, expr in reversed([
        ("col", floored(times(unit(coordinate("u", X, 1280)), slot("columns")))),
        ("row", floored(times(unit(coordinate("v", Y, 720)), slot("rows")))),
        ("halfword", floored(times(1/16, var("col")))),
        ("word", add(times(2, var("row")), var("halfword"))),
        ("bit", sub(var("col"), times(16, var("halfword"))))]):
        result = let(name, expr, result)
    field = surface(result)
    paths = {}

    def visit(node, path):
        if "tag" in node:
            paths[node.pop("tag")] = path+c._NUMBER
        for i, child in enumerate(node.get("children", [])):
            visit(child, path+".children."+str(i))
    visit(field["v"]["astDefinition"]["pieces"][1]["mathNode"], "draft.astDefinition.pieces.1.mathNode")
    return field, paths


def codec(op, source, dest):
    return dict(kind=25, propertyName=op, input=source, path=dest)


def together(writes, *then):
    group = dict(kind=5, bindTogether=writes)
    return dict(kind=5, afterWrite=[group, c.sequence(*then)]) if then else group


def give(root):
    path = saved(root, "zones", palette.PIXEL)
    doc = room.load(path)
    objects = doc["world"]["objects"]
    if any(o["objectID"] in (STAMP, MAKE, RESET) for o in objects) or any(
            m["name"] == STAMP for m in doc["materials"]):
        raise ValueError("Existing ink stamp")
    # The only existing opacity piece we extend is the standard Atelier
    # canvas. Refuse a customized field instead of replacing its other uses.
    easel, = (o for o in objects if o["objectID"] == "atelier-artwork")
    frame = easel["authoredProperties"]["frame"]["v"]
    original = dict(input="u", pieces=[
        dict(mathNode=c.num(1), where=c.art._rect_where_node(c.U, c.V, c.U+c.W, c.V+c.H)),
        dict(mathNode=c.num(0))])
    if frame["mode"] != "AST" or frame["astDefinition"] != original:
        raise ValueError("Review customized Atelier opacity before adding a stamp")
    draft, paths = pattern()
    if len(paths) != 66:
        raise ValueError("Missing stamp coefficients")
    empty = surface(c.num(0))
    transparent = dict(width=32, height=32, pixelsB64=base64.b64encode(bytes(32*32*4)).decode())
    doc["materials"].append(dict(palette.material(STAMP), faceTextures=[transparent],
                                 authors=[palette.AUTHOR], injected_by=AGENT))
    for key, x, y, w, h, label, rgb, props in [
            (MAKE,692,322,160,42,"Stamp ink",(.08,.32,.31),dict(draft=draft, encoded=value(""), ink=value(""))),
            (RESET,870,322,160,42,"Solid stamp",(.29,.17,.36),dict(solid=surface(c.num(1)), encoded=value(""), ink=value(""))),
            (STAMP,X,Y,SIDE,SIDE,"",(1.,1.,1.),{"interaction.region":empty, "ink":value(""), "border.visible":value(False)})]:
        props.update({"authoring.person":value(palette.AUTHOR), "authoring.firstMover":value(AGENT)})
        obj = palette.object_2d(key,x,y,w,h,STAMP if key == STAMP else "",label,rgb,z=58,properties=props)
        obj.update(authors=[palette.AUTHOR], injected_by=AGENT)
        objects.append(obj)
        if key != STAMP:
            art.inlay(doc,key,art.cartouche)

    def declare(key, actions, event="object-clicked", guard=None, suffix=""):
        name = key+suffix+("-pressed" if event=="object-clicked" else "-publish")
        file = root/room.law_file(name)
        if file.exists() or name in doc["lawRefs"]:
            raise ValueError("Existing stamp Law")
        rec = law(name,key,guard or identity(key),actions,event=event)
        rec["law"].update(scope=0, activation=0)
        rec.update(injected_by=AGENT)
        room.store(file,rec)
        doc["lawRefs"].append(name)

    def publish(field):
        return together([codec("fieldToJson", field, "encoded"), codec("fieldToJson", EASEL+"brush", "ink")],
                        together([cell(PREFIX+"ink", "ink", "copy"),
                                  codec("fieldFromJson", "encoded", PREFIX+"interaction.region"),
                                  codec("fieldFromJson", "encoded", EASEL+"frame")],
                                 put("@"+MAKE+".displayName","Ink saved")))
    # Capture into a private, non-displayed draft. An unavailable cell or
    # vetoed coefficient must never promote a mixture of old and new rows.
    # Reading a field constituent currently materializes a structured view
    # of the whole canvas. Restrict reads to a disjoint size bucket per click.
    # Words outside the bucket cannot be selected by the stored dimensions.
    for bound in (8, 16, 32):
        inside = c.every(*(c.compare(EASEL+a, 3, bound) for a in c.SIZE))
        gate = c.every(identity(MAKE), inside)
        if bound > 8:
            gate["children"].append(c.either(*(c.compare(EASEL+a, 4, bound//2) for a in c.SIZE)))
        actions = [put("displayName", "Stamp unchanged")]
        checks = [gate]
        def stage(tag, expr, **reads):
            actions.append(mapped(paths[tag], expr, **reads))
            checks.append(dict(kind=6, hi=c.number(0), bindings=dict(reads, result=paths[tag]),
                               function=dict(input="x", pieces=[
                                   dict(mathNode=absolute(sub(var("result"), expr)))])))

        for axis in c.SIZE:
            stage(axis, var("count"), count=EASEL+axis)
        nonempty = []
        for row in range(bound):
            for left in range(0, bound, 16):
                i = 2*row + left//16
                reads = {"p"+str(k): EASEL+"canvas.astDefinition."+c.cell_path(left+k, row)
                         for k in range(min(16, bound))}
                bits = [times(2**k, times(unit(sub(c.PAPER, var(name))),
                                          unit(sub(var("cols"), left+k)))) for k,name in enumerate(reads)]
                stage(i, add(65536, times(total(bits), unit(sub(var("lines"), row)))),
                      cols=EASEL+"columns", lines=EASEL+"rows", **reads)
                nonempty.append(c.compare(paths[i], 4, 65536))
        checks.append(c.either(*nonempty))
        suffix = "-"+str(bound)
        event = "ink-stamp"+suffix+"-sampled"
        declare(MAKE, [*actions, dict(kind=10, eventType=event, publishSubject=MAKE)],
                guard=gate, suffix=suffix)
        declare(MAKE, [publish("draft")], event, c.every(*checks), suffix)
    declare(RESET, [publish("solid")])
    declare(STAMP, [together([codec("fieldFromJson","ink",EASEL+"brush")],
                              put("@"+MAKE+".displayName","Ink recalled"))])
    room.store(path,doc)
    room.store(root/RECORD,dict(authors=[palette.AUTHOR], injected_by=AGENT))
