"""Native painted hit testing, in a fresh directory with default Mosaic seats.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 14:57 PST.
"""
import base64
from pathlib import Path
import sys
import garden_closeup_walk as browser
import garden_one_room as one
import garden_stencil as stencil
from garden_closeup_walk import require


def check_surface():
    require(stencil.surface([[False]]) is None, "Blank stencil")
    for w, h in ((1, 1), (8, 16), (31, 32), (32, 32)):
        rows = [[(i+j)%2 == 0 for i in range(w)] for j in range(h)]
        region, plate = stencil.surface(rows)
        side = plate["width"]
        require(side == plate["height"] and side%w == side%h == 0, "Resampling")
        alpha = base64.b64decode(plate["pixelsB64"])[3::4]
        require(len(alpha) == side**2 and region["t"] == "scalar_field", "Incomplete surface")
        for j, row in enumerate(rows):
            for i, painted in enumerate(row):
                require(alpha[(j*side//h)*side+i*side//w] == 255*painted, "Alpha")


def check(stage, exe):
    check_surface()
    root = stage/"data"
    one.renew(one.living.ROOMS/one.EDITION/"data", root)
    browser.setup(stage)
    key = "garden-orbit-0"
    for visit in range(3):
        with (stage/f"walk-{visit}.log").open("w") as log:
            h = browser.walk.Hand(exe, stage, log)
            try:
                def select(x, y):
                    h.click(x, y)
                    return h.value("@interaction-channel.hoveredId")
                h.shot(stage/"home.rgba")
                h.click(176, 80)
                require(h.ask("zone") == "PixelAtelier", "Edit")
                h.click(1140, 81)
                if visit == 0:
                    require(select(925, 455) == "atelier-new", "New")
                    require([h.value("@atelier-artwork."+a) for a in stencil.canvas.SIZE] == [16, 16], "Default size")
                    h.shot(stage/"new.rgba")
                    require(select(45, 303) == key, "Choose black")
                    h.click(96, 694)
                    h.click(45, 303)
                    h.click(710, 28)
                    require(h.value("@garden-stencil-status.displayName") == "Blank painting", "Blank")
                    require(h.value("@"+key+".stencilSource") == "", "Empty shape published")
                    h.click(96, 694)
                    for j in range(16):
                        for i in range(16):
                            if (i == 0 and j == 0) or (4 <= ((i-7.5)**2+(j-7.5)**2)**.5 <= 6.5):
                                h.click(210+i*28, 142+j*28, 1)
                    h.click(96, 694)
                    h.click(45, 303)
                    h.tell("deny "+stencil.CUT+" imprint")
                    require(select(710, 28) == stencil.CUT, "Cut")
                    require(h.value("@garden-stencil-status.displayName") == "Blank painting", "Partial Cut")
                    require(h.value("@"+key+".stencilSource") == "", "Partial source")
                    h.tell("allow")
                    status = "@garden-stencil-status.displayName"
                    for path in ("interaction.region", "stencilSource", "face.0.resolution"):
                        h.tell("deny "+key+" "+path)
                        h.click(710, 28)
                        require(h.value(status) == "Shape refused", "Missing refusal "+path)
                        h.tell("allow")
                        require(h.value("@"+key+".stencilSource") == "", "Partial receipt")
                        h.click(96, 694)
                        h.shot(stage/"refused.rgba")
                        require(select(45, 303) == key and select(25, 283) != key, "Partial hit")
                        h.click(96, 694)
                        h.click(45, 303)
                    h.click(710, 28)
                    require(h.value(status) == "Shape applied", "Live Cut")
                    h.shot(stage/"cut.rgba")
                    require(h.value(stencil.QUEUE+"liveTarget") == key, "Cut request")
                    h.click(96, 694)
                    h.shot(stage/"live.rgba")
                    for name, hollow in (("refused", False), ("live", True)):
                        frame = (stage/(name+".rgba")).read_bytes()
                        offset = 8*(303*2560+45)
                        require((max(frame[offset:offset+3]) > 100) == hollow, name+" pixels")
                    require(select(45, 303) != key, "Live hole")
                    require(select(25, 283) == key, "Live dot")
                    h.click(96, 694)
                    second = select(147, 303)
                    require(second and second.startswith("garden-orbit-") and second != key, "Second pigment")
                    h.click(710, 28)
                    require(h.value("@"+second+".stencilSource"), "Second receipt")
                    h.click(96, 694)
                    require(select(147, 303) != second and select(135, 303) == second, "Second shape")
                    h.click(434, 366)
                else:
                    h.shot(stage/f"stone-{visit}.rgba")
                    painting = stencil.canvas.read(h.value("@atelier-artwork.canvas"), 16, 16)
                    require(painting[8][8] != stencil.canvas.PAPER, "Post-Cut stroke lost")
                    pixels = (stage/f"stone-{visit}.rgba").read_bytes()
                    require(len(pixels) == 2560*1440*4, "Framebuffer")

                    def rgb(x, y):
                        start = 8*(y*2560+x)
                        return pixels[start:start+3]
                    require((max(rgb(45, 303))>100) == (visit == 1) and max(rgb(33, 303))<100, "Rendered hole")
                    require((max(rgb(25, 283))<100) == (visit == 1), "Rendered corner")
                    for x, y, expected in [(45, 303, visit == 2), (33, 303, True), (25, 283, visit == 1)]:
                        who = select(x, y)
                        print(x, y, who, flush=True)
                        require((who == key) == expected, "Hit")
                    require(select(147, 303) != second and select(135, 303) == second, "Independent shape")
                    if visit == 1:
                        h.click(96, 694)
                        h.click(33, 303)
                        require(select(830, 28) == "garden-stencil-round", "Round")
                        require(h.value("@garden-stencil-status.displayName") == "Round restored", "Round receipt")
                        h.click(96, 694)
                        require(select(45, 303) == key and select(25, 283) != key, "Live Round")
                h.click(1140, 610)
                require(h.ask("zone") == "SwatchHouse", "Save")
            finally:
                require(h.close() == 0, "Exit")
        if visit == 0:
            require("imprint (Access Denied)" in (stage/"walk-0.log").read_text(), "Missing veto")
        if visit < 2:
            require(not one.renew(root, root), "Unexpected offline work")
            require(not one.renew(root, root), "Duplicate")


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
