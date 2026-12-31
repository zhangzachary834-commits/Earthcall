"""Walk through the Garden Room with a Living Ink studio in it, by Astra's own host with a hidden window.

    python3 -B scripts/garden_living_ink_walk.py [--room DATA] [--keep FOLDER]

It copies the prepared room (or DATA), adds the studio if it has none, builds the host around a scripted hand
(scratch/probes/garden_ink_hand.hpp, test only), and goes in: takes down what hangs, hangs the living painting, watches
it, paints, comes back, and refuses it things. Nothing is heard or seen, and no room a Person uses is opened.

Claude Code / Claude Opus 5.6 / session 6c2bd01e-f5ce-44bb-8cec-0d52f456ffc2 / 2026-12-24.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile

REPO = Path(__file__).resolve().parent.parent


def build(folder):
    """Astra's host, unchanged, with our hand where her walk would be."""
    made, target = REPO/"build", REPO/"build/CMakeFiles/earthcall_webgpu.dir"
    for name, source in {"scripts/garden_projection.hpp": "scripts/garden_projection.hpp", "scripts/garden_room_main.cpp": "scripts/garden_room_main.cpp", "scripts/checkpoint_occurrence.hpp": "scripts/checkpoint_occurrence.hpp",
                         "scratch/probes/garden_room_walk.hpp": "scratch/probes/garden_ink_hand.hpp"}.items():
        (folder/name).parent.mkdir(parents=True, exist_ok=True)
        (folder/name).symlink_to(REPO/source)
    flags = dict(line.split(" = ", 1) for line in (target/"flags.make").read_text().splitlines() if " = " in line)
    subprocess.run(["/usr/bin/c++", *(x for k in ("CXX_DEFINES", "CXX_INCLUDES", "CXX_FLAGS") for x in shlex.split(flags[k])), "-w", "-DGARDEN_ROOM_VERIFY",
                    f"-I{REPO/'scratch/probes'}", "-c", str(folder/"scripts/garden_room_main.cpp"), "-o", str(folder/"hand.o")], check=True)
    link = shlex.split((target/"link.txt").read_text())
    link[next(i for i, a in enumerate(link) if a.endswith("/src/entry.cpp.o"))] = str(folder/"hand.o")
    link[link.index("-o") + 1] = str(folder/"hand")
    subprocess.run(link, cwd=made, check=True)
    return folder/"hand"


class Hand:
    """One visit to the room."""
    def __init__(self, exe, stage, log):
        env = {k: v for k, v in os.environ.items() if not k.startswith("EARTHCALL_")}
        self.at, self.stage = (640, 700), Path(stage).resolve()
        import garden_live_stencil
        self.channel = garden_live_stencil.channel(self.stage/"data", env)
        fds = self.channel.__enter__()
        self.run = subprocess.Popen([str(exe), "walk"], cwd=self.stage, pass_fds=fds, env=dict(env, EARTHCALL_DATA=str(self.stage/"data")), text=True,
                                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=log)

    def tell(self, line):
        self.run.stdin.write(line + "\n")

    def ask(self, line):
        self.tell(line)
        self.run.stdin.flush()
        for said in self.run.stdout:
            if said.startswith("@@ "):
                return json.loads(said[3:])
        raise RuntimeError(f"The room closed at: {line}")

    def frames(self, times=1, down=0):
        for _ in range(times):
            self.tell(f"hand {self.at[0]} {self.at[1]} {down}")

    def click(self, x, y, settle=6):
        """Returns what the host refused, if anything."""
        self.at = x, y
        for down in (0, 1, 1, 0):
            self.frames(1, down)
        refused = self.ask("refusal")
        self.frames(settle)
        return refused

    def stroke(self, points, each=12):
        self.at = points[0]
        self.frames(2)
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            for i in range(each):
                self.at = ax + (bx - ax)*i/each, ay + (by - ay)*i/each
                self.frames(1, 1)
        self.at = points[-1]
        self.frames(1, 1)
        self.frames(8)

    def value(self, path):
        got = self.ask("read " + path)
        return got and got.get("v")

    def shot(self, file):
        return self.ask(f"shot {file}")

    def close(self):
        self.run.stdin.close()
        result = self.run.wait(60)
        self.channel.__exit__(None, None, None)
        return result


# ---- the walk --------------------------------------------------------------------------------------

import garden_continuity as room                        # noqa: E402  (the class above needs none of these)
import garden_invite as g                               # noqa: E402
import garden_living_ink as living                      # noqa: E402
import living_ink as ink                                # noqa: E402

TOKEN = f"zone-{len(ink.ZONE)}-{ink.ZONE}-A"
TAKE_DOWN, STUDIO, HANG, HOMEWARD, LIST = (1098, 82), (1183, 552), (1183, 262), (834, 554), (834, 348)
TIDE, ATELIER, HANG_A = (1183, 440), (182, 82), (97, 150)
PAUSE, PLAY = (155, 680), (194, 680)
WALL, WORK = "@SwatchHouse.atelier-exhibit.", f"@{ink.ZONE}.{ink.INK}."


def square(file):
    """The wall's own pixels: all of them, or the frame's edge row by row."""
    size, raw = 2560, Path(file).read_bytes()
    k = size//1280
    return b"".join(raw[4*(y*size + living.LEFT*k):4*(y*size + (living.LEFT + living.SIDE)*k)] for y in range(living.TOP*k, (living.TOP + living.SIDE)*k))


def apart(a, b):
    """How many bytes of two pictures differ, and the most that any does."""
    gaps = [abs(x - y) for x, y in zip(a, b) if x != y]
    return len(gaps), max(gaps, default=0)


def walk(exe, stage, plain, keep):
    done, wrong = 0, []

    def check(what, ok, more=""):
        nonlocal done
        done += 1
        if not ok:
            wrong.append(what)
        print(f"  {'ok  ' if ok else 'FAIL'} {what}{f'  ({more})' if more else ''}", flush=True)

    log = (keep/"room.log").open("w")
    at = lambda name: keep/f"{name}.rgba"
    screen = lambda h, k: h.value("@screen-channel.output." + k)

    def drawn(h):
        """Whether a frame can be drawn now. The Screen says so only of a frame it has drawn."""
        h.shot(at("look"))
        return screen(h, "drawn") is True and not screen(h, "lastRefusal")

    def frozen(h, name, act):
        """What the wall shows just as it takes hold of a work, with its clock refused its start."""
        h.tell(f"write {WALL}wallPace 0")
        h.tell("deny atelier-exhibit wallPace")
        act()
        h.shot(at(name))
        same = h.value(WALL + "wallTime")
        h.tell("allow")
        return same

    # What already hung there.
    h = Hand(exe, plain, log)
    h.frames(20)
    h.shot(at("plain"))
    hung = h.value(WALL + "pin"), h.value(WALL + "wantsPainting")
    print("       Home's Laws before, ms a frame (mean, worst):", h.ask("cost"))
    h.close()
    h = Hand(exe, stage, log)
    h.frames(20)
    h.shot(at("joined"))
    check("the wall is as it was left, pixel for pixel", (h.value(WALL + "pin"), h.value(WALL + "wantsPainting")) == hung and square(at("plain")) == square(at("joined")), f"{hung[0]}, {'hung' if hung[1] else 'taken down'}")
    if not hung[1]:                                     # on a bare wall the same button hangs the last work again
        h.click(*TAKE_DOWN)
    check("a still painting does not start the wall's clock", h.value(WALL + "wallPace") == 0 and h.value(WALL + "wallTime") == 1)

    # Paint first, then hang it.
    check("the button opens the studio", h.click(*STUDIO) == "" and h.ask("zone") == ink.ZONE)
    check("the studio shows its picture on its own clock", screen(h, "colorPath") == ink.PICTURE and screen(h, "timePath") == ink.CLOCK and screen(h, "opacityPath") is None)
    h.frames(300)
    h.ask("heard")
    before = [h.value(f"{WORK}born.{i}") for i in range(96)]
    h.stroke([(260, 200), (400, 480), (590, 220)])
    after = [h.value(f"{WORK}born.{i}") for i in range(96)]
    new = [b for a, b in zip(before, after) if a != b and b < 1e5]
    notes = h.ask("heard")
    check("a stroke on the easel lays ink and is heard", len(new) >= 6 and len(notes) >= len(new), f"{len(new)} marks, {len(notes)} notes")
    h.click(700, 200)
    check("the desk beside the easel takes no ink", [h.value(f"{WORK}born.{i}") for i in range(96)] == after)
    h.click(*PAUSE)
    left_at = h.value(WORK + "clock")
    h.shot(at("studio"))
    print("       studio Laws, ms a frame (mean, worst):", h.ask("cost"))
    check("Save & Home goes home", h.click(*HOMEWARD) == "" and h.ask("zone") == g.HOME)
    check("taking down is confirmed", h.click(*TAKE_DOWN) == "" and h.value(WALL + "wantsPainting") is False)

    # Refused, then allowed.
    h.tell("weak living-ink canvas")
    refused = h.click(*HANG)
    check("a refused loan leaves the wall bare, and is said", "refused" in refused and h.value(WALL + "wantsPainting") is False and drawn(h), refused)
    h.tell("allow")
    # docs/Reflections on Earthcall's Progression/The_Small_Difference_That_Carries_the_World.md#act-vi--the-hand-finds-what-another-hand-has-made
    # Read these checks together with offer_laws in garden_invite.py. A still
    # copy can pass the first comparison. A shared clock can pass the second.
    # Also check the maker's clock and return to the studio after restart.
    # Held at the moment it was left, the wall and the easel must be one picture.
    check("the living painting hangs", h.click(*HANG, settle=1) == "" and h.value(WALL + "pin") == TOKEN)
    started = h.value(WALL + "wallTime") - left_at
    check("it starts at the moment it was left", 0 <= started < .2, f"{started:.3f} s later")
    check("and will linger a minute", abs(h.value(WALL + "wallUntil") - left_at - living.LINGERS) < 1e-6)
    h.click(*STUDIO)
    moment = frozen(h, "wall", lambda: h.click(*HOMEWARD))
    n, most = apart(square(at("studio")), square(at("wall")))
    check("the wall shows what the easel showed", moment == left_at and n == 0, f"at the same moment, {n} of {len(square(at('wall')))} bytes differ, by {most} at most")
    h.click(*STUDIO)
    h.click(*HOMEWARD)

    # It lives.
    h.ask("cost")
    then = h.value(WALL + "wallTime")
    h.frames(600)
    check("the wall keeps time", abs(h.value(WALL + "wallTime") - then - 10) < .05)
    h.shot(at("later"))
    n, most = apart(square(at("wall")), square(at("later")))
    check("ten seconds on, the ink has spread", most > 20, f"by {most} of 255 at most")
    print("       Home's Laws, ms a frame (mean, worst):", h.ask("cost"))
    h.tell(f"write {WALL}wallTime {h.value(WALL + 'wallUntil') - 1}")
    h.frames(90)
    check("when its minute is over it turns back", h.value(WALL + "wallPace") == -g.BACK)
    h.tell(f"write {WALL}wallTime 4")
    lowest = min(h.value(WALL + "wallTime") for _ in range(15) if h.frames(6) is None)
    check("runs back to where it began, and on again", lowest < 1.6 and h.value(WALL + "wallPace") == 1, f"lowest {lowest:.2f}")
    check("the wall is silent", h.ask("heard") == [])
    check("nobody has moved the maker's clock", h.value(WORK + "clock") == left_at)

    # Other rooms, and still works.
    for name, button, back in (("TideStudio", TIDE, (834, 554)), ("PixelAtelier", ATELIER, None)):
        went = h.click(*button)
        check(f"{name} opens, and the wall's clock is not left on the Screen", went == "" and h.ask("zone") == name and screen(h, "colorPath").startswith("@" + name)
              and screen(h, "timePath") is None and drawn(h))
        if back:
            h.click(*back)
            check("and the living painting is there on return, from where it was left", h.ask("zone") == g.HOME and drawn(h) and h.value(WALL + "wallTime") - left_at < .3)

    # Closing with it on the wall, and coming back another day. The Atelier has no button of ours: leave from there.
    h.close()
    saved = next(o for o in room.load(g.saved(stage/"data", "zones", ink.ZONE))["world"]["objects"] if o["objectID"] == ink.INK)["authoredProperties"]
    check("the painting is in the save", [saved[f"born.{i}"]["v"] for i in range(96)] == after and saved["clock"]["v"] == left_at)
    h = Hand(exe, stage, log)
    h.frames(3)
    check("another day it still hangs, from where it was left", h.value(WALL + "pin") == TOKEN and drawn(h) and h.value(WALL + "wallTime") - left_at < .3)
    h.click(*STUDIO)
    check("the studio opens at that moment, still paused", h.value(WORK + "clock") == left_at and screen(h, "colorPath") == ink.PICTURE)
    moment = frozen(h, "again", lambda: h.click(*HOMEWARD))
    n, most = apart(square(at("wall")), square(at("again")))
    check("and is the same picture", moment == left_at and n == 0, f"{n} bytes differ, by {most} at most")

    # Unlisting stops new hangings and leaves what hangs, as in Astra's other workshops.
    h.click(*STUDIO)
    h.click(*LIST)
    check("it can be unlisted", h.value(WORK + "available") is False and h.value(f"@{ink.ZONE}.{living.LIST_BUTTON}.displayName") == "List ink")
    h.click(*HOMEWARD)
    check("an unlisted painting that hangs goes on living", h.value(WALL + "pin") == TOKEN and drawn(h) and h.value(WALL + "wallPace") == 1)
    h.click(*TAKE_DOWN)
    check("but cannot be hung anew", h.value(f"@SwatchHouse.room-pin-{TOKEN}.x2D") == g.HIDDEN)
    h.click(*HANG_A)
    held = h.value(WALL + "wallTime")
    h.frames(60)
    check("a still painting hangs again and stops the wall's clock", h.value(WALL + "pin") == "A" and drawn(h) and h.value(WALL + "wallPace") == 0 and h.value(WALL + "wallTime") == held)
    h.close()
    print(f"All {done} checks passed." if not wrong else f"{len(wrong)} of {done} FAILED: {wrong}")
    return not wrong


def main():
    options = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    options.add_argument("--room", type=Path, default=REPO/"scratch/capture-verification"/living.SOURCE/"data")
    options.add_argument("--keep", type=Path)
    options.add_argument("--hand", type=Path, help="a host built earlier")
    said = options.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        temp = Path(temp).resolve()
        keep = (said.keep or temp/"kept").resolve()
        keep.mkdir(parents=True, exist_ok=True)
        stages = [temp/"plain", temp/"joined"]
        for stage in stages:
            (stage/"saves").mkdir(parents=True)
            (stage/"AGENTS.md").write_text("A disposable copy for scripts/garden_living_ink_walk.py.\n")
            for name in ("src", "imgui"):
                (stage/name).symlink_to(REPO/name, target_is_directory=True)
            subprocess.run(["cp", "-cR", str(said.room), str(stage/"data")], check=True)
        if not (stages[1]/"data"/living.RECORD).is_file():
            living.join(stages[1]/"data", base=temp/"nothing")
        exe = said.hand or build(temp/"host")
        raise SystemExit(not walk(exe, stages[1], stages[0], keep))


if __name__ == "__main__":
    main()
