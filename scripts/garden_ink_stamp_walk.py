"""Law-only ink recall on a disposable room, using the pre-projection Hand.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 17:47 PST.
"""
from contextlib import nullcontext
from pathlib import Path
import sys
import time
from unittest.mock import patch

import garden_closeup_walk as browser
import garden_live_stencil as live
import garden_one_room as one
import garden_ink_stamp as stamp
import garden_stamp_position as position
import garden_stamp_pair as pair
from garden_closeup_walk import require


def check(stage, exe):
    require(b"surface-projection-requested" not in exe.read_bytes(), "Use a pre-projection Hand")
    root = stage/"data"
    one.renew(one.living.ROOMS/one.EDITION/"data", root)
    browser.setup(stage)
    # A transparent test-only receiver proves actual delivery through the
    # hole. It shares the unmodified transparent plate, never the hit field.
    zone = live.saved(root, "zones", live.palette.PIXEL)
    doc = live.room.load(zone)
    # Both clicks have the very same local coordinates and carrier dimensions.
    # Reject any resurrection of a width selector even if the current paint agrees.
    import json
    for obj in doc["world"]["objects"]:
        if obj["objectID"] in (stamp.STAMP,pair.SECOND):
            require(obj["shapeParams"][9:11]==[64,330],"Unequal tracks")
            require('"width"' not in json.dumps(obj["authoredProperties"]["interaction.region"]),"Width picker")
        if obj["objectID"]=="atelier-artwork":
            require('"width"' not in json.dumps(obj["authoredProperties"]["frame"]),"Width Screen")
    lower = "test-behind-stamp"
    behind = stamp.palette.object_2d(lower, stamp.X, stamp.Y, stamp.SIDE, position.TRACK,
        stamp.STAMP, z=2, properties={"border.visible":stamp.value(False), "presses":stamp.c.number(0)})
    behind.update(authors=[stamp.palette.AUTHOR], injected_by=stamp.AGENT)
    require(not any(o["objectID"] == lower for o in doc["world"]["objects"]), "Existing receiver")
    doc["world"]["objects"].append(behind)
    count = stamp.law(lower+"-pressed",lower,stamp.identity(lower),
                      [dict(kind=1, path="presses",operand=stamp.c.number(1))], event="object-clicked")
    count["law"].update(scope=0,activation=0)
    count.update(injected_by=stamp.AGENT)
    path = live.room.law_file(lower+"-pressed")
    require(not (root/path).exists(), "Existing receiver Law")
    live.room.store(root/path, count)
    doc["lawRefs"].append(lower+"-pressed")
    live.room.store(zone, doc)
    label = "@"+stamp.MAKE+".displayName"
    for visit in range(2):
        with patch.object(live, "channel", lambda *_: nullcontext(())), (stage/f"stamp{visit}.log").open("w") as log:
            h = browser.walk.Hand(exe, stage, log)
            try:
                def click(x,y):
                    h.click(x,y)
                    return h.value("@interaction-channel.hoveredId")

                def shot(name):
                    file = stage/(name+".rgba")
                    require(tuple(h.shot(file)) == (2560,1440), "Framebuffer")
                    require(not h.value("@screen-channel.output.lastRefusal"), "Screen refused")
                    return file.read_bytes()

                def sample(frame,x,y):
                    i = 8*(2560*y+x)
                    return frame[i:i+3]

                def surface_matches(frame, x, y, painted):
                    # The moving wood grain below Save varies between frames.
                    # The silhouette is an exact flat sample in both positions.
                    actual = sample(frame,x,y)
                    if painted:
                        return actual == sample(solid,1144,419)
                    if y < position.BOTTOM:
                        return actual == sample(empty,x,y)
                    return actual[0] > 90 and actual[0] > actual[1] > actual[2]

                def check_shape(name, bits):
                    frame = shot(name)
                    for x,y in ((1144,419),(1120,419),(1112,387),(1172,447),
                                (1144,685),(1120,685),(1112,653),(1172,713)):
                        expected = (x,y) in bits
                        actual = sample(frame,x,y)
                        require(surface_matches(frame,x,y,expected), f"{name} pixels {x} {y} {actual}")
                        presses = h.value("@"+lower+".presses")
                        require(click(x,y)==(stamp.STAMP if expected else lower), f"{name} hit {x} {y}")
                        require(h.value("@"+lower+".presses")==presses+int(not expected), "Click-through")
                    print("PASS",name,flush=True)

                def move():
                    require(click(1232,425)==position.MOVE,"Move control")

                def brush():
                    return h.value("@atelier-artwork.brush")

                def second(name, down):
                    frame = shot(name)
                    for y in (419,685):
                        for x in (1040,1048,1072):
                            hit = (y==685)==down and x!=1040
                            pixel = sample(frame,x,y)
                            require((pixel==sample(solid,1144,419))==hit,
                                    f"{name} second pixel {x} {y} {pixel}")
                            require((click(x,y)==pair.SECOND)==hit,f"{name} second hit {x} {y}")
                    require(brush()==white,name+" second pigment")
                    print("PASS",name,flush=True)

                h.shot(stage/"home.rgba")
                click(176,80)
                require(h.ask("zone")=="PixelAtelier","Edit")
                ring = {(1120,419),(1112,387)}
                bottom_ring = {(1120,685),(1112,653)}
                if visit:
                    check_shape("restart", bottom_ring)
                    require(brush()==black,"Recall on restart")
                    second("pair-restart",True)
                    click(945,345)
                    require(click(1144,685)==stamp.STAMP,"Solid on restart")
                    click(775,345)
                    require(click(1144,685)==stamp.STAMP and click(1172,713)==lower,
                            "Restamp at lower position")
                    move()
                    require(click(1144,419)==stamp.STAMP and click(1144,685)==lower,"Return to top")
                    second("pair-after-first-edit",True)
                    require(click(890,690)==pair.SOLID and click(1040,685)==pair.SECOND,"Solid 2")
                    require(click(1172,447)==lower,"Solid 2 changed first")
                    # A white cell is ink. Hidden cells from the previous
                    # larger image must not reappear as the stamp shrinks.
                    click(925,455)
                    click(147,303)
                    for size, button in ((32,590),(8,240)):
                        click(button,664)
                        require(h.value("@atelier-artwork.columns")==size,"Resize")
                        click(196+448-224//size,128+448-224//size)
                        click(775,345)
                        require(h.value(label)=="Ink saved",str(size))
                        require(click(1173,448)==stamp.STAMP and click(1111,386)!=stamp.STAMP,
                                "Last cell "+str(size))
                    click(218,610)
                    require(h.value("@atelier-artwork.columns")==7,"Rectangle")
                    click(775,345)
                    require(h.value(label)=="Stamp unchanged","Hidden column counted")
                    click(250,152)
                    click(775,345)
                    require(h.value(label)=="Ink saved" and click(1113,388)==stamp.STAMP,
                            "Rectangular stamp")
                    print("PASS 32, 8, hidden cells and 7x8",flush=True)
                    continue
                click(925,455)
                click(1140,81)
                click(45,303)
                black = brush()
                empty = shot("empty")
                require(click(1144,419)!=stamp.STAMP,"Initial hit")
                require(click(945,345)==stamp.RESET,"Solid control")
                solid = shot("solid")
                require(sample(solid,1144,419)!=sample(empty,1144,419),"Solid pixel")
                require(click(1144,419)==stamp.STAMP,"Solid hit")
                click(775,345)
                require(click(1144,419)==stamp.STAMP,"Blank erased stamp")
                for j in range(16):
                    for i in range(16):
                        if (i,j)==(0,0) or 4 <= ((i-7.5)**2+(j-7.5)**2)**.5 <= 6.5:
                            click(210+i*28,142+j*28)
                for key, path in ((stamp.MAKE,"draft"),(stamp.STAMP,"interaction.region"),("atelier-artwork","frame")):
                    h.tell("deny "+key+" "+path)
                    click(775,345)
                    h.tell("allow")
                    require(h.value(label)=="Stamp unchanged","Partial "+path)
                    require(click(1144,419)==stamp.STAMP,"Lost hit "+path)
                    require(sample(shot("veto"),1144,419)==sample(solid,1144,419),"Lost pixel "+path)
                start=time.monotonic()
                require(click(775,345)==stamp.MAKE,"Stamp control")
                print("Stamp click including settling",time.monotonic()-start,h.value(label),flush=True)
                require(h.value(label)=="Ink saved","Publication")
                click(434,366)
                click(147,303)
                require(brush()!=black,"Second pigment")
                check_shape("ring", ring)
                require(brush()==black and h.value(label)=="Ink recalled","Recall brush")
                for key,path in ((position.MOVE,"copyField"), (position.MOVE,"localField"), (stamp.STAMP,"interaction.region"),
                                 ("atelier-artwork","frame")):
                    h.tell("deny "+key+" "+path)
                    move()
                    h.tell("allow")
                    require(click(1120,419)==stamp.STAMP and click(1120,685)==lower,
                            "Partial move "+path)
                    veto=shot("veto-move")
                    require(sample(veto,1120,419)==sample(solid,1144,419) and
                            surface_matches(veto,1120,685,False),"Moved pixels "+path)
                click(147,303)
                before = brush()
                move()
                require(brush()==before and brush()!=black,"Move changed active brush")
                check_shape("moved",bottom_ring)
                require(brush()==black,"Moved recall failed")
                click(147,303)
                white = brush()
                require(click(760,690)==pair.PAINT,"Stamp 2 control")
                require(h.value("@"+pair.PAINT+".displayName")=="2 saved","Second stamp")
                check_shape("first-after-second",bottom_ring)
                second("pair",False)
                h.tell("deny atelier-artwork frame")
                require(click(989,690)==pair.SHIFT,"Move 2 control")
                h.tell("allow")
                second("pair-veto",False)
                click(989,690)
                check_shape("first-after-move",bottom_ring)
                require(brush()==black,"First pigment lost")
                second("pair-bottom",True)
                click(1140,610)
                require(h.ask("zone")=="SwatchHouse","Save")
            finally:
                require(h.close()==0,"Exit")
        require(not one.renew(root,root),"Unexpected upgrade")


if __name__=="__main__":
    check(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
