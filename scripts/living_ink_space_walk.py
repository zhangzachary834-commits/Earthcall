"""Paint on Living Ink's folded sheet with a simulated hand. Test only; the data home is never opened.

    python3 scripts/living_ink_space_walk.py HAND [FOLDER]

HAND is the program built from scratch/probes/screen_hand.cpp, as for living_ink_walk.py. What the engine draws and
where its Laws put the ink are both held against living_ink_space's plain-Python mathematics, which shares none of
the engine's arithmetic. FOLDER, if given, receives the pictures as raw 1280x720 RGBA.

Claude Code / Claude Opus 5.6 / 2026-12-26.
"""
import json
import math
from pathlib import Path
import sys
import tempfile

import living_ink as ink
import living_ink_picture as p
import living_ink_space as space
from living_ink_walk import H, W, WIDE, Hand

RIGHT = WIDE - p.LEFT/2
LEAF = WIDE - p.LEAF_AT, p.TIME_AT


def look(tree, path):
    for step in path.strip(".").split("."):
        tree = tree[int(step)] if isinstance(tree, list) else tree[step]
    return tree


class Folder(Hand):
    PLACES = space.canvas()[1]

    def page(self):
        """The painting on the folded sheet, and what the picture itself says its space and water are."""
        page, inside, marks = self.read("mirror")["v"], space.pool()[1], p.located(space.mark())[1]
        held = []
        for slot in self.PLACES["pools"]:
            pool = look(page, slot)
            made = [{k: look(pool, m + v) for k, v in marks.items()} for m in inside["marks"]]
            held.append(([look(pool, inside[k])*p.SOAK for k in "rgb"], [m for m in made if m["w0"] < p.UNBORN/2]))
        said = {}
        for k in ("c", "s", "C", "spin", "lean", "whirl", "from", "until", "wound"):
            each = {look(page, x) for x in ([self.PLACES[k]] if isinstance(self.PLACES[k], str) else self.PLACES[k])}
            assert len(each) == 1, (k, each)            # written alike wherever it stands
            said[k] = each.pop()
        return held, {k: said[k] for k in "csC"}, dict(spin=said["spin"], lean=said["lean"], whirl=said["whirl"], start=said["from"], until=said["until"], wound=said["wound"])

    def painting(self, sheet): return self.read(sheet)["v"]["astDefinition"]["pieces"][-1]
    def count(self): return sum(len(m) for _, m in self.page()[0])


def main(program, keep=None):
    with tempfile.TemporaryDirectory(prefix="living-ink-") as data:
        for name, content in ink.files([], []).items():
            (Path(data)/name).parent.mkdir(parents=True, exist_ok=True)
            (Path(data)/name).write_bytes(content)
        folder = Path(keep or data)
        log = open(folder/"engine.log", "w+")
        hand = Folder(program, data, log)
        shot = lambda name: hand.ask(f"shot {folder/name}.rgba")
        still = lambda: hand.press(p.PACE_AT[0], p.TIME_AT)
        flow = lambda: hand.press(p.PACE_AT[1], p.TIME_AT)
        paper = None

        def true_to_the_mathematics(name, said):
            """Every ninth pixel of the page against the closed form. At a fold the engine's 32-bit numbers and Python's
            64-bit ones may choose different sides, so a few in a thousand may differ where tiles shrink to a pixel."""
            assert shot(name) is True
            seen, t = (folder/f"{name}.rgba").read_bytes()[-W*H*4:], hand.number("clock")
            pools, shape, turned = hand.page()
            off, inked, asked, worst = 0, 0, 0, 0
            where = []
            for y in range(4, int(H*(1 - p.BELOW)) - 2, 9):
                for x in range(int(H*p.LEFT) + 3, int(W - H*p.LEFT) - 2, 11):
                    want = space.light(pools, shape, x + .5, y + .5, W, H, t, **turned)
                    i = (y*W + x)*4
                    wrong = max(abs(a - b*w) for a, b, w in zip(seen[i:i + 3], paper, want))
                    where += [math.hypot(x - W/2, y - H*space.EASEL.down)/H] if wrong > 2 else []
                    off, inked, asked, worst = off + (wrong > 2), inked + (min(want) < .9), asked + 1, max(worst, wrong)
            hand.check(said, off <= .01*asked and inked > 200, f"{asked} pixels, {inked} inked, {off} more than 2 of 255 off" + (f", between {min(where):.3f} and {max(where):.3f} from the middle" if where else ""))

        # Turning the page.
        hand.frame(0, times=5)
        hand.stroke([(.5, .3), (.9, .3)])
        shot("0-front")
        i = (300*W + 1100)*4
        paper = tuple((folder/"0-front.rgba").read_bytes()[-W*H*4:][i:i + 3])
        front = hand.painting("canvas")
        slot, clock = hand.number("slot"), hand.number("clock")
        hand.press(*LEAF)
        hand.check("the leaf turns to the folded sheet", hand.number("sheet") == 1 and shot("1-turned") is True)
        hand.check("it has a clock and a next place of its own", hand.number("clock") < 1.2 and hand.number("slot") == p.POOLS*p.EACH + space.POOLS*p.EACH - 1)
        hand.ask("heard")

        # A stroke is laid where the hand is, in the first tile.
        hand.ask("cost")
        line = [(.93, .40), (1.05, .33), (1.16, .42)]
        hand.stroke(line, .012)
        cost = hand.ask("cost")
        still()
        pools, shape, turned = hand.page()
        made = [m for _, ms in pools for m in ms]
        hand.check("a stroke is a few marks", 3 <= len(made) <= 12, f"{len(made)} marks")
        ends = [space.home(x*H, y*H, W, H, 0, shape) for x, y in (line[0], line[-1])]
        tips = []
        for m in made:
            middle = [-(m["s0"]*m["s" + a] + m["h0"]*m["h" + a]) for a in "xy"]
            reach = math.sqrt(max(0, m["w0"] - m["l0"]))/p.REACH/2
            tips += [[c + sign*reach*m["s" + a] for c, a in zip(middle, "xy")] for sign in (-1, 1)]
        near = [min(math.dist(e, tip) for tip in tips) for e in ends]
        hand.check("they begin and end where the hand did, folded into the first tile", max(near) < 1.5, f"within {max(near):.2f} grains")
        notes = hand.ask("heard")
        hand.check("each is heard", len(notes) == len(made), " ".join(str(round(x[1])) for x in notes) + " Hz")
        chord = hand.read(f"sung.{p.POOLS}")["v"]
        hand.check("as a triad, for six mirrors", chord == p.voice("blue", ink.CHORDS[6]))
        print(f"      Laws while drawing: {cost[0]:.1f} ms a frame, {cost[1]:.1f} at worst")
        true_to_the_mathematics("2-drawn", "what is seen is that ink, folded: Escher's plane")
        hand.check("the first sheet is untouched", hand.painting("canvas") == front)

        # Bending space, by hand.
        knob = lambda q: (RIGHT, space.bend_at(q))
        hand.frame(0, *knob(4), 2)
        hand.frame(1, times=2)
        hand.frame(1, *knob(3.5), 90)
        half = hand.number("corners")
        hand.check("the slider bends space to anywhere between", abs(half - 3.5) < .02, f"{half:.3f} tiles to a corner")
        hand.frame(1, *knob(3.1), 3)
        between = hand.number("corners")
        hand.check("space follows the hand smoothly", 3.1 < between < 3.5, f"{between:.3f} after three frames")
        hand.frame(0, times=2)
        hand.frame(0, times=90)
        q = hand.number("corners")
        hand.check("let go, it comes to rest on a whole number", q == 3 and hand.number("bentCorners") == 3)
        want, (_, shape, _) = space.lens(6, 3), hand.page()
        hand.check("the picture's numbers are that space's", all(abs(shape[k] - (want[k] or p.SOME)) < 1e-8 for k in "csC"))
        true_to_the_mathematics("3-flat", "three hexagons to a corner lie flat")
        hand.press(RIGHT, space.PETALS_AT[4])
        hand.frame(0, times=120)
        ring = look(hand.read("mirror")["v"], hand.PLACES["petalsAt"])
        hand.check("four mirrors make a square, and the ring is on it", hand.number("petals") == 4 and abs(ring - space.PETALS_AT[4]) < 1e-6)
        true_to_the_mathematics("4-sphere", "three squares to a corner close into a sphere")
        hand.frame(0, *knob(4), 2)
        hand.stroke([(.80, .43), (.84, .47), (.90, .46)], .01)
        hand.check("a square's ink sings a fifth", hand.read(f"sung.{p.POOLS + 1}")["v"] == p.voice("blue", ink.CHORDS[4]))

        # The whirlpool, and time undoing it.
        t0 = hand.number("clock")
        hand.press(RIGHT, space.STIR_AT)
        hand.check("a stir sets time flowing", hand.number("pace") == 1)
        while hand.number("clock") < t0 + 1.5:
            hand.frame(0, times=5)
        hand.press(RIGHT, space.STIR_AT)                # stirred again before the first stir is spent
        while hand.number("clock") < t0 + 2.2:
            hand.frame(0, times=5)
        hand.press(p.LEFT/2, p.INK_AT["rose"])
        before = hand.count()
        hand.stroke([(.62, .30), (.75, .22), (.95, .25)], .02)
        still()
        hand.check("ink can be laid in moving water", hand.count() > before)
        true_to_the_mathematics("5-stirred", "the ink is carried round, fast in the middle and still at the edge")
        turned = hand.page()[2]
        wound = lambda t: turned["whirl"]*min(max(t, turned["start"]), turned["until"]) + turned["wound"]
        hand.check("the second stir took the water up where the first had left it", abs(wound(turned["start"]) - space.STIR*(turned["start"] - t0)) < .1, f"{wound(turned['start']):.2f} radians")

        # A number any Law may write: here by a Law a Person might author.
        hand.tell("write living-ink.cornersTo 5")
        hand.frame(0, times=150)
        hand.check("space goes wherever cornersTo is set", hand.number("corners") == 5)
        flow()
        hand.press(p.LEFT/2, p.WHEEL_AT)
        hand.frame(0, times=20)
        still()
        true_to_the_mathematics("6-turning", "all of it together, on a turning wheel")

        # Both sheets keep their own time and painting; a fresh page clears only the one that is up.
        mirror = hand.painting("mirror")
        hand.press(*LEAF)
        hand.check("turned back, the first sheet is where it was", hand.number("sheet") == 0 and hand.number("slot") == slot and abs(hand.number("clock") - clock) < .5 and shot("7-back") is True)
        hand.press(p.LEFT/2, p.PAGE_AT)
        hand.press(p.LEFT/2, p.PAGE_AT)
        hand.check("a fresh page leaves the other sheet its painting", hand.painting("canvas") != front and hand.painting("mirror") == mirror)
        hand.press(*LEAF)
        hand.check("both sheets are saved", hand.ask("save") is True)
        kept = {k: hand.read(k) for k in ("mirror", "clock", "slot", "corners", "sheet")}
        again = Folder(program, data, log)
        differ = [k for k, v in kept.items() if again.read(k) != v]
        hand.check("and there when Earthcall is opened again", not differ, ", ".join(differ))
        again.frame(0, times=5)
        up = again.ask(f"shot {folder/'8-again'}.rgba"), again.ask("read @screen-channel.output.colorPath")["v"], again.number("sheet")
        hand.check("with the folded one up", up == (True, ink.PICTURE, 1), str(up))
        again.close()
        hand.press(p.LEFT/2, p.PAGE_AT)
        hand.press(p.LEFT/2, p.PAGE_AT)
        _, _, turned = hand.page()
        hand.check("asked twice, the folded page is clean and its water still", hand.count() == 0 and abs(turned["whirl"]) + abs(turned["wound"]) < 1e-6)

        hand.close()
        log.seek(0)
        wrong = [x.strip() for x in log if "error" in x.lower() or "refused" in x.lower() or "failed" in x.lower()]
        hand.check("no Law was refused anything", not wrong, "; ".join(sorted(set(wrong))[:3])[:500])
        print(f"All {hand.checks} checks passed.")


if __name__ == "__main__":
    main(*sys.argv[1:])
