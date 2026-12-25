"""Give an installed Living Ink its sound, keeping every painting in it. One time.

    python3 scripts/living_ink_sound.py [--dry-run] [--home FOLDER]

It edits the save as it stands and never seeds it again. Kept as they are: every pool of ink, the clock, the wheel,
the brush, and anything it does not know. Changed: the left strip of the desk, which gains a note button; the
Laws, which must still be the ones first installed; and the numbers that say what each mark already there sounds like.
Close Earthcall first: it holds the Zone in memory and would write the old one back. The files replaced are copied to
backups/ beside the saves, and put back if anything fails.

Reading and writing a save is Astra's, from garden_continuity.py.
Claude Code / Claude Opus 5.6 / session 6c2bd01e-f5ce-44bb-8cec-0d52f456ffc2 / 2026-12-24.
"""
import argparse
import copy
import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

import living_ink as ink
import living_ink_picture as p
from earthcall_data_home import data_root
from garden_continuity import law_file, load, store

FIRST = "8e91b1974a521d5565a8dac8a29f27b4e259f1eaced48c120089778e0b3371a9"                                  # of the 128 Laws as first installed
NODE = "astDefinition.pieces.{}.mathNode"


def look(tree, path):
    for step in path.strip(".").split("."):
        tree = tree[int(step)] if isinstance(tree, list) else tree[step]
    return tree


def write(tree, path, v):
    *way, last = path.strip(".").split(".")
    at = look(tree, ".".join(way)) if way else tree
    at[int(last) if isinstance(at, list) else last] = v


# What a Law says, as against what the engine adds when it saves one: its history, and descriptions made from this.
SAYS = ("conditionModel", "actionModel", "activation", "scope", "targets", "enabled", "authors")


def plain(x):
    if isinstance(x, dict):
        return {k: plain(v) for k, v in x.items() if not (k == "scale" and v == 1)}         # one is left unsaid by the engine
    return [plain(v) for v in x] if isinstance(x, list) else float(x) if type(x) is int else x


def digest(laws):
    said = [[law["identifier"], *(plain(law["law"][k]) for k in SAYS)] for law in laws]
    return hashlib.sha256(json.dumps(said, sort_keys=True).encode()).hexdigest()


def revised(old, new):
    """The Law on disk, history and all, saying what the new one says."""
    old = copy.deepcopy(old)
    old["law"].update({k: new["law"][k] for k in SAYS})
    for k in ("conditionDescriptions", "actionDescriptions"):
        old["law"].pop(k, None)
    return old


def painted(canvas, places):
    """The pools now on the page, as living_ink.score wants them."""
    inside, numbers = p.pool()[1], p.located(p.mark())[1]
    pools = []
    for slot in places["pools"]:
        pool = look(canvas, slot)
        pools.append(([look(pool, inside[k])*p.SOAK for k in "rgb"], [{k: look(pool, m + v) for k, v in numbers.items()} for m in inside["marks"]]))
    return pools


def canvases(being):
    """The painting, wherever the save holds it. Once a view of it has been borrowed, the engine saves it as a shared
    cell too, and on opening believes that one."""
    held = [b["value"] for b in being.get("propertyCellBindings", ()) if b["property"] == "canvas"]
    held.append(being["authoredProperties"]["canvas"])
    if any(h != held[0] for h in held):
        raise SystemExit("The save holds two different paintings. Nothing was changed.")
    return [h["v"] for h in held]


def nearest(colour): return min(p.INKS, key=lambda k: sum((a - b)**2 for a, b in zip(colour, p.INKS[k])))


def patched(zone):
    """The Zone with its sound. What it is given is left alone."""
    zone = copy.deepcopy(zone)
    room, rules = ink.seed([])
    new = room["world"]["objects"][0]["authoredProperties"]
    being, = (o for o in zone["world"]["objects"] if o["objectID"] == ink.INK)
    mine = being["authoredProperties"]
    if "ear" in mine:
        raise SystemExit("This Living Ink has its sound already. Nothing was changed.")
    (canvas, *copies), places = canvases(being), p.canvas([])[1]
    # The new strip takes over what the old one was showing. Its other numbers are where they were.
    old, strip = look(canvas, NODE.format(0)), look(new["canvas"]["v"], NODE.format(0))
    before = OLD_STRIP
    for k, at in before.items():
        path = places[k][0] if isinstance(places[k], list) else places[k]
        write(strip, path[len(NODE.format(0)):], look(old, at))
    for c in (canvas, *copies):
        write(c, NODE.format(0), copy.deepcopy(strip))
    pools = painted(canvas, places)
    said = {k: dict(t="double", v=float(v)) for k, v in ink.score(pools).items()}
    voice = lambda colour: dict(t="string", v=p.voice(nearest(colour)))
    said.update({f"sung.{i}": voice(colour) for i, (colour, _) in enumerate(pools)})
    said["voice"] = voice([look(mine["fresh"]["v"], NODE.format(0) + p.pool()[1][k])*p.SOAK for k in "rgb"])
    said["ear"] = dict(t="double", v=mine["clock"]["v"] - ink.EAR)
    for k, v in new.items():
        if k not in mine:
            mine[k] = said.get(k, v)
    if set(said) - set(mine):
        raise SystemExit("Some of the sound had no place to go.")
    names = [r["identifier"] for r in rules]
    if set(n for n in zone["lawRefs"] if n.startswith("living-ink-")) - set(names):
        raise SystemExit("The Zone names a Living Ink Law that this version does not know.")
    zone["lawRefs"] += [n for n in names if n not in zone["lawRefs"]]
    return zone, rules


def kept(old, new):
    """Everything the old Zone held is in the new one, save the strip."""
    old, new = copy.deepcopy(old), copy.deepcopy(new)
    a, b = (next(o for o in z["world"]["objects"] if o["objectID"] == ink.INK) for z in (old, new))
    for being in (a, b):
        for c in canvases(being):
            write(c, NODE.format(0), None)
    a, b = a.pop("authoredProperties"), b.pop("authoredProperties")
    lost = [k for k in a if b.get(k) != a[k]]
    refs = old.pop("lawRefs"), new.pop("lawRefs")
    return not lost and refs[1][:len(refs[0])] == refs[0] and old == new


# Where the first version's strip kept what a Law writes, from the front of the strip.
OLD_STRIP = dict(inkAt=".children.1.children.1.children.1.children.1.children.0.children.0.children.0.children.0.children.0.children.1.children.1.children.0.children.1.children.0.children.0.children.0.children.0.children.1.children.1.scalarForm.terms.0.c",
                 widthAt=".children.1.children.1.children.1.children.1.children.0.children.0.children.0.children.0.children.1.children.1.children.0.children.1.children.0.children.0.children.0.children.0.children.1.children.1.scalarForm.terms.0.c",
                 warn=".children.1.children.1.children.1.children.1.children.0.children.0.children.1.children.1.scalarForm.terms.0.c",
                 spin=".children.1.children.1.children.1.children.1.children.1.children.1.children.0.children.1.children.0.children.0.scalarForm.terms.0.c",
                 lean=".children.1.children.1.children.1.children.1.children.1.children.1.children.0.children.1.children.0.children.0.scalarForm.terms.1.c")


def main():
    options = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    options.add_argument("--dry-run", action="store_true")
    options.add_argument("--home", type=Path)
    said = options.parse_args()
    base = said.home or data_root()
    if any(subprocess.run(["pgrep", "-x", n], capture_output=True).returncode == 0 for n in ("earthcall", "earthcall_webgpu", "Earthcall")):
        raise SystemExit("Close Earthcall first. Nothing was changed.")
    path, = (base/"zones"/ink.ZONE).glob("zone.*")
    was = load(path)
    now, rules = patched(was)
    if not kept(was, now):
        raise SystemExit("The patch would lose something. Nothing was changed.")
    first = [n for n in was["lawRefs"] if n.startswith("living-ink-")]
    if digest([load(base/law_file(n)) for n in sorted(first)]) != FIRST:
        raise SystemExit("A Living Ink Law has been changed since it was installed. Nothing was changed, so that nobody's work is lost.")
    writes = {}
    for r in rules:
        file = base/law_file(r["identifier"])
        writes[file] = revised(load(file), r) if file.exists() else r
    writes[path] = now                                  # last, so that the Zone never names a Law that is not there
    fresh = [f for f in writes if not f.exists()]
    marks = sum(v["v"] < p.UNBORN/2 for k, v in next(o for o in now["world"]["objects"] if o["objectID"] == ink.INK)["authoredProperties"].items() if k.startswith("born."))
    print(f"{base}\n  {path.relative_to(base)}: {marks} marks kept, and given their notes; a note button on the desk\n"
          f"  {len(rules) - len(fresh)} Laws revised, their history kept, {len(fresh)} added\n  author {ink.AUTHOR} (Zach); injected by {ink.AGENT}")
    if said.dry_run:
        return
    store_away = base/"backups"/f"living-ink-{datetime.datetime.now():%Y%m%d-%H%M%S}"
    for file in writes:
        if file.exists():
            (store_away/file.relative_to(base)).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(file, store_away/file.relative_to(base))
    try:
        for file, record in writes.items():
            staged = file.with_name(".living-ink-staged" + file.suffix)
            store(staged, record)                       # reads itself back
            os.replace(staged, file)
        if load(path) != now or any(load(f) != r for f, r in writes.items()):
            raise ValueError("The saves do not read back as written.")
    except BaseException:
        for file in writes:
            saved = store_away/file.relative_to(base)
            shutil.copy2(saved, file) if saved.exists() else file.unlink(missing_ok=True)
        raise
    print(f"Done, and read back. What was replaced is in {store_away.relative_to(base)}.")


if __name__ == "__main__":
    main()
