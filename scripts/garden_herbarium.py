"""Native Herbarium experiment for Zach. Only build in a new isolated room.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-26 15:51 PST
"""
import base64
import json
import operator
from pathlib import Path
import tempfile

import garden_continuity as room
import garden_palette as palette
from author_merry_dancers import mul, piecewise, sub, v

REPO = Path(__file__).resolve().parents[1]
LAB = REPO/"scratch/capture-verification"
SOURCE = LAB/"garden-room-radiance-v1/data"
AGENT = "Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-26 15:51 PST"


def leaf(u, y, left, *, symbolic=False):
    """One implicit inequality, lowered to OntoMath and sampled for the plate.
    This is a sign field, not Euclidean distance. Zero follows the two margins.
    """
    minus, times = (sub, mul) if symbolic else (operator.sub, operator.mul)
    x = minus(1., u) if left else u
    offset = minus(y, minus(.74, times(.48, x)))
    half = times(1.55, times(x, minus(1., x)))
    return minus(times(offset, offset), times(half, half))


def plate(w, h, left):
    raw = bytearray()
    for j in range(h):
        for i in range(w):
            u, y = (i+.5)/w, (j+.5)/h
            x = 1-u if left else u
            d = leaf(u, y, left)
            offset = y-(.74-.48*x)
            vein = abs(offset)
            ribs = abs((x-.34*vein+.08) % .16-.08)
            shade = 255 if offset < 0 else 224
            if ribs < .009 and .18 < x < .91:
                shade = 160
            if d > -.014 or vein < .016:
                shade = 97
            raw.extend((shade, shade, shade, 255 if d <= 0 else 0))
    return dict(width=w, height=h, pixelsB64=base64.b64encode(raw).decode())


def vine(doc):
    """A narrow inlaid stem. Both possible attachment heights remain when a leaf moves."""
    key = "herbarium-stem"
    if any(o["objectID"] == key for o in doc["world"]["objects"]):
        raise ValueError("Stem already present")
    pixels = bytearray()
    for row in range(720):
        y = (row+.5)/2 + 273
        # The plate extends 6 points either side of the two-column gutter.
        for col in range(24):
            x = (col+.5)/2-6
            r = abs(x)
            dy = (y-282) % 49
            joint = min(abs(dy-h) for h in (45*.26, 45*.74))
            color = (0, 0, 0, 0)
            if r < 1.25 or joint < .85 and r < 4:
                color = (70, 68, 33, 255)
            if r < .5 or joint < .35 and r < 4:
                color = (226, 181, 90, 255)
            if r + abs(dy-22) * .56 < 2.6 or r + min(y-273,633-y)*.45 < 3:
                color = (242, 188, 82, 255)
            pixels.extend(color)
    mat = palette.material(key)
    mat.update(faceTextures=[dict(width=24, height=720, pixelsB64=base64.b64encode(pixels).decode())],
               authors=[palette.AUTHOR], injected_by=AGENT)
    stem = palette.object_2d(key, 90, 273, 12, 360, key, z=57, properties={
        "pickPriority": dict(t="double", v=-1.), "border.visible": palette.value(False)})
    stem.update(authors=[palette.AUTHOR], injected_by=AGENT)
    doc["materials"].append(mat)
    doc["world"]["objects"].append(stem)


def prepare(source, destination):
    layouts = json.loads((REPO/"scripts/garden_live_layout.json").read_text())
    if destination.exists() or destination.is_symlink():
        raise ValueError("Only seed a fresh Herbarium room")
    with tempfile.TemporaryDirectory(dir=destination.parent) as draft:
        root = Path(draft).resolve()/"copy"
        populate(source, root, layouts)
        root.rename(destination)


def populate(source, root, layouts):
    order = layouts["PixelAtelier"]["order"]

    def silhouette(key, x, y, w, h):
        # Orientation follows identity during reflow.
        left = x == palette.BAYS[palette.PIXEL][0]
        field = leaf(v("u"), v("v"), left, symbolic=True)
        region = dict(t="scalar_field", v=dict(mode="AST", astDefinition=piecewise(field)))
        return region, plate(2*w, 2*h, left)

    palette.prepare(source, root, layouts, silhouettes={palette.PIXEL: silhouette})
    path, = (root/"zones/PixelAtelier").glob("zone.*")
    doc = room.load(path)
    vine(doc)
    room.store(path, doc)
    room.store(root/"herbarium.json", dict(authors=[palette.AUTHOR], injected_by=AGENT, controls=order))


def verify(stage, exe):
    import garden_living_ink_walk as walk

    def check(ok, what):
        if not ok:
            raise RuntimeError(what)
        print("PASS", what, flush=True)

    def color(path):
        rgb = hand.ask("read @"+path)
        return tuple(rgb[k] for k in "xyz")

    def shot(name):
        path = stage/(name+".rgba")
        w, h = hand.shot(path)
        raw = path.read_bytes()
        check(len(raw) == w*h*4 and w == 2560 and h == 1440, name+" readback")
        def pixel(x, y):
            i = 4*(2*y*w+2*x)
            return tuple(raw[i:i+3])
        return pixel

    moss = "palette-pixelatelier-extra-moss.swatchColor"
    chip = "atelier-chip.color"
    for visit in range(2):
        with (stage/f"visit-{visit}.log").open("w") as log:
            hand = walk.Hand(exe, stage, log)
            try:
                click = hand.click
                click(176, 80)
                check(hand.ask("zone") == "PixelAtelier", "enter Pixel Atelier")
                if visit:
                    check(color(moss) == sampled, "edited moss persists")
                    check(hand.value("@palette-pixelatelier-extra-moss.x2D") < 0, "withdrawal persists")
                    click(125, 45)
                    click(57, 304)
                    click(100, 284)
                    check(color(chip) == black, "restored corner misses")
                    click(132, 304)
                    check(color(chip) == sampled, "restored center recalls changed ink")
                    after = shot("returned")
                    check(after(132, 298) == painted(132, 298), "plate tint survives restart")
                    check(after(218, 145) == stroke(218, 145), "painted cell survives restart")
                    continue
                click(57, 304)
                black = color("atelier-ink-0.swatchColor")
                white = color("atelier-ink-1.swatchColor")
                click(96, 304)
                check(hand.value("@interaction-channel.hoveredId") == "", "stem does not intercept")
                click(100, 284)
                check(color(chip) == black != white, "transparent corner ignores click")
                click(132, 304)
                check(color(chip) == white, "white center selects")
                initial = shot("herbarium")
                check(min(initial(132, 298)) > 210 and max(initial(57, 298)) < 60, "distinct native pigments")
                click(125, 45)
                click(132, 304)
                check(color(chip) == color(moss) != white, "moss inserted")
                click(57, 353)
                check(color(chip) == white, "white moved to row two")
                click(65, 98)
                sampled = color(chip)
                check(sampled != color(moss), "spectrum provides different ink")
                click(55, 253)
                click(132, 304)
                check(color(moss) == sampled, "Set slot writes moss")
                painted = shot("recolored")
                r, g, b = painted(132, 298)
                check(g > r and g > b and painted(100, 284) == initial(100, 284),
                      "changed pigment preserves transparent corner")
                click(218, 145)
                stroke = shot("stroke")
                check(stroke(218, 145)[1] > 230 and stroke(218, 145) != painted(218, 145),
                      "changed leaf paints the canvas")
                click(125, 694)
                click(55, 45)
                click(57, 304)
                click(132, 304)
                check(color(chip) == black and hand.value("@atelier-ink-1.x2D") == 22,
                      "Fixed keeps empty place")
                click(55, 694)
                click(132, 304)
                check(color(chip) == white, "Flow closes gap")
                click(1140, 610)
                check(hand.ask("zone") == "SwatchHouse", "Save & Home")
            finally:
                if hand.close():
                    raise RuntimeError("Native host failed, see "+str(log.name))


if __name__ == "__main__":
    # Verification always builds a new hand and paints on another throwaway copy.
    import garden_living_ink_walk as walk

    with tempfile.TemporaryDirectory(dir=LAB, prefix="verify-herbarium-") as work:
        trial = Path(work).resolve()
        prepare(SOURCE, trial/"data")
        (trial/"saves").mkdir()
        (trial/"AGENTS.md").write_text("Disposable Herbarium verification")
        for name in ("src", "imgui"):
            (trial/name).symlink_to(REPO/name)
        verify(trial, walk.build(trial/"probe"))
