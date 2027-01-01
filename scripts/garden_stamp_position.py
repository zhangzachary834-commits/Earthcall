"""Move Zach's painted shortcut via ordinary Laws. First Mover on unpublished copies.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 18:10 PST.
"""
from copy import deepcopy

from garden_ink_stamp import (STAMP, MAKE, RESET, PREFIX, EASEL, X, Y, SIDE, art, c,
    absolute, add, codec, floored, identity, largest, law, let, mapped, palette,
    pattern, room, saved, sub, surface, times, together, unit, value, var, coordinate)
from home_exhibition_trial import eq

AGENT = "Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 18:10 PST"
RECORD = "garden-stamp-position.json"
MOVE = "atelier-stamp-move"
BOTTOM, SMALL = 651, 64
TRACK = BOTTOM+SMALL-Y
NODE = ".astDefinition.pieces.1.mathNode"
PLACE = NODE+".children.0"+c._NUMBER
LIVE = PREFIX+"interaction.region"
OLD = "draft"+NODE+".children.1.children.0.children.0"
NEW = "draft"+NODE+".children.1"*3+".children.0"


def applied(root):
    return (root/RECORD).is_file()


def rewrite(tree, replace):
    if isinstance(tree, dict):
        for k,v in tree.items():
            tree[k] = rewrite(v, replace)
    elif isinstance(tree, list):
        return [rewrite(v, replace) for v in tree]
    return replace(tree)


def movable(field, *, left=X, top=Y, side=SIDE, bottom=BOTTOM, small=SMALL, local=None):
    # Both consumers use the same coordinate transform. One nonzero coefficient
    # selects a position (one or two). The carrier never moves or catches the
    # space in between. Local misses return +1, Screen misses return alpha zero.
    pieces = field["v"]["astDefinition"]["pieces"]
    mask = pieces[1]["mathNode"]["children"][1]["children"][0]["children"][0]
    if local is None:  # Only the original combined-field editions need this discriminator.
        local = unit(sub(SIDE+1, var("width")))
    fraction = sub(var("dock"), 1)
    size = add(side, times(small-side, fraction))
    track = bottom + small - top
    def axis(name, extent, start, span, delta):
        relative = add(times(local, times(var(name), span)),
                       times(sub(1,local), sub(times(var(name),extent),start)))
        return c.n(23, sub(relative, times(delta, fraction)), size)

    original = [coordinate("u", X, 1280), coordinate("v", Y, 720)]
    def adapt(node):
        if node in original:
            return c.n(20, var(("su","sv")[original.index(node)]), 1-2**-20)
        return node
    mask = rewrite(mask, adapt)
    distance = largest(absolute(sub(var("su"),.5)), absolute(sub(var("sv"),.5)))
    inside = floored(unit(sub(1.5, distance)))
    hit = absolute(sub(times(inside, var("sample")), local))
    pieces[1] = dict(
        where=sub(c.art._rect_where_node(left/1280,top/720,(left+side)/1280,(top+track)/720), times(2,local)),
        mathNode=let("dock", 1, let("su", axis("u",1280,left,side,(side-small)/2),
                     let("sv", axis("v",720,top,track,bottom-top), let("sample", mask, hit)))))
    return field


def give(root):
    zone = saved(root, "zones", palette.PIXEL)
    doc = room.load(zone)
    objects = doc["world"]["objects"]
    def obj(key):
        found, = (x for x in objects if x["objectID"] == key)
        return found
    def props(key):
        return obj(key)["authoredProperties"]

    carrier = obj(STAMP)
    if (carrier["shapeParams"][9:11] != [SIDE,SIDE] or (carrier["x2D"],carrier["y2D"]) != (X,Y)
            or any(x["objectID"]==MOVE for x in objects)):
        raise ValueError("Review altered stamp placement")
    carrier["shapeParams"][10] = TRACK
    template, paths = pattern()
    empty, solid = surface(c.num(0)), surface(c.num(1))
    def form(f):
        return f["v"]["astDefinition"]

    def validate(f):
        # A saved draft may contain any actual picture. Only normalize its
        # numeric slots on a comparison copy. Preserve the originals verbatim.
        if form(f) in (form(empty), form(solid)):
            return
        check = deepcopy(form(f))
        for path in paths.values():
            c.at(check,path.removeprefix("draft.astDefinition.")[:-2])["c"] = 65536
        if check != form(template):
            raise ValueError("Review changed stamp formula")
    live = props(STAMP)["interaction.region"]
    frame = props("atelier-artwork")["frame"]
    validate(live)
    if form(live)==form(frame):
        movable(frame)
    elif form(live)!=form(empty):
        raise ValueError("Divergent stamp and frame")
    movable(live)
    for key, name in ((MAKE,"draft"), (RESET,"solid")):
        f = props(key)[name]
        validate(f)
        movable(f)
    control = palette.object_2d(MOVE,1194,404,76,42,"","Move",(.18,.24,.44),z=58,properties={
        "authoring.person":value(palette.AUTHOR), "authoring.firstMover":value(AGENT),
        "encoded":value(""), "copyField":deepcopy(live), "label.size2D":c.number(14)})
    control.update(authors=[palette.AUTHOR],injected_by=AGENT)
    objects.append(control)
    art.inlay(doc,MOVE,art.cartouche)

    def existing(name, key):
        path = root/room.law_file(name)
        rec = room.load(path)
        if rec["law"]["targets"] != [key]:
            raise ValueError("Changed stamp Law "+name)
        rec["position_by"] = AGENT
        return path, rec

    def declare(key, suffix, event, guard, actions):
        name = key+suffix
        path = root/room.law_file(name)
        if path.exists() or name in doc["lawRefs"]:
            raise ValueError("Existing placement Law "+name)
        rec = law(name,key,c.every(identity(key),guard),actions,event=event)
        rec.update(injected_by=AGENT)
        rec["law"].update(scope=0,activation=0)
        room.store(path,rec)
        doc["lawRefs"].append(name)

    def preserve(field):
        return mapped(field+PLACE,var("place"),place=LIVE+PLACE)

    def emit(key, event):
        return dict(kind=10,eventType=event,publishSubject=key)

    # Retain the original sampler and its per-word verification. Only the
    # surrounding geometry has changed, so shift the word paths together.
    shifted = {p:p.replace(OLD,NEW) for p in paths.values()}
    for bound in (8,16,32):
        for suffix in ("pressed","publish"):
            path,rec = existing(f"{MAKE}-{bound}-{suffix}",MAKE)
            body = rewrite(rec["law"], lambda x: shifted.get(x,x) if isinstance(x,str) else x)
            if suffix=="pressed":
                body["actionModel"]["children"].insert(0,preserve("draft"))
            else:
                body["conditionModel"] = c.every(body["conditionModel"], c.compare("draft"+PLACE,0,LIVE+PLACE))
            room.store(path,rec)
    path,rec = existing(RESET+"-pressed",RESET)
    publish = rec["law"]["actionModel"]["children"]
    rec["law"]["actionModel"]["children"] = [preserve("solid"),emit(RESET,"stamp-solid-positioned")]
    declare(RESET,"-positioned","stamp-solid-positioned",c.compare("solid"+PLACE,0,LIVE+PLACE),publish)
    room.store(path,rec)

    # Move the last published shape. Never resample the easel, replace the
    # saved ink, or resurrect a draft left by a denied stamping attempt.
    clone = together([codec("fieldToJson",LIVE,"encoded")],
                     together([codec("fieldFromJson","encoded","copyField")],
                              mapped("copyField"+PLACE,sub(3,var("here")),here=LIVE+PLACE),
                              emit(MOVE,"stamp-position-proposed")))
    declare(MOVE,"-pressed","object-clicked",dict(kind=5,children=[eq(PREFIX+"ink","")]),[clone])
    valid = c.either(*(c.every(c.compare(LIVE+PLACE,0,n),c.compare("copyField"+PLACE,0,3-n)) for n in (1,2)))
    declare(MOVE,"-commit","stamp-position-proposed",valid,[
        together([codec("fieldToJson","copyField","encoded")],
                 together([codec("fieldFromJson","encoded",LIVE),codec("fieldFromJson","encoded",EASEL+"frame")]))])
    room.store(zone,doc)
    room.store(root/RECORD,dict(authors=[palette.AUTHOR],injected_by=AGENT))
