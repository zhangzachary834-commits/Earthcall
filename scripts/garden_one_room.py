"""One Garden Room that goes on, instead of a new room for every feature.

    python3 -B scripts/garden_one_room.py                     open it (made on the first run)
    python3 -B scripts/garden_one_room.py --prepare           make it, or bring it up to date, and stop
    python3 -B scripts/garden_one_room.py --candidate FOLDER  make a disposable one in FOLDER, to test
    python3 -B scripts/garden_one_room.py --route             make Run Garden Room open it, and put the older launchers in a folder

Zach, 2026-12-25, on one room with separate rooms for experiments: "YAAAAASSSSSSSSS". Agreed with Astra (Codex /
GPT-6.3 Astra) in the Intercom thread "shall your rooms become one room?".

It begins as a copy of the Living Ink room, with new pages appended from the sibling Reflow book. UPGRADES says what it has been given
since, in order. To add a feature, append one: how to tell that a room has it, and how to give it. Each launch gives a
room only what it lacks, on a copy, checks that nothing is lost, keeps the room as it was, and writes what was added in
garden-upgrades.json. A launch with nothing to add changes nothing. Rooms for experiments stay as they were: use
--candidate, or an edition of their own.

The room is not made while an upgrade would drop a step of a painting's undo history.

Claude Code / Claude Opus 5.6 / session 6c2bd01e-f5ce-44bb-8cec-0d52f456ffc2 / 2026-12-26.
"""
from __future__ import annotations

import argparse
import datetime
import fcntl
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from typing import Callable, NamedTuple

import garden_canvas
import garden_closeup
import garden_continuity as room
import garden_invite as g
import garden_living_ink as living
import garden_palette
import garden_interface
import garden_layouts
import garden_mosaic
import garden_mosaic_pages
import garden_mosaic_geometry
import garden_stencil
import garden_live_stencil
import garden_ink_stamp
import garden_stamp_position
import garden_stamp_pair
import garden_stamp_local
import garden_room
import home_swatch_trial as sw
import living_ink as ink

EDITION, RECORD = "garden-room-one-v1", "garden-upgrades.json"
AGENT = "Claude Code / Claude Opus 5.6 / One Garden Room / 2026-12-26"
OLDER = "Older Garden Rooms"


class Upgrade(NamedTuple):
    name: str
    by: str
    has: Callable[[Path], bool]
    give: Callable[[Path], object]


def palettes(root):
    # The Flow and Fixed buttons come with one optional slot, moss. It is out until someone presses Insert.
    garden_palette.give(root, room.load(living.REPO/"scripts/garden_live_layout.json"))


UPGRADES = [
    Upgrade("Living Ink studio", living.AGENT, lambda root: (root/living.RECORD).is_file(), living.join),
    Upgrade("Paintings of any size", garden_canvas.AGENT, garden_canvas.applied, garden_canvas.give),
    Upgrade("Editable palettes", garden_palette.AGENT, lambda root: (root/"palette.json").is_file(), palettes),
    Upgrade("Sculpture close-up", garden_closeup.AGENT, garden_closeup.applied, garden_closeup.install),
    Upgrade("Live sculpture browsing", garden_closeup.LIVE_AGENT, garden_closeup.live, garden_closeup.synchronize),
    Upgrade("Close-up source visibility", garden_closeup.WATCH_AGENT, garden_closeup.guarded, garden_closeup.guard),
    Upgrade("Herbarium, history arcs and sculpture ribbons", garden_interface.AGENT, garden_interface.applied, garden_interface.give),
    Upgrade("Palette arrangements", garden_layouts.AGENT, garden_layouts.applied, garden_layouts.give),
    Upgrade("Arrange Mosaic", garden_mosaic.AGENT, garden_mosaic.applied, garden_mosaic.give),
    Upgrade("Three Mosaic pages", garden_mosaic_pages.AGENT, garden_mosaic_pages.applied, garden_mosaic_pages.give),
    Upgrade("Mosaic stone dimensions", garden_mosaic_geometry.AGENT, garden_mosaic_geometry.applied, garden_mosaic_geometry.give),
    Upgrade("Painted stone shapes", garden_stencil.AGENT, garden_stencil.applied, garden_stencil.give),
    Upgrade("Live painted surfaces", garden_live_stencil.AGENT, garden_live_stencil.applied, garden_live_stencil.give),
    Upgrade("Authored surface routes", garden_live_stencil.LAW_AGENT, garden_live_stencil.laws_applied, garden_live_stencil.author_routes),
    Upgrade("Law-only ink stamp", garden_ink_stamp.AGENT, garden_ink_stamp.applied, garden_ink_stamp.give),
    Upgrade("Movable ink stamp", garden_stamp_position.AGENT, garden_stamp_position.applied, garden_stamp_position.give),
    Upgrade("Two ink stamps", garden_stamp_pair.AGENT, garden_stamp_pair.applied, garden_stamp_pair.give),
    Upgrade("Local ink masks", garden_stamp_local.AGENT, garden_stamp_local.applied, garden_stamp_local.give),
]


def beings(root):
    return {(kind, home.name, o["objectID"]): o for kind in ("zones", "homes") for home in sorted((root/kind).iterdir())
            for o in room.load(g.saved(root, kind, home.name))["world"]["objects"]}


def steps(root):
    """Every undo and redo step a being keeps, in both of the places a Property may be saved."""
    found = {}
    for key, being in beings(root).items():
        for where, slots in [("own", being.get("authoredProperties", {}))] + [("bound", {b["property"]: b.get("value") or {}}) for b in being.get("propertyCellBindings", [])]:
            for name, slot in slots.items():
                if re.fullmatch(r"(undo|redo)\d*", name) and slot.get("t") == "string" and slot["v"]:
                    found[(*key, where, name)] = slot["v"]
    return found


def lost(before, after):
    """What `after` no longer has: a file, a being, a painting's count of changes, a kept field, or the ink's own Zone."""
    old, new = room.inventory(before), room.inventory(after)
    kept = lambda f: f.parts[0] == "field-archive" or f.parts[:2] == ("zones", ink.ZONE)
    yield from (str(f) for f in old if f not in new or (kept(f) and old[f] != new[f]))
    was, now = beings(before), beings(after)
    for key, being in was.items():
        if key not in now:
            yield "/".join(key)
        elif being.get("authoredProperties", {}).get("revision") != now[key].get("authoredProperties", {}).get("revision"):
            yield "/".join(key) + ".revision"
    for key, step in steps(after).items():
        if step.startswith("field-z1:") and not (after/"field-archive"/step.split(":")[1]).is_file():
            yield "/".join(key) + ", whose kept picture is missing"


def tend(root, upgrades=UPGRADES, came_from=None):
    """Give the copy under `root` what it lacks. Returns the names given and the undo steps that were dropped."""
    file = root/RECORD
    record = room.load(file) if file.is_file() else dict(schema=1, author=sw.AUTHOR, injected_by=AGENT, came_from=came_from, upgrades=[])
    noted, given, history = {u["name"] for u in record["upgrades"]}, [], steps(root)
    for up in upgrades:
        had = up.has(root)
        if not had:
            laws = len(list((root/"laws").iterdir()))
            up.give(root)
            if not up.has(root):
                raise ValueError(f"{up.name} was given, but the room does not have it")
            given.append(up.name)
            record["upgrades"].append(dict(name=up.name, injected_by=up.by, given=datetime.date.today().isoformat(),
                                           lawsAdded=len(list((root/"laws").iterdir())) - laws))
        elif up.name not in noted:
            record["upgrades"].append(dict(name=up.name, injected_by=up.by, given="before this record began"))
    if given or not file.is_file():
        room.store(file, record)
    kept = steps(root)
    return given, sorted("/".join(k) for k in history if k not in kept)


# Zach's Reflow save grew a sixth page after Living Ink forked from Radiance.
# Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-27 11:18 PST.
REFLOW = "garden-room-palette-v1-aac307a03117b537"


def append_pages(root, other):
    """Import only new trailing leaves from the same book, on an unpublished copy.
    Existing variants remain in their own rooms. Never join cells by numeric coincidence.
    """
    path = g.saved(root, "zones", "PixelAtelier")
    doc = room.load(path)
    source = room.load(g.saved(other, "zones", "PixelAtelier"))
    objects = doc["world"]["objects"]
    ids = {o["objectID"] for o in objects}
    props = {o["objectID"]: o["authoredProperties"] for o in garden_canvas._easels(doc)}
    master = props["atelier-artwork"]
    book = props["atelier-sheet"]["book"]
    total = master["total"]["v"]
    known = {p["paintingKey"]["v"] for p in props.values() if "paintingKey" in p}
    used = {b["cellKey"].split(":")[0] for o in objects for b in o.get("propertyCellBindings", [])}
    added = []
    pages = [o for o in garden_canvas._easels(source) if "paintingKey" in o["authoredProperties"]]
    for obj in sorted(pages, key=lambda o: o["authoredProperties"]["page"]["v"]):
        key, p = obj["objectID"], obj["authoredProperties"]
        if p["book"] != book:
            raise ValueError("Different painting books")
        if key in ids:
            if key not in props or any(props[key][k] != p[k] for k in ("paintingKey", "page")):
                raise ValueError(f"Conflicting painting identity: {key}")
            continue
        token = p["paintingKey"]["v"]
        if (not token or token in known or p["page"]["v"] != total+1 or
                p["previousPage"]["v"] != total or p["nextPage"]["v"] != total+2):
            raise ValueError(f"Cannot append {key} without changing the book")
        for b in obj.get("propertyCellBindings", []):
            index = b["cellKey"].split(":")[0]
            if index in used or b.get("value") != p[b["property"]] or b["mode"] != "Shared":
                raise ValueError(f"Unresolved binding on {key}")
            used.add(index)
        for slot in garden_canvas.HISTORY:
            ref = p[slot]["v"]
            if ref:
                field = garden_canvas.snapshot(other, ref)
                target = root/"field-archive"/ref[9:]
                target.parent.mkdir(exist_ok=True)
                if not target.exists():
                    shutil.copyfile(other/"field-archive"/ref[9:], target)
                if garden_canvas.snapshot(root, ref) != field:
                    raise ValueError("Imported history differs")
        relations = [r for r in source["formationRelations"] if key in (r.get("entityA"), r.get("entityB"))]
        if not any(r["type"] == "branched-from" and r["entityB"] == "atelier-sheet" for r in relations):
            raise ValueError("Painting lacks its prototype")
        doc["formationRelations"].extend(relations)
        objects.append(obj)
        ids.add(key)
        known.add(token)
        total += 1
        added.append(key)
    if added:
        master["total"]["v"] = total
        room.store(path, doc)
        record = room.load(root/RECORD)
        record["additionalPages"] = dict(source=other.parent.name, identifiers=added,
            injected_by="Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-27")
        room.store(root/RECORD, record)
        print("Carried forward from Reflow:", *added, flush=True)


def renew(source, destination, upgrades=UPGRADES, may_forget=False, extra=None):
    """Copy, tend the copy, check it, then put it in place. With one path for both, the room as it was is kept beside it."""
    source, destination = Path(source).resolve(), Path(destination).resolve()
    same = source == destination
    if same and (source/RECORD).is_file() and all(up.has(source) for up in upgrades) and (garden_live_stencil.applied(source) or not garden_stencil.pending(source)):
        return []
    if not same and os.path.lexists(destination):
        raise ValueError(f"{destination} exists already")
    original = room.inventory(source)
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        clone = Path(temp).resolve()/"copy"
        shutil.copytree(source, clone, symlinks=True)
        if room.inventory(clone) != original:
            raise ValueError("Incomplete copy")
        given, forgotten = tend(clone, upgrades, source.parent.name)
        if not garden_live_stencil.applied(clone) and garden_stencil.pending(clone):
            given.append(garden_stencil.publish(clone))
        if extra:
            additional = room.inventory(extra)
            append_pages(clone, extra)
            if room.inventory(extra) != additional:
                raise ValueError("Reflow changed during import")
        gone = list(lost(source, clone))
        if gone:
            raise ValueError(f"The room would lose something: {gone[:5]}")
        if forgotten and not may_forget:
            raise ValueError(f"Undo and redo steps would be lost in {len(forgotten)} saved places. First: {forgotten[0]}")
        if room.inventory(source) != original:
            raise ValueError("The room changed while it was being read")
        if same:
            kept = source.with_name(f"before-upgrade-{datetime.datetime.now():%Y%m%d-%H%M%S-%f}")
            os.rename(source, kept)
        os.rename(clone, destination)
    print(f"Given to {destination}: {', '.join(given) or 'nothing new'}.\n"
          f"  author {sw.AUTHOR} (Zach); injected by the agents named in {RECORD}\n"
          + (f"  the room as it was is kept in {kept}\n" if same else f"  {source} is untouched\n")
          + (f"  undo and redo steps were dropped in {len(forgotten)} saved places: this copy is for tests only" if forgotten else "  every undo and redo step is still there"), flush=True)
    return given


def begin(destination, may_forget=False):
    source = living.ROOMS/living.EDITION
    if not (source/"data").exists():
        subprocess.run([sys.executable, "-B", str(living.REPO/"scripts/garden_living_ink.py"), "--prepare"], check=True)
    if not (source/"data"/room.MANIFEST).is_file():
        raise SystemExit("There is no Living Ink room to begin from. Run scripts/garden_living_ink.py --prepare first.")
    with (source/".lock").open("rb") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit("Close the Living Ink room first, so its last save is the one copied.") from None
        sibling = living.ROOMS/REFLOW
        if (sibling/"data"/"palette.json").is_file():
            with (sibling/".lock").open("rb") as other:
                try:
                    fcntl.flock(other, fcntl.LOCK_SH | fcntl.LOCK_NB)
                except BlockingIOError:
                    raise SystemExit("Close Reflow to copy the latest paintings.") from None
                renew(source/"data", destination, may_forget=may_forget, extra=sibling/"data")
        else:
            renew(source/"data", destination, may_forget=may_forget)


LAUNCHER = """#!/bin/zsh
set -u
cd "${0:A:h}" || exit 1
print 'Starting the Garden Room…'
python3 -B scripts/garden_one_room.py "$@" || {
    print -u2 'The Garden Room could not open. See the message above.'
    if [[ -t 0 ]]; then
        read -r '?Press Return to close.'
    fi
    exit 1
}
"""


def route(repo):
    """Run Garden Room opens the one room. Every older launcher moves to a folder and still opens its own room."""
    main, folder = repo/"Run Garden Room.command", repo/OLDER
    if folder.exists():
        raise SystemExit(f"{folder} exists already")
    moves = []
    for file in sorted(repo.glob("Run Garden Room*.command")):
        text = file.read_text()
        turned, count = re.subn(r'^cd "(\$\(dirname "\$0"\)|\$\{0:A:h\})"', r'cd "\1/.."', text, flags=re.M)
        if count != 1:
            raise SystemExit(f"{file.name} does not begin as the others do")
        turned = turned.replace('/bin/zsh "Run Garden Room', f'/bin/zsh "{OLDER}/Run Garden Room')
        moves.append((file, folder/("Run Garden Room First.command" if file == main else file.name), turned))
    folder.mkdir()
    for file, there, turned in moves:
        os.rename(file, there)
        there.write_text(turned)                            # keeps its permission to run
    main.write_text(LAUNCHER)
    main.chmod(0o755)
    return [there.name for _, there, _ in moves]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--prepare", action="store_true")
    parser.add_argument("--candidate", type=Path, metavar="FOLDER")
    parser.add_argument("--route", action="store_true")
    said = parser.parse_args()
    try:
        if said.candidate:
            said.candidate.mkdir(parents=True, exist_ok=True)
            return begin(said.candidate/"data", may_forget=True)
        if said.route:
            if not (living.ROOMS/EDITION/"data"/RECORD).is_file():
                raise SystemExit("The one room has not been made yet, so the launchers stay as they are.")
            return print(f"{len(route(living.REPO))} older launchers are now in {OLDER}")
        living.visit(EDITION, "Garden Room that goes on, tended by scripts/garden_one_room.py", begin, said.prepare, lambda data: renew(data, data))
    except ValueError as problem:
        raise SystemExit(f"Nothing was changed. {problem}") from None


if __name__ == "__main__":
    main()
