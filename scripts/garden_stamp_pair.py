"""Two independent brush shortcuts, one Screen. Only edits One Room's staged copy.
Zach asked to continue the Law-only path. Codex / GPT-6.3 Astra /
01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 18:30 PST.
"""
from copy import deepcopy

import garden_stamp_position as pos
from garden_ink_stamp import (MAKE, RESET, STAMP, EASEL, SIDE, art, c, cell, codec,
    identity, law, mapped, palette, pattern, put, room, saved, surface, together, value, var)
from home_exhibition_trial import eq

AGENT = "Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 18:30 PST"
RECORD = "garden-stamp-pair.json"
SECOND, PAINT, SOLID, SHIFT = (s+"-two" for s in (STAMP, MAKE, RESET, pos.MOVE))
FRAME = EASEL+"frame"
SOURCE = "@"+MAKE+"."
ROOT = ".astDefinition.pieces.1."


def applied(root):
    return (root/RECORD).is_file()


def paths():
    return {tag: path.replace(pos.OLD,pos.NEW).removeprefix("draft") for tag,path in pattern()[1].items()}


def write_number(field, path, number):
    c.at(field["v"],path[1:-2])["c"] = number


def compose(live, frame):
    # A constant old shape is a one-cell image. This lets Solid, Stamp and
    # Move all edit the same fixed layout without replacing the other piece.
    def form(field):
        return field["v"]["astDefinition"]
    def single(bit):
        return pos.movable(surface(c.num(bit)))
    a = pos.movable(pattern()[0])
    slots = paths()
    location = c.at(form(live),pos.PLACE.removeprefix(".astDefinition."))
    if location not in (1,2):
        raise ValueError("Unknown stamp position")
    write_number(a,pos.PLACE,location)
    old = deepcopy(live)
    write_number(old,pos.PLACE,1)
    if form(frame)!=form(live):
        expected = dict(input="u", pieces=[dict(mathNode=c.num(1),
            where=c.art._rect_where_node(c.U,c.V,c.U+c.W,c.V+c.H)),dict(mathNode=c.num(0))])
        if form(frame)!=expected or form(old)!=form(single(0)):
            raise ValueError("Review customized stamp composition")
    if form(old) in (form(single(0)),form(single(1))):
        for axis in c.SIZE:
            write_number(a,slots[axis],1)
        write_number(a,slots[0],65536+int(form(old)==form(single(1))))
    else:
        for path in slots.values():
            write_number(a,path,c.at(live["v"],path[1:]))
        if form(a)!=form(live):
            raise ValueError("Review customized stamp geometry")
    b = pos.movable(pattern()[0],left=1038,top=397,side=56,bottom=655,small=56)
    for axis in c.SIZE:
        write_number(b,slots[axis],1)
    pieces = form(a)["pieces"]
    pieces.insert(2,form(b)["pieces"][1])
    # Screen uses both non-overlapping strips. Each local picker must see
    # only its own piece, even though their UV domains are identical.
    local = c.unit(c.sub(SIDE+1,var("width")))
    for piece,width in zip(pieces[1:3],(80,56)):
        area = piece["where"]["children"][0]
        piece["where"] = c.add(c.times(c.sub(1,local), area),
            c.times(local,c.sub(c.absolute(c.sub(var("width"),width)),.5)))
    pieces[-1]["mathNode"] = local
    return a


def give(root):
    zone = saved(root,"zones",palette.PIXEL)
    doc = room.load(zone)
    objects = doc["world"]["objects"]
    def props(key):
        obj, = (o for o in objects if o["objectID"]==key)
        return obj["authoredProperties"]
    if any(o["objectID"] in (SECOND,PAINT,SOLID,SHIFT) for o in objects):
        raise ValueError("Occupied second stamp")
    combined = compose(props(STAMP)["interaction.region"],props("atelier-artwork")["frame"])
    props(STAMP)["interaction.region"] = deepcopy(combined)
    props("atelier-artwork")["frame"] = deepcopy(combined)

    for key,x,y,w,h,label,tint in (
            (SECOND,1038,397,56,314,"",(1.,1.,1.)),
            (PAINT,692,670,137,40,"Stamp 2",(.06,.28,.27)),
            (SOLID,837,670,103,40,"Solid 2",(.29,.17,.36)),
            (SHIFT,948,670,82,40,"Move 2",(.18,.24,.44))):
        attrs = {"authoring.person":value(palette.AUTHOR),"authoring.firstMover":value(AGENT)}
        if key==SECOND:
            attrs.update({"ink":value(""),"interaction.region":deepcopy(combined),"border.visible":value(False)})
        obj = palette.object_2d(key,x,y,w,h,STAMP if key==SECOND else "",label,tint,z=58,properties=attrs)
        obj.update(authors=[palette.AUTHOR],injected_by=AGENT)
        objects.append(obj)
        if label:
            art.inlay(doc,key,art.cartouche)
    props(MAKE)["recipient"] = value("")

    def declare(name, key, guard, actions, event="object-clicked", replace=False):
        path = root/room.law_file(name)
        if replace:
            rec = room.load(path)
            if rec["law"]["targets"] != [key] or name not in doc["lawRefs"]:
                raise ValueError("Review changed "+name)
            rec["law"]["conditionModel"] = c.every(identity(key),guard)
            rec["law"]["actionModel"] = c.sequence(*actions)
            rec["triggers"] = [event]
            rec["paired_by"] = AGENT
        else:
            if path.exists() or name in doc["lawRefs"]:
                raise ValueError("Existing stamp Law "+name)
            rec = law(name,key,c.every(identity(key),guard),actions,event=event)
            rec.update(injected_by=AGENT)
            rec["law"].update(scope=0,activation=0)
            doc["lawRefs"].append(name)
        room.store(path,rec)

    def emit(key,event):
        return dict(kind=10,eventType=event,publishSubject=key)

    # Reuse the expensive sampler and readback checks once for either button.
    for bound in (8,16,32):
        for suffix in ("pressed","publish"):
            name = f"{MAKE}-{bound}-{suffix}"
            file = root/room.law_file(name)
            rec = room.load(file)
            body = rec["law"]
            actions = body["actionModel"]["children"]
            if body["targets"] != [MAKE]:
                raise ValueError("Review sampler "+name)
            if suffix=="pressed":
                if actions[0].get("path")!="draft"+pos.PLACE:
                    raise ValueError("Review sampled position")
                rec["triggers"] = ["stamp-sampling-requested"]
                del actions[:2]  # position belongs to the receiver, feedback to the caller
            else:
                checks, placement = body["conditionModel"]["children"]
                # Native persistence fills the unused literal for a path comparison.
                if placement.get("operand")=={"t":"none"}:
                    del placement["operand"]
                if placement!=c.compare("draft"+pos.PLACE,0,pos.LIVE+pos.PLACE):
                    raise ValueError("Review stamp checks")
                body["conditionModel"] = checks
                body["actionModel"] = c.sequence(emit(MAKE,"stamp-bits-validated"))
            rec["paired_by"] = AGENT
            room.store(file,rec)

    for index,(stamp,make,reset,move) in enumerate(((STAMP,MAKE,RESET,pos.MOVE),(SECOND,PAINT,SOLID,SHIFT)),1):
        props(make)["destination"] = value(stamp)
        declare(make+"-sample",make,identity(make),[
            put("displayName","Stamp unchanged" if index==1 else "2 unchanged"),
            together([cell(SOURCE+"recipient","destination","copy")],emit(MAKE,"stamp-sampling-requested"))])
        if index==2:
            declare(stamp+"-pressed",stamp,identity(stamp),[
                together([codec("fieldFromJson","ink",EASEL+"brush")],
                         put("@"+make+".displayName","2 recalled"))])

        tools(index,stamp,make,reset,move,props,combined,declare,emit,False)
    room.store(zone,doc)
    room.store(root/RECORD,dict(authors=[palette.AUTHOR],injected_by=AGENT))



def tools(index,stamp,make,reset,move,props,combined,declare,emit,separate):
    output = "@"+stamp+"."
    def part(path):
        return path.replace(ROOT,f".astDefinition.pieces.{index}.")
    slots = paths()
    for tool in (make,reset,move):
        moving = tool==move
        state = props(tool)
        state.setdefault("copyField",deepcopy(combined))
        state.setdefault("encoded",value(""))
        state.setdefault("ink",value(""))
        event = tool+"-prepared"
        stage, tests = [], []
        def change(path,expr,source):
            dest = "copyField"+part(path)
            stage.append(mapped(dest,expr,source=source))
            tests.append(dict(kind=6,hi=c.number(0),bindings=dict(source=source,result=dest),
                function=dict(input="x",pieces=[dict(mathNode=c.absolute(c.sub(var("result"),expr)))])))
        if moving:
            change(pos.PLACE,c.sub(3,var("source")),FRAME+part(pos.PLACE))
        elif tool==reset:
            for tag,n in (("columns",1),("rows",1),(0,65537)):
                dest = "copyField"+part(slots[tag])
                stage.append(c.setting(dest,n))
                tests.append(c.compare(dest,0,n))
        else:
            for path in slots.values():
                change(path,var("source"),SOURCE+"draft"+path)
        # Clone the current Screen composition, never the receiver's
        # previous hit field. The sibling may have changed since then.
        reads = [codec("fieldToJson",FRAME,"encoded")]
        if not moving:
            reads.append(codec("fieldToJson",EASEL+"brush","ink"))
        clones = [codec("fieldFromJson","encoded","copyField")]
        encode = [codec("fieldToJson","copyField","encoded")]
        if separate:
            # Keep local geometry in the receiver's own coordinate space.
            # Only the selected piece supplies samples. Verify both proposals
            # before either becomes visible, including after a denied write.
            state["localField"] = deepcopy(props(stamp)["interaction.region"])
            state["localJson"] = value("")
            reads.append(codec("fieldToJson",output+"interaction.region","localJson"))
            clones.append(codec("fieldFromJson","localJson","localField"))
            encode.append(codec("fieldToJson","localField","localJson"))
            for edit in list(stage):
                source = edit["path"]
                local = source.replace(f"copyField.astDefinition.pieces.{index}.",
                                       "localField.astDefinition.pieces.0.")
                if local==source:
                    raise ValueError("Unexpected stamp coefficient")
                stage.append(mapped(local,var("source"),source=source))
                tests.append(c.compare(local,0,source))
        work = together(reads,together(clones,
                                       *stage,emit(tool,event)))
        if tool==make:
            declare(tool+"-compose",MAKE,eq("recipient",stamp),
                    [emit(tool,tool+"-requested")],"stamp-bits-validated")
            declare(tool+"-prepare",tool,identity(tool),[work],tool+"-requested")
        else:
            guard = dict(eq(output+"ink",""),op=1) if moving else identity(tool)
            declare(tool+"-pressed",tool,guard,[work],replace=index==1)
        writes = [codec("fieldFromJson","localJson" if separate else "encoded",output+"interaction.region"),
                  codec("fieldFromJson","encoded",FRAME)]
        then = []
        if not moving:
            writes.insert(0,cell(output+"ink","ink","copy"))
            then.append(put("@"+make+".displayName","Ink saved" if index==1 else "2 saved"))
        name = tool+("-commit" if moving else "-positioned")
        declare(name,tool,c.every(*tests),[together(encode,
            together(writes,*then))],event,replace=index==1 and tool!=make)
