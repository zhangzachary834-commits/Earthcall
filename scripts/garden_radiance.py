#!/usr/bin/env python3
"""Garden Radiance: the look of Astra's Garden Room, laid over it and nothing else.

    python3 -B scripts/garden_radiance.py            open the radiant room (made on the first run)
    python3 -B scripts/garden_radiance.py --prepare  make it and stop
    python3 -B scripts/garden_radiance.py --dress D  dress the room data folder D, in place

Zach, 2026-12-23: "MAKE EVERYTHING SHES BEEN WORKING ON AESTHETICALLY WAY MORE BEAUTIFUL AND AWE
INSPIRING ... DONT TOUCH THE UNDERLYING FUNCTIONALITY FOR NOW THOUGH".

So the room underneath stays Astra's (Codex / GPT-6.3 Astra; scripts/garden_room.py). The first run
copies the newest saved room, v23, into a folder of its own, dresses the copy, proves that only its
look changed (`compare`), and only then puts it in place. v23 is read, never written.

What is added is scenery the pointer passes through, light, and one small glow a room. What is
changed is the paint of buttons, the panels of the Ink studio, captions its font could not draw,
and Astra's own five pictures. Every Law, route, relation, name, place and size stays hers.

Claude Code / session_01XS3MrXotdYBaqrKqtcZUhm / 2026-12-24.
"""
from __future__ import annotations

import argparse
import copy
import fcntl
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import uuid

import garden_canvas
import garden_continuity as room
import garden_radiance_art as art
import garden_radiance_plates as plates
import garden_radiance_scenes as scenes
from garden_radiance_math import AGENT, COMMISSION, PREFIX, deep
from home_swatch_trial import AUTHOR

REPO = Path(__file__).resolve().parent.parent
SOURCE = "garden-room-exhibition-v23"
EDITION = "garden-room-radiance-v1"
RECORD = Path("garden-radiance.json")
SCENES = {Path("homes/SwatchHouse/home"): scenes.home, Path("zones/ShapeGarden/zone"): scenes.garden,
          Path("zones/TideStudio/zone"): scenes.tide, Path("zones/PixelAtelier/zone"): scenes.atelier,
          Path("zones/BasicPixelChanger/zone"): scenes.ink}
LOOK = ("faceTextures", "baseColor", "opacity", "textureResolution")      # what a plate may change


def documents(root):
    """Every Zone and Home of the room, in whichever of the two forms it was last saved."""
    return sorted(p for folder in ("homes", "zones") for p in (root/folder).rglob("*") if p.suffix in (".json", ".ecform"))


def ours(thing):
    return str(thing.get("objectID") or thing.get("name") or thing.get("id") or "").startswith(PREFIX)


def lay(doc, key, added):
    """Put this scene's things into a list, taking out an earlier dressing's first."""
    doc[key] = [x for x in doc.get(key) or [] if not ours(x)] + added


def dress(root, author=AUTHOR):
    """Dress every room under `root`. Returns what was done, document by document."""
    marks, report = art.originals(), {}
    for path in documents(root):
        doc = room.load(path)
        build = SCENES.get(path.relative_to(root).with_suffix(""))
        pictures = art.repaint(doc, marks)
        if build is None and not pictures:
            continue
        entry = report[str(path.relative_to(root))] = {"pictures": pictures, "scenery": [], "plates": []}
        if build is not None:
            entry["plates"] = plates.dress_buttons(doc, glaze=("atelier-ink-",))
            if build is scenes.ink:
                entry["plates"] += plates.dress_ink(doc)
            scene = build(author)
            lay(doc["world"], "objects", scene["objects"])
            lay(doc, "materials", scene["materials"])
            lay(doc, "spatialFields", scene["spatialFields"])
            entry["scenery"] = [x.get("objectID") or x["id"] for x in scene["objects"] + scene["spatialFields"]]
        room.store(path, doc)
    if not any(entry["scenery"] for entry in report.values()):
        raise ValueError("No Garden Room here to dress")
    return report


def essence(doc, dressed, names):
    """The document with its look taken off: what must be the same before and after."""
    doc = copy.deepcopy(doc)
    objects = doc["world"]["objects"] = [o for o in doc["world"]["objects"] if not ours(o)]
    worn = {o.get("materialId", "").removeprefix("material.") for o in objects if o["objectID"] in dressed}
    for being in objects:
        props = being.get("authoredProperties", {})
        said = props.pop(plates.SAID, None) or next(
            (props[k] for k in ("label2D", "controlLabel", "displayName") if props.get(k, {}).get("v")), None)
        being["says"] = said and said["v"]
        props.pop("label2D", None)
        if being["objectID"] in dressed:
            props.pop("border.visible", None)
            being.pop("textureResolution", None)
        if not props:
            being.pop("authoredProperties", None)
    for key in ("materials", "spatialFields"):
        kept = [x for x in doc.pop(key, None) or [] if not ours(x)]
        if kept:
            doc[key] = [{k: v for k, v in x.items() if not (key == "materials" and x["name"] in worn and k in LOOK)} for x in kept]

    def walk(x):
        if isinstance(x, dict):
            if x.get("t") == "vector_field" and isinstance(x.get("v"), dict) and "astDefinition" in x["v"]:
                known = names.get(deep.fingerprint(x["v"]["astDefinition"]))
                return dict(x, v=dict(x["v"], astDefinition=known)) if known else x
            return {k: walk(v) for k, v in x.items()}
        return [walk(v) for v in x] if isinstance(x, list) else x
    return walk(doc)


def compare(before, after, report):
    """Raise unless `after` is `before` with nothing but its look changed."""
    old, new = room.inventory(before), room.inventory(after)
    if old.keys() - {RECORD} != new.keys() - {RECORD}:
        raise ValueError(f"Files appeared or went: {sorted(map(str, old.keys() ^ new.keys()))}")
    moved = {str(k) for k in old if k != RECORD and old[k] != new[k]}
    if moved - report.keys():
        raise ValueError(f"Changed without being dressed: {sorted(moved - report.keys())}")
    names = {}
    for mark, paint in art.originals().items():
        names[mark] = paint.__name__
        art.gm.begin()
        names[deep.fingerprint(paint())] = paint.__name__
    for name in moved:
        dressed = set(report[name]["plates"])
        if essence(room.load(before/name), dressed, names) != essence(room.load(after/name), dressed, names):
            raise ValueError(f"More than its look changed in {name}")


def record(root, report, source):
    """What was done, and by whom. A second dressing finds the plates already on, so it adds to the first's list."""
    earlier = room.load(root/RECORD)["documents"] if (root/RECORD).is_file() else {}
    for name, entry in report.items():
        for key in ("pictures", "plates"):
            entry[key] = entry[key] + [x for x in earlier.get(name, {}).get(key, []) if x not in entry[key]]
    room.store(root/RECORD, dict(schema=1, look="Garden Radiance v1", source=source, author=AUTHOR, injected_by=AGENT,
                                 commission=COMMISSION, documents=report))


def continue_room(source, destination):
    """Copy the saved room, dress the copy, prove it, then rename it into place."""
    with (source.parent/".lock").open("rb") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit("Close the running Garden Room first, so its last save is the one continued.") from None
        original = room.inventory(source)
        with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
            clone = Path(temp).resolve()/"copy"
            shutil.copytree(source, clone, symlinks=True)
            if room.inventory(clone) != original:
                raise ValueError("Incomplete source copy")
            report = dress(clone)
            compare(source, clone, report)
            record(clone, report, source.parent.name)
            if room.inventory(source) != original:
                raise ValueError("The source changed while it was being read")
            if destination.exists() or destination.is_symlink():
                raise ValueError("Destination appeared during preparation")
            os.rename(clone, destination)
    print(f"Dressed a copy of {source.parent.name}. Checked {len(original)} files; only looks changed.", flush=True)
    return report


def dress_in_place(data):
    data = data.resolve()
    if not (data/room.MANIFEST).is_file():
        raise SystemExit(f"{data} is not a Garden Room")
    keep = data.with_name(f"{data.name}-before-radiance-{uuid.uuid4()}")
    shutil.copytree(data, keep)
    report = dress(data)
    compare(keep, data, report)
    record(data, report, keep.name)
    print(f"Dressed {data}\nIts earlier state is kept in {keep}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--prepare", action="store_true", help="Make the radiant room and stop")
    parser.add_argument("--rebuild", action="store_true", help="Bring the window up to date with the source before opening it")
    parser.add_argument("--dress", type=Path, metavar="DATA", help="Dress this room data folder, keeping a copy of it beside it")
    parser.add_argument("--palette", action="store_true", help="Open an independent copy with editable palettes")
    parser.add_argument("--palette-layout", type=Path, help="Author palette placement in a separate copy per JSON layout")
    parser.add_argument("--herbarium", action="store_true", help="Try the native leaf palette in a separate Radiance copy")
    args = parser.parse_args()
    if args.herbarium:
        if args.palette_layout:
            parser.error("Herbarium uses the two-column live layout")
        args.palette = True
    if args.palette_layout:
        args.palette = True
    if args.palette and args.dress:
        parser.error("Palette editions always work on a copy")
    if args.dress:
        dress_in_place(args.dress)
        return
    import garden_room
    parent = REPO/"scratch/capture-verification"
    source, stage = parent/SOURCE, parent/EDITION
    if args.palette:
        import garden_palette
        import hashlib
        layouts = room.load(args.palette_layout) if args.palette_layout else {}
        edition = "garden-room-palette-v1"
        if layouts:
            edition += "-" + hashlib.sha256(json.dumps(layouts, sort_keys=True).encode()).hexdigest()[:16]
        if args.herbarium:
            edition = "garden-herbarium-v1"
        source, stage = stage, parent/edition
        if not (source/"data"/room.MANIFEST).is_file():
            subprocess.run([sys.executable, "-B", __file__, "--prepare"], check=True)
        print(f"Palette room: {stage}", flush=True)
    if not (source/"data"/room.MANIFEST).is_file():
        print("Preparing Garden Room v23 first…", flush=True)
        subprocess.run([sys.executable, "-B", str(REPO/"scripts/garden_room.py"), "--atomic", "--prepare"], check=True)
    stage.mkdir(parents=True, exist_ok=True)
    if stage.resolve() != stage:
        raise SystemExit("Refusing a redirected room directory")
    with (stage/".lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit("The radiant room is already open") from None
        if not (stage/"AGENTS.md").exists():
            (stage/"AGENTS.md").write_text("Playable Garden Room, dressed by scripts/garden_radiance.py. "
                                           "Preserve authored work and all prior saves.\n")
        (stage/"saves").mkdir(exist_ok=True)
        for name in ("src", "imgui"):
            if not (stage/name).exists():
                (stage/name).symlink_to(REPO/name, target_is_directory=True)
        exe, prepared, data = stage/"GardenRoom", source/"GardenRoom", stage/"data"
        if not exe.exists() and prepared.is_file() and not prepared.is_symlink():
            shutil.copy2(prepared, exe)                       # build() keeps it if it is newer than the source
        first = args.rebuild or not data.exists()
        exe = garden_room.build(stage, False) if first else garden_room.play_or_build(stage, True, False)
        if not data.exists():
            if args.herbarium:
                import garden_herbarium
                garden_herbarium.prepare(source/"data", data)
            elif args.palette:
                garden_palette.prepare(source/"data", data, layouts)
            else:
                continue_room(source/"data", data)
        elif data.is_symlink() or not (data/room.MANIFEST).is_file() or any(p.is_symlink() for p in data.rglob("*")):
            raise SystemExit("Unexpected room contents. Preserving them untouched.")
        elif not args.prepare:
            shutil.copytree(data, stage/("before-"+str(uuid.uuid4())))
        try:
            garden_canvas.give(data)                          # once: paintings gain a size of their own
        except ValueError as problem:                         # the room is untouched, and still opens
            print(f"Painting sizes were not added: {problem}", flush=True)
        if args.prepare:
            return
        env = {k: v for k, v in os.environ.items() if not k.startswith("EARTHCALL_")}
        print("Opening the radiant Garden Room. Keep this Terminal open while you are in it.", flush=True)
        with (stage/"session.log").open("w") as log:
            result = subprocess.run([str(exe), ""], cwd=stage, env=dict(env, EARTHCALL_DATA=str(data)), check=False,
                                    stdout=log, stderr=subprocess.STDOUT, pass_fds=(lock.fileno(),))
        if result.returncode:
            raise SystemExit(f"The room closed with {result.returncode}. See {stage/'session.log'}")


if __name__ == "__main__":
    main()
