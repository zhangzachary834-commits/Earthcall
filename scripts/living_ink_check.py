"""Does the GPU show the heat equation? Test only; it reads no save and writes only where it is told.

    python3 scripts/living_ink_check.py PIXELS FOLDER

PIXELS is the program built from scratch/probes/living_ink_pixels.cpp (the production Screen verb, drawn
into a texture with no window). Eighty marks are drawn at several moments, on the turning paper, and again
with no ink. The ink alone darkens the paper by  painted / blank , and that is compared with the solution
written out separately in plain Python (living_ink_picture.closed_form).

Claude Code / Claude Opus 5.6 / 2026-12-24.
"""
import json
import math
from pathlib import Path
import random
import subprocess
import sys

import living_ink_picture as p

WIDTH, HEIGHT, SPIN, LEAN = 960, 540, 0.8, 0.2
TIMES = (2.0, 1.1, 3.5, 15.0, 60.0)                     # out of order on purpose: any moment can be asked for


def scene():
    """Ten strokes, one in each pool, as a hand would lay them."""
    pools, t = [], 1.0
    for k in range(p.POOLS):
        marks, last = [], None
        for i in range(p.EACH + 1):
            a, r = i*.42 + k*math.tau/p.POOLS, (.08 + .035*i)/p.GRAIN
            here = r*math.cos(a), r*math.sin(a)
            if last:
                marks.append(p.drawn(*last, *here, t, p.WIDTHS[k % 3]/p.GRAIN))
                t += .03
            last = here
        pools.append((list(p.INKS.values())[k % len(p.INKS)], marks))
    return pools


def main(program, folder):
    folder, shown = Path(folder), {}
    pools = scene()
    for name, held in (("painted", [p.pool(*x)[0] for x in pools]), ("blank", [])):
        shape, _ = p.canvas(held, spin=SPIN, lean=LEAN)
        (folder/f"{name}.json").write_text(json.dumps(shape))
        subprocess.run([program, folder/f"{name}.json", str(WIDTH), str(HEIGHT), "0", folder/f"{name}.rgba", *map(str, TIMES)],
                       check=True, stdout=subprocess.DEVNULL)
        shown[name] = (folder/f"{name}.rgba").read_bytes()
    r, worst, inked, count = random.Random(1), 0.0, 0, 0
    for k, t in enumerate(TIMES):
        for _ in range(1500):
            x, y = r.randrange(int(p.LEFT*HEIGHT) + 1, WIDTH), r.randrange(int((1 - p.BELOW)*HEIGHT) - 1)
            at = ((k*HEIGHT + y)*WIDTH + x)*4
            want = p.closed_form(pools, *p.place(x + .5, y + .5, WIDTH, HEIGHT, t, SPIN, LEAN), t)
            painted, blank = shown["painted"][at:at + 3], shown["blank"][at:at + 3]
            worst = max(worst, *(abs(a - b*w) for a, b, w in zip(painted, blank, want)))
            inked += min(want) < .95
            count += 1
    print(f"{count} pixels at {len(TIMES)} moments, {inked} of them inked: worst difference {worst:.2f} of 255 levels")
    if worst > 1.5 or inked < count/10:                 # each picture is rounded to a whole level, so 1 is exact
        raise SystemExit("FAILED: the pixels do not follow the heat equation")
    print("The pixels follow the heat equation to the last level a screen can show.")


if __name__ == "__main__":
    main(*sys.argv[1:])
