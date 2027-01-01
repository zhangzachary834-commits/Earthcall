"""Zach's equal painted controls. First Mover only, on One Room's staged copy."""

import garden_stamp_pair as pair
from garden_stamp_pair import (MAKE, RESET, STAMP, SECOND, PAINT, SOLID, SHIFT,
    c, identity, palette, pattern, pos, room, saved)

AGENT = "Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 18:40 PST"
RECORD = "garden-local-stamps.json"
SIDE = 64
TRACK = pos.BOTTOM + SIDE - pos.Y


def applied(root):
    return (root/RECORD).is_file()


def give(root):
    zone = saved(root,"zones",palette.PIXEL)
    doc = room.load(zone)
    def obj(key):
        match, = (o for o in doc["world"]["objects"] if o["objectID"]==key)
        return match
    def props(key):
        return obj(key)["authoredProperties"]
    def form(field):
        return field["v"]["astDefinition"]

    frame = props("atelier-artwork")["frame"]
    fields = [frame,props(STAMP)["interaction.region"],props(SECOND)["interaction.region"]]
    # Older receivers contain a stale sibling. Only their own piece must
    # match the current Screen. Refuse unfamiliar formulas before migration.
    blank = pos.movable(pair.surface(c.num(0)))
    expected = pair.compose(blank,blank)
    paths = [pos.PLACE,*pair.paths().values()]
    for field in fields:
        for index in (1,2):
            for path in paths:
                slot = path.replace(pair.ROOT,f".astDefinition.pieces.{index}.")
                pair.write_number(expected,slot,c.at(field["v"],slot[1:]))
        if form(expected)!=form(field):
            raise ValueError("Review customized two-stamp field")
    def declare(name,key,guard,actions,event="object-clicked",replace=False):
        path = root/room.law_file(name)
        rec = room.load(path)
        if rec["law"]["targets"]!=[key] or name not in doc["lawRefs"] or rec["triggers"]!=[event]:
            raise ValueError("Review changed "+name)
        rec["law"]["conditionModel"] = c.every(identity(key),guard)
        rec["law"]["actionModel"] = c.sequence(*actions)
        rec["localized_by"] = AGENT
        room.store(path,rec)
    def emit(key,event):
        return dict(kind=10,eventType=event,publishSubject=key)

    pieces = form(frame)["pieces"]
    controls = ((STAMP,MAKE,RESET,pos.MOVE,1110,(1102,385,80,330)),
                (SECOND,PAINT,SOLID,SHIFT,1038,(1038,397,56,314)))
    for index,(stamp,make,reset,move,left,old) in enumerate(controls,1):
        carrier = obj(stamp)
        if (carrier["x2D"],carrier["y2D"],*carrier["shapeParams"][9:11])!=old:
            raise ValueError("Review changed bounds for "+stamp)
        if pieces[index]!=form(fields[index])["pieces"][index]:
            raise ValueError("Review divergent hit field for "+stamp)
        carrier.update(x2D=left,y2D=pos.Y)
        carrier["shapeParams"][9:11] = [SIDE,TRACK]
        if "shape" in carrier:
            carrier["shape"]["params"].update(width2D=SIDE,height2D=TRACK)

        def projection(local):
            result = pos.movable(pattern()[0],left=left,side=SIDE,small=SIDE,local=c.num(local))
            for path in paths:
                src = path.replace(pair.ROOT,f".astDefinition.pieces.{index}.")
                pair.write_number(result,path,c.at(frame["v"],src[1:]))
            return result
        hit = projection(1)
        screen = projection(0)
        local_piece = form(hit)["pieces"][1]
        del local_piece["where"]
        form(hit)["pieces"] = [local_piece]
        props(stamp)["interaction.region"] = hit
        pieces[index] = form(screen)["pieces"][1]
    # Only Screen sees the canvas now. No picker exclusion is needed.
    pieces[0]["where"] = c.art._rect_where_node(c.U,c.V,c.U+c.W,c.V+c.H)
    pieces[-1]["mathNode"] = c.num(0)
    for index,(stamp,make,reset,move,_,_) in enumerate(controls,1):
        pair.tools(index,stamp,make,reset,move,props,frame,declare,emit,True)
    room.store(zone,doc)
    room.store(root/RECORD,dict(authors=[palette.AUTHOR],injected_by=AGENT))
