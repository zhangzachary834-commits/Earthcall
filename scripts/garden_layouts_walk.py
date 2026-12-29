"""Native switching, refusal and persistence on a copy of Zach's continuing room.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 01:54 PST.
"""
import argparse
from pathlib import Path
import tempfile

import garden_closeup_walk as browser
import garden_layouts as layouts
import garden_one_room as one
from garden_closeup_walk import require


def check(stage, exe):
    root = stage/"data"
    one.renew(one.living.ROOMS/one.EDITION/"data", root)
    before = one.room.inventory(root)
    require(not one.renew(root, root) and before == one.room.inventory(root), "Reapplied upgrade")
    browser.setup(stage)
    slots = one.room.load(root/layouts.RECORD)["slots"]
    for visit in range(2):
        with (stage/f"palette-{visit}.log").open("w") as log:
            h = browser.walk.Hand(exe, stage, log)
            try:
                def read(key):
                    return h.value("@"+key)
                def ink(key="atelier-chip.color"):
                    return h.ask("read @"+key)
                def pixels():
                    return one.garden_canvas.read(read("atelier-artwork.canvas"), 32, 32)
                def style(name):
                    h.click({"Leaves":745, "Orbit":861, "Nibs":977}[name], 81)
                    require(h.value(layouts.STYLE) == name, name)
                    for group, first in (("Leaves", slots[0]), ("Nibs", "garden-nibs-0"), ("Orbit", "garden-orbit-0")):
                        require((read(first+".x2D") >= 0) == (name == group), "Stale "+group)
                h.shot(stage/"home.rgba")
                h.click(176, 80)
                require(h.ask("zone") == "PixelAtelier", "Edit painting")
                if visit:
                    require(h.value(layouts.STYLE) == "Orbit", "Arrangement lost")
                    h.click(143, 334)
                    require(ink() == sampled, "Restored stone")
                    require(pixels() == painted, "Canvas changed")
                    print("PASS arrangement, pigment and canvas on restart")
                    continue
                style("Leaves")
                h.click(55, 45)
                h.click(55, 694)
                canvas = pixels()
                style("Orbit")
                h.shot(stage/"orbit.rgba")
                h.click(96, 307)
                require(ink() == ink(slots[0]+".swatchColor"), "First stone")
                h.click(96, 361)
                require(read("interaction-channel.hoveredId") == "", "Guide intercepted")
                h.click(143, 334)
                old = ink()
                require(old == ink(slots[2]+".swatchColor"), "Second stone")
                h.click(65, 98)
                sampled = ink()
                require(sampled != old, "Choose another spectrum color")
                h.click(55, 253)
                h.tell("deny "+slots[2]+" swatchColor")
                h.click(143, 334)
                require(ink(slots[2]+".swatchColor") == old and h.value(layouts.PANEL+"armed"),
                        "Refused write consumed Set slot")
                h.tell("allow")
                h.click(143, 334)
                require(ink(slots[2]+".swatchColor") == sampled and not h.value(layouts.PANEL+"armed"),
                        "Retry failed")
                print("PASS compass pass-through, refusal and retry")
                style("Nibs")
                h.shot(stage/"nibs.rgba")
                h.click(227, 25)
                h.click(264, 48)
                require(ink() == ink(slots[0]+".swatchColor"), "Empty nib corner selected ink")
                h.click(293, 25)
                require(ink() == sampled, "Nib sees same pigment")
                h.click(125, 45)
                require(read("garden-nibs-2.x2D") == 328, "Insertion")
                h.click(125, 694)
                h.click(55, 45)
                require(read("garden-nibs-2.x2D") == 328 and read("garden-nibs-1.x2D") < 0,
                        "Fixed lost the gap")
                h.click(55, 694)
                require(read("garden-nibs-2.x2D") == 262, "Flow kept the gap")
                style("Leaves")
                h.click(57, 304)
                h.click(132, 304)
                require(ink() == sampled, "Leaf sees same pigment")
                style("Orbit")
                require(pixels() == canvas, "Switch altered canvas")
                h.click(218, 145)
                painted = pixels()
                require(painted != canvas, "Choose a different corner pigment for this fixture")
                style("Nibs")
                h.click(1120, 132)
                require(pixels() == canvas, "Nibs undo")
                style("Leaves")
                h.click(1120, 224)
                require(pixels() == painted, "Leaves redo")
                style("Orbit")
                print("PASS Orbit stroke, Nibs undo and Leaves redo")
                h.click(1140, 610)
                require(h.ask("zone") == "SwatchHouse", "Save")
                print("PASS three views, nib corner, insertion, Fixed and Flow")
            finally:
                require(h.close() == 0, "Native exit")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--probe", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(dir=one.living.ROOMS) as work:
        stage = Path(work).resolve()
        check(stage, args.probe.resolve() if args.probe else browser.walk.build(stage/"probe"))
