"""Exercise the painted edge and picked edge on a disposable room with default Mosaic seats.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 14:21 PST.
"""
import argparse
from pathlib import Path
import tempfile

import garden_closeup_walk as browser
import garden_mosaic as mosaic
import garden_mosaic_pages as pages
import garden_one_room as one
from garden_closeup_walk import require


def check(stage, exe):
    root = stage/"data"
    one.renew(one.living.ROOMS/one.EDITION/"data", root)
    before = one.room.inventory(root)
    require(not one.renew(root, root) and before == one.room.inventory(root), "Repeated upgrade")
    browser.setup(stage)
    key = one.room.load(root/mosaic.RECORD)["roster"][0]
    for visit in range(2):
        with (stage/f"size-{visit}.log").open("w") as log:
            h = browser.walk.Hand(exe, stage, log)
            try:
                def read(prop):
                    return h.value("@"+key+"."+prop)

                def shape(w, height, *, orbit=False):
                    x, y = mosaic.layouts.bearings(0)[:2] if orbit else (read("seatX"), read("seatY"))
                    actual = tuple(map(read, ("x2D", "y2D", "shape.width2D", "shape.height2D")))
                    require(actual == (x+(42-w)/2, y+(42-height)/2, w, height), str(actual))

                def hit(x, y, expected):
                    h.click(x, y)
                    require((h.value("@interaction-channel.hoveredId") == key) == expected,
                            f"Unexpected target at {x},{y}")

                def sample(name, x, y):
                    file = stage/(name+".rgba")
                    w, height = h.shot(file)
                    require((w, height) == (2560, 1440), "Unexpected framebuffer size")
                    start = 4*(2*y*w+2*x)
                    return file.read_bytes()[start:start+3]

                h.shot(stage/"home.rgba")
                h.click(176, 80)
                require(h.ask("zone") == "PixelAtelier", "Edit Painting")
                if visit:
                    shape(42, 24)
                    require(sample("restored", 45, 286) == outside, "Old edge returned")
                    hit(45, 286, False)
                    hit(45, 303, True)
                    h.click(96, 653)
                    shape(24, 42)
                    hit(28, 303, False)
                    hit(45, 303, True)
                    h.click(147, 653)
                    shape(42, 42)
                    require(one.garden_canvas.read(h.value("@atelier-artwork.canvas"), 32, 32) == canvas,
                            "Geometry changed the painting")
                    print("PASS saved horizontal, vertical and round forms and native picks")
                    continue

                h.click(1140, 81)
                require(h.value(pages.PAGE) == "1" and (read("seatX"), read("seatY")) == (24, 282),
                        "Requires the default seat fixture")
                canvas = one.garden_canvas.read(h.value("@atelier-artwork.canvas"), 32, 32)
                inside = sample("round", 45, 286)
                hit(45, 286, True)
                h.click(96, 694)
                h.click(45, 303)
                for _ in range(4):
                    h.click(511, 28)
                shape(42, 24)
                h.shot(stage/"selected.rgba")
                h.click(238, 28)
                shape(36, 24)
                h.tell("deny "+key+" seatH")
                h.click(420, 28)
                shape(36, 24)
                h.tell("allow")
                h.click(420, 28)
                shape(42, 42)
                h.click(329, 28)
                h.click(602, 28)
                shape(42, 42)
                for _ in range(3):
                    h.click(511, 28)
                h.click(96, 403)
                shape(42, 24)
                require((read("seatX"), read("seatY")) == (75, 382), "Move failed")
                h.click(96, 403)
                h.click(45, 303)
                h.click(96, 694)
                shape(42, 24)
                outside = sample("oval", 45, 286)
                require(outside != inside, "Formerly filled pixel did not clear")
                hit(45, 286, False)
                hit(45, 303, True)
                print("PASS bounds, refused Reset, retry, move and former edge pass-through")

                h.click(861, 81)
                shape(42, 42, orbit=True)
                h.click(1140, 81)
                shape(42, 24)
                h.tell("deny garden-orbit-12 seatH")
                h.click(96, 653)
                require(h.value(pages.PAGE) == "1", "Denied size switched the page")
                shape(42, 24)
                h.tell("allow")
                h.click(96, 653)
                shape(42, 42)
                h.click(96, 694)
                h.click(45, 303)
                for _ in range(3):
                    h.click(238, 28)
                h.click(96, 694)
                shape(24, 42)
                h.click(45, 653)
                shape(42, 24)
                h.click(1140, 610)
                require(h.ask("zone") == "SwatchHouse", "Save")
                print("PASS Orbit restoration, late size veto and independent pages")
            finally:
                require(h.close() == 0, "Native exit")
        if visit == 0:
            log_text = (stage/"size-0.log").read_text()
            for stone in (key, "garden-orbit-12"):
                require(any(stone+".seatH" in line and "Access Denied" in line
                            for line in log_text.splitlines()), "Missing size veto "+stone)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--probe", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(dir=one.living.ROOMS) as work:
        stage = Path(work).resolve()
        check(stage, args.probe.resolve() if args.probe else browser.walk.build(stage/"probe"))
