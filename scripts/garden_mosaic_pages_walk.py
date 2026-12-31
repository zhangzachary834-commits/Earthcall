"""Check Zach's three Mosaic pages, refusal and restart on a disposable One Room.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 03:32 PST.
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
    roster = one.room.load(root/mosaic.RECORD)["roster"]
    for visit in range(2):
        with (stage/f"pages-{visit}.log").open("w") as log:
            h = browser.walk.Hand(exe, stage, log)
            try:
                def seats(page=""):
                    return [tuple(h.value("@"+key+".seat"+page+a) for a in "XY") for key in roster]

                def click(point):
                    h.click(point[0]+21, point[1]+21)

                def page(n):
                    h.click(45+51*(n-1), 653)

                def verify(n, expected):
                    require(h.value(pages.PAGE) == str(n) and seats() == expected, "Layout "+str(n))
                    for key in pages.PAGES:
                        label = "<"+key+">" if int(key) == n else key
                        require(h.value("@"+pages.button(key)+".displayName") == label, "Wrong page marker")

                def pixels():
                    return one.garden_canvas.read(h.value("@atelier-artwork.canvas"), 32, 32)

                h.shot(stage/"home.rgba")
                h.click(176, 80)
                require(h.ask("zone") == "PixelAtelier", "Edit painting")
                if visit:
                    verify(3, third)
                    for n, expected in ((1, first), (2, second), (3, third)):
                        page(n)
                        verify(n, expected)
                    require(pixels() == canvas, "Changed canvas")
                    print("PASS all three arrangements, active label and painting after restart")
                    continue

                h.click(1140, 81)
                require(h.value(pages.PAGE) == "1", "Requires the pre-page fixture")
                h.click(96, 694)
                require(h.value(mosaic.STATE+"editing"), "Arrange")
                original = seats()
                canvas = pixels()
                brush = h.ask("read @atelier-chip.color")
                gaps = [mosaic.seat(i) for i in range(21) if mosaic.seat(i) not in original]
                first, second, third = (list(original) for _ in range(3))
                first[0], second[1], third[2] = gaps[:3]
                click(original[0])
                click(first[0])
                verify(1, first)
                click(first[0])
                for denied in ("seat1Y", "seatY"):
                    h.tell("deny "+roster[-1]+" "+denied)
                    page(2)
                    verify(1, first)
                    require(seats("1") == (original if denied == "seat1Y" else first), "Partial backup")
                    require(h.value(mosaic.STATE+"moving") == roster[0], "Lost pending selection")
                    h.tell("allow")
                page(2)
                verify(2, original)
                require(h.value(mosaic.STATE+"moving") == "", "Selection leaked across pages")
                print("PASS late backup and publication vetoes, selection and retry")
                click(original[1])
                click(second[1])
                verify(2, second)
                page(3)
                verify(3, original)
                click(original[2])
                click(third[2])
                verify(3, third)
                h.shot(stage/"third.rgba")
                h.click(96, 694)
                for n, expected in ((2, second), (1, first), (3, third)):
                    page(n)
                    verify(n, expected)
                require(h.ask("read @atelier-chip.color") == brush and pixels() == canvas, "Page painted")
                h.click(55, 253)
                require(h.value("@"+pages.button("1")+".x2D") < 0, "Selector covers Cancel change")
                h.click(96, 653)
                require(not h.value(mosaic.PANEL+"armed"), "Cancel change unavailable")
                verify(3, third)
                h.click(1140, 610)
                require(h.ask("zone") == "SwatchHouse", "Save")
                print("PASS six directed switches, unchanged brush and painting, Cancel change")
            finally:
                require(h.close() == 0, "Native exit")
        if visit == 0:
            log_text = (stage/"pages-0.log").read_text()
            for prop in ("seat1Y", "seatY"):
                require(any(roster[-1]+"."+prop in line and "Access Denied" in line
                            for line in log_text.splitlines()), "Missing veto evidence for "+prop)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--probe", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(dir=one.living.ROOMS) as work:
        stage = Path(work).resolve()
        check(stage, args.probe.resolve() if args.probe else browser.walk.build(stage/"probe"))
