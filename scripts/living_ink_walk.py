"""Paint in the Universal Art Math Simulation Zone with a simulated hand. Test only.

    python3 scripts/living_ink_walk.py HAND [FOLDER]

HAND is the program built from scratch/probes/screen_hand.cpp: the engine's own pointer channel, Laws and
Screen, with no window. The Zone comes fresh from living_ink.py into a temporary folder; the data home is
never opened. FOLDER, if given, receives the pictures as raw 1280x720 RGBA.

Claude Code / Claude Opus 5.6 / 2026-12-24.
"""
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile

import living_ink as ink
import living_ink_picture as p

W, H = 1280, 720
WIDE = W/H


class Hand:
    def __init__(self, program, data, log):
        self.run = subprocess.Popen([program, data, ink.ZONE, str(W), str(H)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=log, text=True)
        self.at, self.checks = (.5, .5), 0

    def tell(self, line):
        self.run.stdin.write(line + "\n")
        self.run.stdin.flush()

    def ask(self, line):
        self.tell(line)
        for said in self.run.stdout:
            if said.startswith("@@ "):
                return json.loads(said[3:])
        raise SystemExit(f"The hand stopped at: {line}")

    def frame(self, down, x=None, y=None, times=1):
        """x and y are in frame heights from the window's top left corner, as the desk is laid out."""
        if x is not None:
            self.at = x/WIDE, y
        for _ in range(times):
            self.run.stdin.write(f"hand {self.at[0]:.6f} {self.at[1]:.6f} {int(down)}\n")

    def press(self, x, y):
        self.frame(0, x, y, 2)
        self.frame(1, times=2)
        self.frame(0, times=2)

    def stroke(self, points, speed=.02):
        """Hold the button along the points, moving `speed` frame heights a frame."""
        self.frame(0, *points[0], 2)
        self.frame(1, times=2)
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            steps = max(1, round(math.hypot(bx - ax, by - ay)/speed))
            for i in range(1, steps + 1):
                self.frame(1, ax + (bx - ax)*i/steps, ay + (by - ay)*i/steps)
        self.frame(0, times=2)

    def close(self):
        self.run.stdin.close()
        self.run.stdout.read()
        self.run.wait()

    def read(self, name): return self.ask(f"read {ink.INK}.{name}")
    def number(self, name): return float(self.read(name)["v"])

    def check(self, said, true, note=""):
        self.checks += 1
        print(("  ok  " if true else "FAIL  ") + said + (f"  ({note})" if note else ""), flush=True)
        if not true:
            raise SystemExit("FAILED")

    def marks(self):
        """The made marks now on the page, as living_ink_picture.closed_form wants them."""
        page, held = self.read("canvas")["v"], []
        _, places = p.canvas([])
        inside, marks = p.pool()[1], p.located(p.mark())[1]

        def look(path, tree=page):
            for step in path.strip(".").split("."):
                tree = tree[int(step)] if isinstance(tree, list) else tree[step]
            return tree
        for slot in places["pools"]:
            pool = look(slot)
            colour = [look(inside[k], pool)*p.SOAK for k in "rgb"]
            made = [{k: look(m + v, pool) for k, v in marks.items()} for m in inside["marks"]]
            held.append((colour, [m for m in made if m["w0"] < p.UNBORN/2]))
        return held


def main(program, keep=None):
    with tempfile.TemporaryDirectory(prefix="living-ink-") as data:
        for name, content in ink.files([]).items():
            (Path(data)/name).parent.mkdir(parents=True, exist_ok=True)
            (Path(data)/name).write_bytes(content)
        # Two Zones to leave for: one with nothing on its Screen, and one that binds a picture of its own.
        red = ink.data_object("red-card", {})
        red["authoredProperties"]["face"] = p.field((p.vec(1, 0, 0), None))
        hang = ink.law("hang-red-card", "Reddened", ink.this("Reddened"), [dict(kind=12, path=ink.SCREEN, propertyName="output.colorPath",
                       operand=dict(t="string", v="@Reddened.red-card.face"))], event="zone-entered")
        for name, thing in (("zones/Elsewhere/zone", ink.zone("Elsewhere", [], [], [])), ("laws/hang-red-card/law", hang),
                            ("zones/Reddened/zone", ink.zone("Reddened", [red], ["hang-red-card"], []))):
            (Path(data)/name).parent.mkdir()
            (Path(data)/f"{name}.json").write_text(json.dumps(thing))
        log = open(Path(keep or data)/"engine.log", "w+")
        hand = Hand(program, data, log)
        shot = lambda name: hand.ask(f"shot {Path(keep or data)/name}.rgba")
        count = lambda: sum(len(m) for _, m in hand.marks())
        still = lambda: hand.press(p.PACE_AT[0], p.TIME_AT)

        hand.frame(0, times=5)
        hand.check("entering gives the Zone the Screen", hand.ask("read @screen-channel.output.colorPath")["v"] == ink.PICTURE)
        hand.check("the picture is drawn", shot("0-blank") is True)
        t = hand.number("clock")
        hand.frame(0, times=60)
        hand.check("time flows a second a second", abs(hand.number("clock") - t - 1) < 1e-6)

        # A held, moving pointer becomes ink where the pointer went.
        hand.ask("cost")
        hand.stroke([(.5, .3), (1.0, .3)])
        cost = hand.ask("cost")
        laid = hand.marks()
        made = [m for _, ms in laid for m in ms]
        hand.check("a straight stroke is a few long marks", 3 <= len(made) <= 6, f"{len(made)} marks")
        ends = [p.place(x*H, .3*H, W, H, 0)[0] for x in (.5, 1.0)]
        covered = sum(2*math.sqrt(max(0, m["w0"] - m["l0"]))/p.REACH/2 for m in made)
        hand.check("they cover the stroke from end to end", abs(covered - (ends[1] - ends[0])) < .06*(ends[1] - ends[0]), f"{covered:.1f} of {ends[1] - ends[0]:.1f} grains")
        hand.check("they lie on it", all(abs(m["hy"]*p.place(0, .3*H, W, H, 0)[1] + m["h0"]) < 1e-3 for m in made))
        hand.check("in the chosen ink", all(abs(a - b) < 1e-6 for a, b in zip(laid[0][0], p.INKS["blue"])))
        print(f"      Laws while drawing: {cost[0]:.1f} ms a frame, {cost[1]:.1f} at worst")

        # Inks, brushes; a bend.
        hand.press(p.LEFT/2, p.INK_AT["rose"])
        hand.press(p.LEFT/2, p.WIDTH_AT[2])
        hand.check("a brush can be chosen", abs(hand.number("width") - p.WIDTHS[2]/p.GRAIN) < 1e-6)
        circle = [(.95 + .22*math.cos(a/12), .46 + .22*math.sin(a/12)) for a in range(0, 76)]
        before = count()
        hand.stroke(circle)
        laid = hand.marks()
        hand.check("a new ink starts a new pool and leaves the old one its colour", abs(laid[1][0][1] - p.INKS["rose"][1]) < 1e-6 and abs(laid[0][0][0] - p.INKS["blue"][0]) < 1e-6)
        hand.check("a circle is many short marks", 10 <= count() - before <= 40, f"{count() - before} marks")
        shot("1-drawn")

        # Stopped time; the picture is exactly the equation.
        still()
        t = hand.number("clock")
        hand.frame(0, times=30)
        hand.check("time can be stopped", hand.number("clock") == t)
        shot("2-still")
        pixels = (Path(keep or data)/"2-still.rgba").read_bytes()[-W*H*4:]
        clean = (Path(keep or data)/"0-blank.rgba").read_bytes()[:W*H*4]
        laid, worst, inked = hand.marks(), 0, 0
        for y in range(5, int(H*(1 - p.BELOW)) - 2, 9):
            for x in range(int(H*p.LEFT) + 3, W, 11):
                want = p.closed_form(laid, *p.place(x + .5, y + .5, W, H, t), t)
                i = (y*W + x)*4
                worst, inked = max(worst, *(abs(a - b*w) for a, b, w in zip(pixels[i:i + 3], clean[i:i + 3], want))), inked + (min(want) < .95)
        hand.check("what is seen is the heat equation of what was drawn", worst <= 1.5 and inked > 300, f"{inked} inked pixels, worst {worst:.2f} of 255")

        # The timeline: forwards, and back past the drawing's own beginning.
        track = lambda t: p.TRACK[0] + (WIDE - sum(p.TRACK))*(t - 1)/(t + p.HALF_LIFE - 1)
        hand.press(track(31), p.TIME_AT)
        hand.check("the timeline goes where it is pressed", abs(hand.number("clock") - 31) < .05, f"{hand.number('clock'):.2f} s")
        shot("3-later")
        hand.press(track(1.02), p.TIME_AT)
        shot("4-before")
        early = (Path(keep or data)/"4-before.rgba").read_bytes()[-W*H*4:]
        hand.check("before anything was drawn the page is clean", all(abs(early[i] - clean[i]) <= 1 for y in range(9, 620, 7) for x in range(90, W, 7) for i in [(y*W + x)*4]))
        hand.press(track(t), p.TIME_AT)

        # The wheel: a still hand on turning paper draws a circle, and the picture does not jump when it stops.
        hand.press(p.PACE_AT[1], p.TIME_AT)
        hand.press(p.LEFT/2, p.INK_AT["leaf"])
        hand.press(p.LEFT/2, p.WHEEL_AT)
        turn = lambda: hand.number("spin")*hand.number("clock") + hand.number("lean")
        a = turn()
        hand.frame(0, times=30)
        hand.check("the wheel turns", abs(turn() - a - ink.WHEEL/2) < 1e-3)
        before = count()
        hand.frame(0, 1.3, .6, 2)
        hand.frame(1, times=200)
        hand.frame(0, times=2)
        hand.check("a hand held still on it draws", count() - before >= 8, f"{count() - before} marks")
        a = turn()
        hand.press(p.LEFT/2, p.WHEEL_AT)
        hand.check("it stops where it stands", abs(turn() - a) < .1 and hand.number("spin") < 1e-6)
        hand.press(p.PACE_AT[-2], p.TIME_AT)
        t = hand.number("clock")
        hand.frame(0, times=30)
        hand.check("time runs backwards", abs(t - hand.number("clock") - 1) < 1e-6)
        still()
        shot("5-wheel")

        # The page holds 96 marks and then forgets the oldest; a fresh one asks twice.
        for k in range(8):
            hand.press(p.LEFT/2, list(p.INK_AT.values())[k % 6])
            hand.stroke([(.3 + .1*k + .06*math.sin(i), .1 + .08*i) for i in range(9)], .03)
        hand.check("it never holds more than the page can", 60 <= count() <= p.POOLS*p.EACH, f"{count()} marks")
        shot("6-full")
        hand.check("a painting is saved with its Zone", hand.ask("save") is True)
        kept = {k: hand.read(k) for k in ("canvas", "clock", "spin", "slot", "width")}
        again = Hand(program, data, log)                    # another run of the engine, on what was saved
        hand.check("and is there when Earthcall is opened again", all(again.read(k) == v for k, v in kept.items()))
        again.stroke([(.5, .5), (.9, .6)])
        hand.check("still wet", again.read("canvas") != kept["canvas"])
        again.close()
        hand.press(p.LEFT/2, p.PAGE_AT)
        hand.check("a fresh page asks first", count() > 60 and hand.number("asked") == 1)
        hand.press(p.LEFT/2, p.INK_AT["ink"])
        hand.check("and pressing anything else declines it", count() > 60 and hand.number("asked") == 0)
        hand.press(p.LEFT/2, p.PAGE_AT)
        hand.press(p.LEFT/2, p.PAGE_AT)
        hand.check("asked twice, the page is clean", count() == 0 and hand.number("asked") == 0)
        hand.stroke([(.5, .5), (.9, .6)])
        hand.check("and takes ink again", 2 <= count() <= 6)


        output = "read @screen-channel.output."
        t = hand.number("clock")
        hand.tell("go Elsewhere")
        hand.frame(0, times=20)
        hand.check("the picture leaves the Screen with the Person", shot("7-elsewhere") is False)
        hand.tell("go Reddened")
        hand.frame(0, times=5)
        hand.check("and does not stand in the way of another Zone's", shot("8-red") is True
                   and (Path(keep or data)/"8-red.rgba").read_bytes()[-W*H*4:][:3] == b"\xff\0\0")
        hand.tell(f"go {ink.ZONE}")
        hand.frame(0, times=3)
        hand.check("and time waited for the hand to return", hand.ask(output + "colorPath")["v"] == ink.PICTURE and hand.number("clock") - t < .1)

        hand.close()
        log.seek(0)
        gone = f"colorPath does not resolve: {ink.PICTURE}"  # said once on leaving: the view has gone with its Law
        wrong = [x.strip() for x in log if ("error" in x.lower() or "refused" in x.lower()) and gone not in x]
        hand.check("no Law was refused anything", not wrong, "; ".join(sorted(set(wrong))[:3])[:400])
        print(f"All {hand.checks} checks passed.")


if __name__ == "__main__":
    main(*sys.argv[1:])
