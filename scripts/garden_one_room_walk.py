"""Zach's Living Ink + Reflow join. Run only on a new copy of the two source rooms.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-27 11:18 PST
"""
from pathlib import Path
import tempfile

import garden_canvas as canvas
import garden_living_ink_walk as walk
import garden_one_room as one


def test(stage, exe):
    root = stage/"data"
    (stage/"saves").mkdir()
    (stage/"AGENTS.md").write_text("Temporary native history trial")
    for name in ("src", "imgui"):
        (stage/name).symlink_to(walk.REPO/name)
    doc = one.room.load(one.g.saved(root, "zones", "PixelAtelier"))
    pages = {p["page"]["v"]: p for o in canvas._easels(doc)
             if "isPainting" in (p := o["authoredProperties"])}
    current = next(o["authoredProperties"]["page"]["v"] for o in canvas._easels(doc)
                   if o["objectID"] == "atelier-artwork")
    def verify(n, step="canvas"):
        p = pages[n]
        expected = p["canvas"]["v"] if step == "canvas" else canvas.snapshot(root, p[step]["v"])
        def read(key):
            return h.value("@atelier-artwork."+key)
        if read("activeWork") != p["paintingKey"]["v"] or read("page") != n:
            raise ValueError(f"Expected page {n}, got {read('page')}")
        if any(read(k) != p[k]["v"] for k in canvas.SIZE):
            raise ValueError("Painting dimensions changed")
        if canvas.read(read("canvas"), 32, 32) != canvas.read(expected, 32, 32):
            raise ValueError(f"Page {n} {step} differs")
        print("PASS", n, step, flush=True)

    for visit in range(2):
        with (stage/f"native-{visit}.log").open("w") as log:
            h = walk.Hand(exe, stage, log)
            try:
                # Exercise the first draw too. WebGPU creates ImGui resources lazily.
                h.shot(stage/"home.rgba")
                h.click(176, 80)
                if h.ask("zone") != "PixelAtelier":
                    raise ValueError("Did not reach the Atelier")
                if visit:
                    verify(current+1)
                    h.click(730, 214)
                verify(current)
                # The dial has a real opening, even within the original bounds.
                h.click(1142, 170)
                verify(current)
                h.click(1120, 132)
                verify(current, "undo")
                h.click(1142, 212)
                verify(current, "undo")
                h.click(1120, 224)
                verify(current)
                h.click(925, 214)
                verify(current+1)
                h.click(1120, 132)
                verify(current+1, "undo")
                h.click(1120, 224)
                verify(current+1)
                h.shot(stage/f"texture-{visit}.rgba")
                h.click(1140, 610)
                if h.ask("zone") != "SwatchHouse":
                    raise ValueError("Save & Home failed")
            finally:
                status = h.close()
                if status:
                    raise ValueError(f"Native room exited {status}")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir=one.living.ROOMS) as folder:
        stage = Path(folder).resolve()
        one.begin(stage/"data")
        test(stage, walk.build(stage/"probe"))
