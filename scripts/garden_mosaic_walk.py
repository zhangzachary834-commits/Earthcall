"""Zach's native Mosaic check. Move pigments only in a disposable continuing room.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 02:30 PST.
"""
import argparse
from pathlib import Path
import tempfile

import garden_closeup_walk as browser
import garden_mosaic as mosaic
import garden_one_room as one
from garden_closeup_walk import require


def check(stage, exe):
    root = stage/"data"
    one.renew(one.living.ROOMS/one.EDITION/"data", root)
    before = one.room.inventory(root)
    require(not one.renew(root, root) and before == one.room.inventory(root), "Upgrade repeated")
    browser.setup(stage)
    keys = one.room.load(root/mosaic.RECORD)["roster"]
    slots = one.room.load(root/mosaic.layouts.RECORD)["slots"]
    for visit in range(2):
        with (stage/f"mosaic-{visit}.log").open("w") as log:
            h = browser.walk.Hand(exe, stage, log)
            try:
                def xy(key, axes=("x2D", "y2D")):
                    return tuple(h.value("@"+key+"."+axis) for axis in axes)
                def seats():
                    return [xy(key, ("seatX", "seatY")) for key in keys]
                def click(point):
                    h.click(point[0]+21, point[1]+21)
                def pixels():
                    return one.garden_canvas.read(h.value("@atelier-artwork.canvas"), 32, 32)
                def chip():
                    return h.ask("read @atelier-chip.color")
                h.shot(stage/"home.rgba")
                h.click(176, 80)
                require(h.ask("zone") == "PixelAtelier", "Edit Painting")
                if visit:
                    require(h.value(mosaic.STYLE) == "Mosaic" and seats() == moved, "Lost seats")
                    require(xy(keys[0]) == dest and pixels() == canvas, "Lost layout or painting")
                    click(dest)
                    require(chip() == sampled, "Restored pigment")
                    print("PASS restart, 13 saved seats and restored pigment")
                    continue

                h.click(1140, 81)
                h.click(55, 45)  # Take the optional pigment out of painting mode.
                h.click(96, 694)
                require(h.value(mosaic.STATE+"editing"), "Arrange")
                initial, brush, canvas = seats(), chip(), pixels()
                require(len(set(initial)) == 13 and [xy(k) for k in keys] == initial, "Missing stone")
                dest = next(mosaic.seat(i) for i in reversed(range(21))
                            if mosaic.seat(i) not in initial and
                            all(a != b for a, b in zip(initial[0], mosaic.seat(i))))
                click(initial[0])
                require(xy(mosaic.HALO) == initial[0], "Missing focus ring")
                h.shot(stage/"selection.rgba")
                click(initial[1])
                require(seats() == initial and xy(mosaic.HALO) == initial[1], "Occupied seat displaced")
                click(initial[0])
                h.tell("deny "+keys[0]+" seatY")
                click(dest)
                require(seats() == initial and xy(keys[0]) == initial[0] and
                        h.value(mosaic.STATE+"moving") == keys[0], "Denied seat left a partial move")
                h.tell("allow")
                click(dest)
                moved = [dest, *initial[1:]]
                require(seats() == moved and xy(keys[0]) == dest and xy(mosaic.HALO)[0] < 0, "Retry")
                require(chip() == brush and pixels() == canvas, "Arrangement painted")
                print("PASS selection, occupied seat, denied Y, retry and unchanged brush and canvas")
                h.click(96, 694)
                require(not h.value(mosaic.STATE+"editing") and xy(keys[1])[0] < 0, "Hidden pigment")
                h.click(65, 98)
                sampled = chip()
                h.click(55, 253)
                click(dest)
                require(h.ask("read @"+slots[0]+".swatchColor") == sampled, "Set slot")
                h.click(861, 81)
                require(xy(keys[0]) == mosaic.layouts.bearings(0)[:2], "Orbit changed")
                h.click(745, 81)
                h.click(132, 304)
                h.click(57, 304)
                require(chip() == sampled, "Leaves pigment differs")
                h.click(1140, 81)
                require(xy(keys[0]) == dest and seats() == moved, "Changed across layout switch")
                h.click(1140, 610)
                require(h.ask("zone") == "SwatchHouse", "Save")
                print("PASS hidden pigment, editing shared ink and round trip through Orbit and Leaves")
            finally:
                require(h.close() == 0, "Native exit")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--probe", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(dir=one.living.ROOMS) as work:
        stage = Path(work).resolve()
        check(stage, args.probe.resolve() if args.probe else browser.walk.build(stage/"probe"))
