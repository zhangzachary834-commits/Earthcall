"""Give an installed Living Ink its second, folded sheet, keeping the painting on the first. One time.

    python3 scripts/living_ink_second_sheet.py [--dry-run] [--home FOLDER]

It edits the save as it stands and never seeds it again. Kept as they are: every pool of ink, the clock, the wheel,
the brush, the sound, and anything it does not know. Changed: the first sheet's desk, which gains the button that
turns the page and a shorter timeline to make room for it; and the Laws, which must still be the ones last installed.
Added: the second sheet, its Laws, and what they remember. Close Earthcall first: it holds the Zone in memory and would
write the old one back. The files replaced are copied to backups/ beside the saves, and put back if anything fails.

Claude Code / Claude Opus 5.6 / session 6c2bd01e-f5ce-44bb-8cec-0d52f456ffc2 / 2026-12-26.
"""
import argparse
import copy
import datetime
import os
from pathlib import Path
import shutil
import subprocess

import living_ink as ink
import living_ink_picture as p
import living_ink_space as space
from earthcall_data_home import data_root
from garden_continuity import law_file, load, store
from living_ink_sound import NODE, canvases, digest, look, revised, write

DESK = ("inkAt", "widthAt", "warn", "sound", "paceAt", "spin", "lean")          # what the desk shows
AGENT = "Claude Code / Claude Opus 5.6 / Living Ink second sheet / 2026-12-26"
STRIPS = NODE.format(0), NODE.format(1)


def every(places, key): return [places[key]] if isinstance(places[key], str) else places[key]


def the_being(zone): return next(o for o in zone["world"]["objects"] if o["objectID"] == ink.INK)


def patched(zone):
    """The Zone with its second sheet, and the Laws. What it is given is left alone."""
    zone = copy.deepcopy(zone)
    being = the_being(zone)
    mine = being["authoredProperties"]
    if "sheet" in mine:
        raise SystemExit("This Living Ink has its second sheet already. Nothing was changed.")
    room, rules = ink.seed([], folded=space.opening())
    new = room["world"]["objects"][0]["authoredProperties"]
    before, after, behind = p.canvas([])[1], p.canvas([], leaf=True)[1], space.canvas()[1]
    if before["pools"] != after["pools"]:
        raise SystemExit("The painting would have to move. Nothing was changed.")

    held = canvases(being)
    shown = {k: look(held[0], every(before, k)[0]) for k in DESK}
    for c in held:
        for at in STRIPS:
            write(c, at, copy.deepcopy(look(new["canvas"]["v"], at)))
    for c, places in [*((c, after) for c in held), (new["mirror"]["v"], behind)]:
        for k, v in shown.items():
            for at in every(places, k):
                write(c, at, v)

    # The second sheet is taken up with the ink and the brush that are in the hand now.
    slot, inside = NODE.format(0), p.pool()[1]
    colour = [look(mine["fresh"]["v"], slot + inside[k]) for k in "rgb"]
    for k, v in zip("rgb", colour):
        write(new["mirrorFresh"]["v"], slot + space.pool()[1][k], v)
    name = ink.nearest([c*p.SOAK for c in colour])
    new["inkIs"] = dict(t="double", v=float(list(p.INKS).index(name) + 1))
    new["chord"] = copy.deepcopy(new[f"chord.{name}.6"])

    for k, v in new.items():
        mine.setdefault(k, v)
    names = [r["identifier"] for r in rules]
    if {n for n in zone["lawRefs"] if n.startswith("living-ink-")} - set(names):
        raise SystemExit("The Zone names a Living Ink Law that this version does not know. Nothing was changed.")
    zone["lawRefs"] += [n for n in names if n not in zone["lawRefs"]]
    return zone, rules


def kept(old, new):
    """Everything the old Zone held is in the new one, save the strips of the desk."""
    old, new = copy.deepcopy(old), copy.deepcopy(new)
    a, b = the_being(old), the_being(new)
    for being in (a, b):
        for c in canvases(being):
            for at in STRIPS:
                write(c, at, None)
    a, b = a.pop("authoredProperties"), b.pop("authoredProperties")
    refs = old.pop("lawRefs"), new.pop("lawRefs")
    return all(k in b and b[k] == a[k] for k in a) and refs[1][:len(refs[0])] == refs[0] and old == new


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
    first = sorted(n for n in was["lawRefs"] if n.startswith("living-ink-"))
    if digest([load(base/law_file(n)) for n in first]) != digest(sorted(ink.seed([])[1], key=lambda r: r["identifier"])):
        raise SystemExit("A Living Ink Law has been changed since it was installed. Nothing was changed, so that nobody's work is lost.")
    writes = {}
    for r in rules:
        file = base/law_file(r["identifier"])
        if not file.exists():
            writes[file] = dict(r, injected_by=AGENT)
        elif digest([load(file)]) != digest([r]):       # a Law that says the same as before is left alone
            writes[file] = revised(load(file), r)
    writes[path] = now                                  # last, so that the Zone never names a Law that is not there
    fresh = [f for f in writes if not f.exists()]
    marks = sum(the_being(now)["authoredProperties"][f"born.{i}"]["v"] < p.UNBORN/2 for i in range(p.POOLS*p.EACH))
    print(f"{base}\n  {path.relative_to(base)}: {marks} marks kept on the first sheet; a second sheet, a page-turning button\n"
          f"  {len(writes) - len(fresh) - 1} Laws revised, their history kept, {len(fresh)} added, {len(rules) - len(writes) + 1} left as they are\n"
          f"  author {ink.AUTHOR} (Zach); injected by {AGENT}")
    if said.dry_run:
        return
    store_away = base/"backups"/f"living-ink-{datetime.datetime.now():%Y%m%d-%H%M%S}"
    for file in writes:
        if file.exists():
            (store_away/file.relative_to(base)).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(file, store_away/file.relative_to(base))
    try:
        for file, record in writes.items():
            file.parent.mkdir(parents=True, exist_ok=True)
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
