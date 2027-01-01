"""Living Ink in Astra's Garden Room: a studio to paint in, and a wall where the painting goes on living.

    python3 -B scripts/garden_living_ink.py              open the room (made on the first run)
    python3 -B scripts/garden_living_ink.py --prepare    make it and stop
    python3 -B scripts/garden_living_ink.py --join DATA  add the studio to this room data folder, keeping a copy of it beside it

Zach, 2026-12-24: "FIGURE OUT WAYS YOU CAN INTEGRATE ASTRAS GENERALIZABLE FRAMEWORKS FROM HER WORK".

The first run copies the Radiance room, adds one workshop to the copy, checks that nothing that was there is lost, and
only then puts the copy in place. The Radiance room and the world in the data home are read and never written. The
studio's first page is the painting saved in Zach's Living Ink Zone, if there is one, and the opening if not.

The studio is living_ink.py's Zone, Laws and all, with its paper on an easel the size and place of the wall in Home, as
in Astra's other workshops: the wall then shows the very same picture. garden_invite.py adds the offer.

Claude Code / Claude Opus 5.6 / session 6c2bd01e-f5ce-44bb-8cec-0d52f456ffc2 / 2026-12-24.
"""
from __future__ import annotations

import argparse
import copy
import datetime
import fcntl
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import author_home_neighbors as art
import garden_continuity as room
import garden_invite as g
import garden_radiance_plates as plates
import garden_room
import home_exhibition_trial as ex
import home_swatch_trial as sw
import living_ink as ink
import living_ink_picture as p
from earthcall_data_home import data_root
from home_swatch_trial import value
from living_ink_sound import painted, canvases

REPO = Path(__file__).resolve().parent.parent
ROOMS = REPO/"scratch/capture-verification"
AGENT = "Claude Code / Claude Opus 5.6 / Living Ink in the Garden Room / 2026-12-24"
SOURCE, EDITION, RECORD = "garden-room-radiance-v1", "garden-room-living-ink-v1", "garden-living-ink.json"
LEFT, TOP, SIDE = 196, 128, 448                         # the wall, in Astra's 1280 x 720 points
EASEL = p.Easel(across=(LEFT + SIDE/2)/1280, beside=0.0, down=(TOP + SIDE/2)/720, zoom=SIDE/720/(1 - p.BELOW),
                edges=(LEFT/1280, TOP/720, (LEFT + SIDE)/1280, (TOP + SIDE)/720))
LINGERS = p.HALF_LIFE                                   # how long the wall lets the ink spread before it gathers it back
HOME_BUTTON, LIST_BUTTON = "living-ink-home", "living-ink-list"


def hanging(base):
    """The painting saved in the Living Ink Zone of the data home: its pools, and where its Laws had got to."""
    found = [f for f in (base/"zones"/ink.ZONE).glob("zone.*") if f.suffix in (".json", ".ecform")]
    if len(found) != 1:
        return None, {}
    being, = (o for o in room.load(found[0])["world"]["objects"] if o["objectID"] == ink.INK)
    numbers = being["authoredProperties"]
    away = "away." if numbers.get("sheet", {}).get("v") == 1 else ""      # with its second sheet up, the first one's are laid by
    return painted(canvases(being)[0], p.canvas([])[1]), {k: numbers[away + k] for k in ("clock", "slot") if away + k in numbers}


def studio(pools=None, state=()):
    """The Zone and its Laws, declaring an offer in Astra's words and three more."""
    zone, rules = ink.seed(pools, EASEL)
    being = zone["world"]["objects"][0]
    being["authoredProperties"].update(state, available=value(True))
    # This room keeps its workshops, and their Laws, while the Person is elsewhere. So the Laws of arriving must hear
    # only their own Zone being entered, or they would take the Screen in every room.
    for record in rules:
        if record["triggers"] == ["zone-entered"]:
            record["law"]["scope"] = 0
    signed, sw.INJECTOR, ex.INJECTOR = (sw.INJECTOR, ex.INJECTOR), AGENT, AGENT
    try:
        def declare(name, target, when, actions, event=None, level=False):
            record = sw.law(name, target, when, actions, event=event)
            record["law"].update(scope=0, **({"activation": 1} if level else {}))
            rules.append(record)
            zone["lawRefs"].append(name)

        ex.button(zone, "living-ink-title", "LIVING INK    /    Paint, and it goes on living", LEFT, 60, SIDE, garden_room.NAVY)
        ex.button(zone, LIST_BUTTON, "Unlist ink", 704, 326, 260, garden_room.NAVY)
        ex.button(zone, HOME_BUTTON, "Save & Home", 704, 532, 260, garden_room.TEAL)
        listed = f"@{ink.ZONE}.{ink.INK}.available"
        declare("living-ink-list-toggle", LIST_BUTTON, sw.identity(LIST_BUTTON), [art._flip_bool_map(listed)], "object-clicked")
        for on in (True, False):
            declare(f"living-ink-listed-{str(on).lower()}", LIST_BUTTON, ex.all_of(sw.identity(LIST_BUTTON), ex.eq(listed, on)),
                    [ex.put("displayName", "Unlist ink" if on else "List ink")], level=True)
        # Here the Zone stays loaded when it is left, so its picture has to be let go of.
        declare("living-ink-leave", ink.ZONE, ex.all_of(sw.identity(ink.ZONE), ex.eq(ink.SCREEN + ".output.colorPath", ink.PICTURE)),
                [dict(kind=14, path=ink.SCREEN, propertyName="output." + k) for k in ("colorPath", "timePath")], "zone-exited")
        offer = sw.relation(ink.ZONE, ink.INK, "presents-A")
    finally:
        sw.INJECTOR, ex.INJECTOR = signed
    offer["authoredProperties"] = {"offer." + k: v if isinstance(v, dict) else value(v) for k, v in dict(
        contract="screen-vector-v3", key="A", caption="Hang live ink", field="canvas", available="available", open="Living Ink",
        **{"return": HOME_BUTTON}, continuation="live", clock="clock", begins=g.number(1), lingers=g.number(LINGERS)).items()}
    offer["authoredProperties"].update({"authoring.person": value(sw.AUTHOR), "authoring.firstMover": value(AGENT)})
    zone["formationRelations"].append(offer)
    return zone, rules


def missing(old, new, at=""):
    """Everything of `old` that `new` has lost or altered. A list may only have grown at its end."""
    if isinstance(old, dict) and isinstance(new, dict):
        for k, v in old.items():
            yield from missing(v, new[k], f"{at}.{k}") if k in new else [f"{at}.{k}"]
    elif isinstance(old, list) and isinstance(new, list):
        if len(new) < len(old):
            yield at
        for i, (a, b) in enumerate(zip(old, new)):
            yield from missing(a, b, f"{at}[{i}]")
    elif old != new:
        yield at


def join(root, base=None):
    """Add the studio to the room saved under `root`, which must already be a copy, and check that nothing was lost."""
    before = {f: room.load(root/f) for f in map(Path, room.inventory(root)) if f.name in ("zone.json", "zone.ecform", "home.json", "home.ecform", "garden-room.json")}
    old = room.inventory(root)
    pools, state = hanging(base or data_root())
    zone, rules = studio(pools, state)
    added = g.invite(root, zone, rules, AGENT)
    dressed = []
    if (root/"garden-radiance.json").is_file():         # the new buttons are given the look of the others
        for kind, name in (("homes", g.HOME), ("zones", ink.ZONE)):
            file = g.saved(root, kind, name)
            doc = room.load(file)
            dressed += plates.dress_buttons(doc)
            room.store(file, doc)
    new = room.inventory(root)
    lost = [f"{f}" for f in old if f not in new or (old[f] != new[f] and f not in before)]
    lost += [f"{f}{at}" for f, doc in before.items() for at in missing(doc, room.load(root/f))]
    if lost:
        raise ValueError(f"The room would lose something: {lost[:5]}")
    room.store(root/RECORD, dict(schema=1, author=sw.AUTHOR, injected_by=AGENT, zone=ink.ZONE, dressed=dressed, **added,
                                 painting="as saved in the data home" if pools else "the opening"))
    print(f"Added to {root}:\n  the workshop {ink.ZONE}, holding {'the painting saved in your Living Ink Zone' if pools else 'the opening painting'}\n"
          f"  {len(added['laws'])} Laws, {len(added['routes'])} routes and, in {g.HOME}, the buttons {', '.join(added['beings'])}\n"
          f"  author {sw.AUTHOR} (Zach); injected by {AGENT}\nEverything that was there is there still.", flush=True)
    return added


def make(source, destination):
    """Copy the saved room, add to the copy, then rename it into place."""
    with (source.parent/".lock").open("rb") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit("Close the running Garden Room first, so its last save is the one copied.") from None
        original = room.inventory(source)
        with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
            clone = Path(temp).resolve()/"copy"
            shutil.copytree(source, clone, symlinks=True)
            if room.inventory(clone) != original:
                raise ValueError("Incomplete copy")
            join(clone)
            if room.inventory(source) != original:
                raise ValueError("The room changed while it was being read")
            if destination.exists() or destination.is_symlink():
                raise ValueError("The destination appeared while the room was being made")
            os.rename(clone, destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--prepare", action="store_true", help="make the room and stop")
    parser.add_argument("--join", type=Path, metavar="DATA", help="add the studio to this room data folder")
    said = parser.parse_args()
    if said.join:
        data = said.join.resolve()
        if not (data/room.MANIFEST).is_file():
            raise SystemExit(f"{data} is not a Garden Room")
        keep = data.with_name(f"{data.name}-before-living-ink-{datetime.datetime.now():%Y%m%d-%H%M%S}")
        shutil.copytree(data, keep)
        join(data)
        print(f"Its earlier state is kept in {keep}")
        return
    source = ROOMS/SOURCE/"data"
    if not (source/room.MANIFEST).is_file():
        print("Preparing the Radiance room first…", flush=True)
        subprocess.run([sys.executable, "-B", str(REPO/"scripts/garden_radiance.py"), "--prepare"], check=True)
    visit(EDITION, "Garden Room with a Living Ink studio, made by scripts/garden_living_ink.py", lambda data: make(source, data), said.prepare)


def visit(edition, what, first_time, prepare=False, each_time=lambda data: None):
    """Open a room under its own lock, keeping what it was before. `first_time` makes its data, `each_time` tends them."""
    stage = ROOMS/edition
    stage.mkdir(parents=True, exist_ok=True)
    with (stage/".lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit("This room is already open.") from None
        if not (stage/"AGENTS.md").exists():
            (stage/"AGENTS.md").write_text(f"Playable {what}. Preserve authored work and all prior saves.\n")
        (stage/"saves").mkdir(exist_ok=True)
        for name in ("src", "imgui"):
            if not (stage/name).exists():
                (stage/name).symlink_to(REPO/name, target_is_directory=True)
        data, first = stage/"data", not (stage/"data").exists()
        exe = garden_room.build(stage, False) if first else garden_room.play_or_build(stage, True, False)
        if first:
            first_time(data)
        elif data.is_symlink() or not (data/room.MANIFEST).is_file():
            raise SystemExit("Unexpected room contents. They are left as they are.")
        elif not prepare:
            shutil.copytree(data, stage/f"before-{datetime.datetime.now():%Y%m%d-%H%M%S}")
        each_time(data)
        if prepare:
            return
        env = {k: v for k, v in os.environ.items() if not k.startswith("EARTHCALL_")}
        print("Opening the Garden Room. Keep this Terminal open while you are in it.", flush=True)
        import garden_live_stencil
        with (stage/"session.log").open("w") as log, garden_live_stencil.channel(data, env) as fds:
            result = subprocess.run([str(exe), ""], cwd=stage, env=dict(env, EARTHCALL_DATA=str(data)), check=False,
                                    stdout=log, stderr=subprocess.STDOUT, pass_fds=(lock.fileno(), *fds))
        if result.returncode:
            raise SystemExit(f"The room closed with {result.returncode}. See {stage/'session.log'}")


if __name__ == "__main__":
    main()
