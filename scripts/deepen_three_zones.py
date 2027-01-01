#!/usr/bin/env python3
"""Deepen existing Zones with authored data: three at first, and The Merry Dancers since. No engine code.

    python3 scripts/deepen_three_zones.py                    # dry run: say what would be added
    python3 scripts/deepen_three_zones.py --apply            # patch the live data home
    python3 scripts/deepen_three_zones.py --apply --zone "Temple of Echoes"
    python3 scripts/deepen_three_zones.py --root saves --apply   # patch this checkout's snapshot

Quit Earthcall before --apply: a running app holds these Zones in memory, and its next Save
Zone would write over the patch.

This follows docs/architecture/law/FIRST_MOVER_AUTHORING.md section 7. It patches the file on
disk and never regenerates it:

  * it adds by stable id. A being, material, field or law that already exists is left exactly
    as it is, including one of these that a Person has since changed;
  * the one exception is a "mend". Zach asked for Celestial Zenith's stones, floor and altar on
    2026-12-23 ("YES STAND THE PILLARS UP AND FIX THE FLOOR AND ALTAR"), for its look on
    2026-12-31 ("MAKE THEM LOOK EVEN BETTER"), and that day for the light of the Temple's cube
    ("FIX THE TEMPLE CUBE") and for The Merry Dancers ("MAKE THE MERRY DANCERS ZONE WAY BETTER
    TOO"), and on 2027-01-01 for its sky and its mountains. A mend names every old value it may find and the new one. If a being holds anything
    else it has been changed since, and it is left alone and named;
  * before replacing a file it undoes every step on the new document and requires the result
    to equal the old one, then re-reads the staged bytes and compares again;
  * it refuses if the file on disk changed between being read and being replaced;
  * the previous file is copied to a backup outside the Zone's folder first;
  * Law files are written before the Zone that names them, so no Zone ever names a missing Law.

Author of record: Zach. Injected by: Claude Code / session_01XS3MrXotdYBaqrKqtcZUhm, 2026-12-23
to 2027-01-01.
"""
from __future__ import annotations

import argparse
import copy
import datetime
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import earthcall_data_home  # noqa: E402
import zone_temple_of_echoes  # noqa: E402
import zone_cavern_of_light  # noqa: E402
import zone_celestial_zenith  # noqa: E402
import zone_merry_dancers  # noqa: E402
from zone_deepening_math import ABSENT, AGENT, fingerprint, pv  # noqa: E402

BUILDERS = {m.ZONE: m.build for m in (zone_temple_of_echoes, zone_cavern_of_light, zone_celestial_zenith, zone_merry_dancers)}
STAMP = "2026-12-23T15:30:00-08:00"


class Refused(RuntimeError):
    pass


def msgpack_module():
    try:
        import msgpack
    except ImportError:
        raise Refused("this Zone is stored as .ecform, and reading that needs msgpack: python3 -m pip install msgpack") from None
    return msgpack


# The engine resolves zone.ecsave, then zone.ecform, then zone.json. An .ecform is a msgpack
# map with one key, MigrationRoot, holding the Zone's JSON text.
def read_doc(path: Path):
    raw = path.read_bytes()
    if path.suffix == ".json":
        return raw, json.loads(raw)
    outer = msgpack_module().unpackb(raw, raw=False)
    if set(outer) != {"MigrationRoot"}:
        raise Refused(f"{path}: not the .ecform layout this script knows ({sorted(outer)})")
    return raw, json.loads(outer["MigrationRoot"])


def step(x, k):
    """What a place inside x is called: its key, or in a list the id of what is there, which outlasts its number."""
    one = x[k] if isinstance(x, list) and isinstance(x[k], dict) else {}
    return next((one[key] for key in ("objectID", "name", "id") if isinstance(one.get(key), str)), k)


def on_one_line(raw: bytes, indent: int):
    """The places of an indented file that hold a list or a dictionary on a single line."""
    doc, found, way, counts = json.loads(raw), set(), [], {}
    for line in raw.decode().splitlines()[1:]:
        depth, said = (len(line) - len(line.lstrip(" "))) // indent - 1, line.strip().rstrip(",")
        if said in ("}", "]") or depth < 0:
            continue
        del way[depth:]
        inside = doc
        for k in way:
            inside = inside[k]
        if isinstance(inside, list):
            k, value = counts[depth], said
            counts[depth] += 1
        else:
            k, end = json.JSONDecoder().raw_decode(said)
            value = said[end:].lstrip(": ")
        way.append(k)
        counts[depth + 1] = 0
        if len(value) > 2 and value[0] in "{[":
            path, x = [], doc
            for k in way:
                path.append(step(x, k))
                x = x[k]
            found.add(tuple(path))
    return found


def encode(path: Path, doc, raw: bytes, added, undo=()) -> bytes:
    """Write doc the way the file was already written. In an indented file every line that was
    there stays as it was, and each added entry and each mended value takes one line of its own,
    so a diff shows exactly what arrived. One that an earlier patch wrote on a line stays on it."""
    compact = {"ensure_ascii": False, "separators": (",", ":")}
    if path.suffix != ".json":
        return msgpack_module().packb({"MigrationRoot": json.dumps(doc, **compact)}, use_bin_type=True)
    if not raw.startswith(b"{\n"):
        return json.dumps(doc, **compact).encode()
    slim, held = copy.deepcopy(doc), {}
    for i, (what, kind, oid, *path_) in enumerate(undo):
        if what == "key":
            where, name = slot(next(e for e in lists(slim)[kind][0] if e.get(lists(slim)[kind][1]) == oid), path_[0])
            if isinstance(where, dict) and isinstance(where.get(name), (dict, list)):          # else its container already has a line
                mark = f"@@mended:{i}@@"
                held[json.dumps(mark)] = json.dumps(where[name], **compact)
                where[name] = mark
    for kind, home, key in (("objects", slim["world"], "objectID"), ("materials", slim, "name"), ("spatialFields", slim, "id")):
        fresh = set(added[kind])
        for i, entry in enumerate(home.get(kind, [])):
            if entry.get(key) in fresh:
                mark = f"@@added:{kind}:{i}@@"
                held[json.dumps(mark)] = json.dumps(entry, **compact)
                home[kind][i] = mark
    indent = len(raw[2:]) - len(raw[2:].lstrip(b" "))
    lines = on_one_line(raw, indent)

    def keep(x, path):
        for name, value, where in [(step(x, k), x[k], k) for k in (x if isinstance(x, dict) else range(len(x)))]:
            if isinstance(value, (dict, list)) and path + (name,) in lines:
                mark = f"@@kept:{len(held)}@@"
                held[json.dumps(mark)] = json.dumps(value, **compact)
                x[where] = mark
            elif isinstance(value, (dict, list)):
                keep(value, path + (name,))
    keep(slim, ())
    text = json.dumps(slim, ensure_ascii=False, indent=indent)
    for mark, line in reversed(held.items()):                     # an entry before the values marked inside it
        text = text.replace(mark, line, 1)
    return (text + ("\n" if raw.endswith(b"\n") else "")).encode()


def lists(doc):
    """Each kind of entry: its name, the list that holds it, and the key that identifies it."""
    return {"objects": (doc["world"].setdefault("objects", []), "objectID"), "materials": (doc.setdefault("materials", []), "name"),
            "spatialFields": (doc.setdefault("spatialFields", []), "id"), "spatialRoot": ([doc["spatialRoot"]] if isinstance(doc.get("spatialRoot"), dict) else [], "id")}


def holds(value, was):
    if isinstance(was, dict) and "@@any" in was:
        return any(holds(value, one) for one in was["@@any"])
    if isinstance(was, dict) and "@@print" in was:
        return value is not ABSENT and fingerprint(value) == was["@@print"]
    if was is ABSENT or value is ABSENT:
        return was is value
    return fingerprint(value) == fingerprint(was)


def mend(new, extra):
    """Apply the named changes to entries that were already there. keys gives each place its old
    value and its new one; where a mend has prints instead, keys gives only the new ones, and each
    print stands for every old value together, as some earlier version left them. A new value of ABSENT takes the place away. Returns
    the undo record and the ids left alone because something in them is neither old nor new."""
    undo, left = [], []
    if "mends" not in extra:
        return undo, left
    home = lists(new)
    for one in extra.get("mends", []):
        entries, key = home[one["kind"]]
        entry = next((e for e in entries if e.get(key) == one["id"]), None)
        if entry is None:
            continue
        have = {k: slot(entry, k)[0].get(slot(entry, k)[1], ABSENT) for k in one["keys"]}
        wanted = one["keys"] if "print" in one else {k: now for k, (_, now) in one["keys"].items()}
        due = {k: now for k, now in wanted.items() if not holds(have[k], now)}
        if not due:
            continue
        if fingerprint(have) not in one["print"] if "print" in one else not all(holds(have[k], one["keys"][k][0]) for k in due):
            left.append(one["id"])
            continue
        for k, now in due.items():
            where, name = slot(entry, k)
            undo.append(("key", one["kind"], one["id"], k, where.get(name, ABSENT)))
            if now is ABSENT:
                del where[name]
            else:
                where[name] = copy.deepcopy(now)
        if "note" in one:                                     # who did this to a Person's being, and what it was
            if "authoredProperties" not in entry:
                undo.append(("key", one["kind"], one["id"], "authoredProperties", ABSENT))
                entry["authoredProperties"] = {}
            props = entry["authoredProperties"]
            said = props.get("mended_by", ABSENT)
            undo.append(("key", one["kind"], one["id"], "authoredProperties.mended_by", said))
            others = "" if said is ABSENT or str(said.get("v")).startswith(AGENT) else f"{said.get('v')} | "
            props["mended_by"] = pv("string", others + one["note"])
    for kind, oid, keys in extra.get("retired", []):
        entries, key = home[kind]
        i = next((i for i, e in enumerate(entries) if e.get(key) == oid), None)
        if i is None:
            continue
        if not all(holds(entries[i].get(k, ABSENT), was) for k, was in keys.items()):
            left.append(oid)
            continue
        undo.append(("retired", kind, oid, i, entries.pop(i)))
    if "last" in extra:
        oid, prefix = extra["last"]
        entries = home["objects"][0]
        at = next((i for i, e in enumerate(entries) if e["objectID"] == oid), None)
        before = max((i for i, e in enumerate(entries) if e["objectID"].startswith(prefix)), default=-1)
        if at is not None and at < before:
            undo.append(("moved", "objects", oid, at, before))
            entries.insert(before, entries.pop(at))
    return undo, left


def slot(entry, path):
    """The dictionary and key a mend's path names, such as shape.kind."""
    if "." in path:
        first, rest = path.split(".", 1)
        return entry[first], rest
    return entry, path


def unmend(new, undo):
    d = copy.deepcopy(new)
    if not undo:
        return d
    home = lists(d)
    for step in reversed(undo):
        entries, key = home[step[1]]
        if step[0] == "key":
            where, name = slot(next(e for e in entries if e[key] == step[2]), step[3])
            if step[4] is ABSENT:
                del where[name]
            else:
                where[name] = step[4]
        elif step[0] == "retired":
            entries.insert(step[3], step[4])
        else:
            entries.insert(step[3], entries.pop(step[4]))
    return d


def merge(doc, extra):
    """Return (new document, what was added). Existing entries are never touched here."""
    new, added = copy.deepcopy(doc), {"objects": [], "materials": [], "spatialFields": [], "rootProperties": [], "lawRefs": []}
    world = new.setdefault("world", {})
    for kind, home, key in (("objects", world, "objectID"), ("materials", new, "name"), ("spatialFields", new, "id")):
        have = {e.get(key) for e in home.get(kind, [])}
        fresh = [e for e in extra[kind] if e[key] not in have]
        if fresh:
            home.setdefault(kind, []).extend(fresh)
            added[kind] = [e[key] for e in fresh]
    root = new.get("spatialRoot")
    if not isinstance(root, dict):
        raise Refused("the Zone has no spatialRoot to carry its reach of sight; open and save it once in Earthcall first")
    props = root.setdefault("authoredProperties", {})
    for k, value in extra["rootProperties"].items():
        if k not in props:
            props[k] = value
            added["rootProperties"].append(k)
    refs = new.setdefault("lawRefs", [])
    for one in extra["laws"]:
        if one["identifier"] not in refs:
            refs.append(one["identifier"])
            added["lawRefs"].append(one["identifier"])
    return new, added


def without(doc, added, original):
    """Take exactly the additions back out, including containers that did not exist before."""
    d = copy.deepcopy(doc)
    for kind, home, was, key in (("objects", d["world"], original.get("world", {}), "objectID"),
                                 ("materials", d, original, "name"), ("spatialFields", d, original, "id")):
        gone = set(added[kind])
        if kind in home:
            home[kind] = [e for e in home[kind] if e.get(key) not in gone]
            if kind not in was:
                del home[kind]
    if "world" not in original:
        del d["world"]
    for k in added["rootProperties"]:
        del d["spatialRoot"]["authoredProperties"][k]
    if "authoredProperties" not in original.get("spatialRoot", {}):
        d["spatialRoot"].pop("authoredProperties", None)
    d["lawRefs"] = [r for r in d["lawRefs"] if r not in added["lawRefs"]]
    if "lawRefs" not in original:
        del d["lawRefs"]
    return d


def replace_atomically(path: Path, data: bytes):
    staged = path.with_name(f".{path.name}.staged-{os.getpid()}")
    with open(staged, "wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.replace(staged, path)


def deepen(root: Path, name: str, apply: bool, backups: Path) -> str | None:
    """Patch one Zone. Returns what its new look needs of the engine, if it changes and needs anything."""
    folder = root / "zones" / name
    print(f"\n{name}")
    if (folder / "zone.ecsave").exists():
        raise Refused(f"{folder}/zone.ecsave would be loaded first and this script cannot patch that format")
    files = [folder / f for f in ("zone.ecform", "zone.json") if (folder / f).exists()]
    if not files:
        print("  no such Zone here; nothing done")
        return None
    extra = BUILDERS[name](STAMP)

    plan = []
    for path in files:
        raw, doc = read_doc(path)
        try:
            new, added = merge(doc, extra)
        except Refused as why:
            if path.name == "zone.json" and len(files) > 1:
                print(f"  {path.name}: left alone ({why}); the engine loads {files[0].name}")
                continue
            raise
        undo, left = mend(new, extra)
        if without(unmend(new, undo), added, doc) != doc:
            raise Refused(f"{path}: the changes do not come back out cleanly; nothing written")
        counts = ", ".join(f"{len(v)} {k}" for k, v in added.items() if v) or "nothing (already here)"
        print(f"  {path.name}: adds {counts}")
        why, groups = {(one["kind"], one["id"]): one["why"] for one in extra.get("mends", [])}, {}
        for step in undo:
            verb = {"retired": extra.get("retiredWhy"), "moved": "is drawn last"}.get(step[0]) or why[step[1:3]]
            groups.setdefault(verb, {})[step[2]] = None
        for verb, ids in groups.items():
            print(f"    {verb}: {', '.join(ids)}")
        for oid in left:
            print(f"    {oid}: changed since, so left as it is")
        plan.append((path, raw, doc, new, added, undo))

    mended_laws = []
    for one, mark in extra.get("lawMends", []):
        target = root / "laws" / one["identifier"] / "law.json"
        if not target.exists():
            continue
        old_raw = target.read_bytes()
        old = json.loads(old_raw)
        if fingerprint(old["law"].get("actionModel")) == mark:
            mended_laws.append((target, one, old_raw))
            print(f"  {one['identifier']}: mends it")
        elif fingerprint(old["law"].get("actionModel")) != fingerprint(one["law"]["actionModel"]):
            print(f"  {one['identifier']}: changed since, so left as it is")
    new_laws = []
    for one in extra["laws"]:
        target = root / "laws" / one["identifier"] / "law.json"
        if target.exists():
            if target not in [m[0] for m in mended_laws]:
                print(f"  {one['identifier']}: already here, left as it is")
        else:
            new_laws.append((target, one))
            print(f"  {one['identifier']}: {'writing' if apply else 'would write'}")
    needs = extra.get("needs") if any(undo or any(added.values()) for *_, added, undo in plan) else None
    if not apply:
        return needs

    for target, one, old_raw in mended_laws:
        keep = backups / "laws" / one["identifier"] / "law.json"
        keep.parent.mkdir(parents=True, exist_ok=True)
        keep.write_bytes(old_raw)
        replace_atomically(target, (json.dumps(one, ensure_ascii=False, indent=2) + "\n").encode())
    for target, one in new_laws:                              # dependencies first
        target.parent.mkdir(parents=True, exist_ok=True)
        replace_atomically(target, (json.dumps(one, ensure_ascii=False, indent=2) + "\n").encode())
    for path, raw, doc, new, added, undo in plan:
        if not any(added.values()) and not undo:
            continue
        data = encode(path, new, raw, added, undo)
        probe = path.with_name(f".{path.stem}.check-{os.getpid()}{path.suffix}")
        probe.write_bytes(data)
        try:
            _, back = read_doc(probe)
        finally:
            probe.unlink()
        if back != new or without(unmend(back, undo), added, doc) != doc:
            raise Refused(f"{path}: the staged bytes do not read back to the same Zone; nothing written")
        if path.read_bytes() != raw:
            raise Refused(f"{path}: changed on disk while this ran. Is Earthcall open? Nothing written")
        keep = backups / name / path.name
        keep.parent.mkdir(parents=True, exist_ok=True)
        keep.write_bytes(raw)
        replace_atomically(path, data)
        print(f"  {path.name}: patched ({len(raw):,} -> {len(data):,} bytes); the old file is at {keep}")
    return needs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, help="a saves root holding zones/ and laws/ (default: the live data home)")
    ap.add_argument("--zone", action="append", choices=sorted(BUILDERS), help="only this Zone; may repeat")
    ap.add_argument("--apply", action="store_true", help="write; without it nothing is changed")
    ap.add_argument("--backups", type=Path, help="where old Zone files go (default: beside the root, never inside it)")
    a = ap.parse_args()
    root = (a.root or earthcall_data_home.data_root()).expanduser().resolve()
    if not (root / "zones").is_dir():
        sys.exit(f"refused: {root} holds no zones/ folder")
    when = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    backups = (a.backups or root.parent / "Earthcall-zone-backups" / f"deepen-three-zones-{when}").expanduser().resolve()
    if root == backups or root in backups.parents:
        sys.exit("refused: backups must be outside the saves root, or Earthcall would load them as Zones")
    print(f"{'Patching' if a.apply else 'Dry run on'} {root}")
    failed, needs = False, {}
    for name in a.zone or list(BUILDERS):
        try:
            needs[name] = deepen(root, name, a.apply, backups)
        except Refused as why:
            failed = True
            print(f"  REFUSED: {why}")
    if not a.apply:
        print("\nNothing was written. Add --apply to write.")
    for name, what in needs.items():
        if what:
            print(f"\nBefore you go in: {name} needs {what}.")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
