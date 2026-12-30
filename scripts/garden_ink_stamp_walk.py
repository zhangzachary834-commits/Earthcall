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
    lower = "test-behind-stamp"
    behind = stamp.palette.object_2d(lower, stamp.X, stamp.Y, stamp.SIDE, stamp.SIDE,
        stamp.STAMP, z=57, properties={"border.visible":stamp.value(False), "presses":stamp.c.number(0)})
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

                def check_shape(name, bits):
                    frame = shot(name)
                    for x,y in ((1142,425),(1114,427),(1104,387),(1179,462)):
                        expected = (x,y) in bits
                        actual = sample(frame,x,y)
                        reference = sample(solid if expected else empty,x,y)
                        require(actual == reference, f"{name} pixels {x} {y} {actual} vs {reference}")
                        presses = h.value("@"+lower+".presses")
                        require(click(x,y)==(stamp.STAMP if expected else lower), f"{name} hit {x} {y}")
                        require(h.value("@"+lower+".presses")==presses+int(not expected), "Click-through")
                    print("PASS",name,flush=True)

                def brush():
                    return h.value("@atelier-artwork.brush")

                h.shot(stage/"home.rgba")
                click(176,80)
                require(h.ask("zone")=="PixelAtelier","Edit")
                ring = {(1114,427),(1104,387)}
                if visit:
                    check_shape("restart", ring)
                    require(brush()==black,"Recall on restart")
                    click(945,345)
                    require(click(1142,425)==stamp.STAMP,"Solid on restart")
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
                        require(click(1181,464)==stamp.STAMP and click(1103,386)!=stamp.STAMP,
                                "Last cell "+str(size))
                    click(218,610)
                    require(h.value("@atelier-artwork.columns")==7,"Rectangle")
                    click(775,345)
                    require(h.value(label)=="Stamp unchanged","Hidden column counted")
                    click(250,152)
                    click(775,345)
                    require(h.value(label)=="Ink saved" and click(1106,388)==stamp.STAMP,
                            "Rectangular stamp")
                    print("PASS 32, 8, hidden cells and 7x8",flush=True)
                    continue
                click(925,455)
                click(1140,81)
                click(45,303)
                black = brush()
                empty = shot("empty")
                require(click(1142,425)!=stamp.STAMP,"Initial hit")
                require(click(945,345)==stamp.RESET,"Solid control")
                solid = shot("solid")
                require(sample(solid,1142,425)!=sample(empty,1142,425),"Solid pixel")
                require(click(1142,425)==stamp.STAMP,"Solid hit")
                click(775,345)
                require(click(1142,425)==stamp.STAMP,"Blank erased stamp")
                for j in range(16):
                    for i in range(16):
                        if (i,j)==(0,0) or 4 <= ((i-7.5)**2+(j-7.5)**2)**.5 <= 6.5:
                            click(210+i*28,142+j*28)
                for key, path in ((stamp.MAKE,"draft"),(stamp.STAMP,"interaction.region"),("atelier-artwork","frame")):
                    h.tell("deny "+key+" "+path)
                    click(775,345)
                    h.tell("allow")
                    require(h.value(label)=="Stamp unchanged","Partial "+path)
                    require(click(1142,425)==stamp.STAMP,"Lost hit "+path)
                    require(sample(shot("veto"),1142,425)==sample(solid,1142,425),"Lost pixel "+path)
                start=time.monotonic()
                require(click(775,345)==stamp.MAKE,"Stamp control")
                print("Stamp click including settling",time.monotonic()-start,h.value(label),flush=True)
                require(h.value(label)=="Ink saved","Publication")
                click(434,366)
                click(147,303)
                require(brush()!=black,"Second pigment")
                check_shape("ring", ring)
                require(brush()==black and h.value(label)=="Ink recalled","Recall brush")
                click(1140,610)
                require(h.ask("zone")=="SwatchHouse","Save")
            finally:
                require(h.close()==0,"Exit")
        require(not one.renew(root,root),"Unexpected upgrade")


if __name__=="__main__":
    check(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
