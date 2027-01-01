"""One-time, local Garden Room v17 -> v19 -> v20 -> v21 -> v22 -> v23 forks for Zach's continuing Home.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-22 21:59 PST.
"""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile

HOME = Path("homes/SwatchHouse/home.ecform")
MANIFEST = Path("garden-room.json")
CHANGED = ("room-solid-search", "room-unlist", "room-stamp", "room-exhibit-request")
NOTICES = ("room-notice-true", "room-notice-false")
SIGN = "Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / continuity v19 2026-12-22"


def inventory(root):
    if not root.is_dir() or root.resolve() != root:
        raise ValueError(f"Missing or redirected room: {root}")
    result = {}
    for path in root.rglob("*"):
        if path.is_symlink() or not (path.is_dir() or path.is_file()):
            raise ValueError(f"Unexpected file in room: {path}")
        if path.is_file():
            result[path.relative_to(root)] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


def law_file(name):
    return Path("laws") / name / "law.json"


def load(path):
    def unique(items):
        result = dict(items)
        if len(result) != len(items):
            raise ValueError(f"Duplicate key in {path}")
        return result
    raw = path.read_bytes()
    if path.suffix == ".ecform":
        prefix = b"\x81\xadMigrationRoot"
        if not raw.startswith(prefix):
            raise ValueError(f"Unknown native envelope in {path}")
        n = {217:1, 218:2, 219:4}.get(raw[len(prefix)])
        start = len(prefix)+1
        if not n or int.from_bytes(raw[start:start+n],"big") != len(raw)-start-n:
            raise ValueError(f"Invalid native length in {path}")
        raw = raw[start+n:]
    return json.loads(raw, object_pairs_hook=unique)


def store(path, doc):
    raw = json.dumps(doc, ensure_ascii=False, allow_nan=False, separators=(",",":")).encode()
    if path.suffix == ".ecform":
        raw = b"\x81\xadMigrationRoot\xdb"+len(raw).to_bytes(4,"big")+raw
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    if load(path) != doc:
        raise ValueError(f"Failed round trip for {path}")


def stamp(root):
    entry = load(root/law_file("room-stamp"))["law"]["actionModel"]["children"][0]
    if entry["propertyName"] != "gallery.edition" or not entry["operand"]["v"]:
        raise ValueError("Unrecognized workshop edition")
    return entry["operand"]["v"]


def patch(room, work, seed, author):
    # Two disposable reference seeds provide a three-way comparison only.
    # The copied data tree remains authoritative, including logs and cell keys.
    references = []
    for updated in (False, True):
        ref = work / ("updated" if updated else "baseline")
        seed(ref, atelier=True, exhibition=True, pair=True, gallery=True, collection=True,
             pinning=True, coherent=True, compact=True, deferred=True, archived=True,
             discovery=True, live=True, rotation=True, providers=True, scoped=True,
             catalogs=True, projections=True, orientation=updated)
        references.append(ref)
    before, after = references
    edition = stamp(room)
    def model(ref, rel):
        # Only declaration documents contain this generated workshop key.
        return json.loads(json.dumps(load(ref/rel)).replace(stamp(ref),edition))

    manifest = load(room/MANIFEST)
    expected = model(before, MANIFEST)
    if manifest.get("author") != author or any(manifest.get(k)!=v for k,v in expected.items()
                                               if k!="copiedFrom"):
        raise ValueError("Local v17 route or template changes need reconciliation")
    revised = model(after, MANIFEST)
    templates = manifest["templates"]["SwatchHouse"]
    replacements = {r["identifier"]:r for r in revised["templates"]["SwatchHouse"]}
    for item in templates:
        law = item["law"]
        new = replacements[item["identifier"]]["law"]
        for key in ("actionModel","conditionModel"):
            if law[key] != new[key]:
                law[key] = new[key]
    manifest["continuity"] = dict(source="garden-room-exhibition-v17", injected_by=SIGN)
    store(room/MANIFEST, manifest)

    for name in CHANGED:
        rel = law_file(name)
        record = load(room/rel)
        old = model(before, rel)
        if (any(record.get(k)!=v for k,v in old.items() if k!="law") or
                any(record["law"].get(k)!=v for k,v in old["law"].items())):
            raise ValueError(f"Refusing to replace a locally changed Law: {name}")
        body = record["law"]
        body["actionModel"] = model(after,rel)["law"]["actionModel"]
        if "actionDescriptions" in body:
            body["actionDescriptions"] = [f"sequence({len(body['actionModel']['children'])})"]
        store(room/rel,record)

    home = load(room/HOME)
    donor = load(after/"homes/SwatchHouse/home.json")
    if home["identifier"]!="SwatchHouse" or home["authors"]!=[author] or (room/HOME.with_suffix(".json")).exists():
        raise ValueError("Ambiguous or unexpected Home")
    for dst,src,key,name in (
        (home["world"]["objects"],donor["world"]["objects"],"objectID","room-exhibit-notice"),
        (home["materials"],donor["materials"],"name","room-exhibit-notice-paint")):
        if any(item.get(key)==name for item in dst):
            raise ValueError(f"Name already in use: {name}")
        addition, = (item for item in src if item.get(key)==name)
        dst.append(addition)
    for name in NOTICES:
        rel = law_file(name)
        if name in home["lawRefs"] or (room/rel).parent.exists():
            raise ValueError(f"Existing notice Law: {name}")
        store(room/rel,load(after/rel))
        home["lawRefs"].append(name)
    store(room/HOME,home)


def patch_checked(room,work,seed,author,*,recheck=False):
    """Upgrade the search declarations, retaining prior signatures and history."""
    previous = 21 if recheck else 19
    marker = "recheckedSearch" if recheck else "checkedSearch"
    prerequisite = "distinctSearch" if recheck else "continuity"
    manifest = load(room/MANIFEST)
    home = load(room/HOME)
    path = law_file("room-solid-search")
    search = load(room/path)
    if (manifest.get("author")!=author or home.get("authors")!=[author] or
            home.get("identifier")!="SwatchHouse" or (room/HOME.with_suffix(".json")).exists() or
            marker in manifest or prerequisite not in manifest):
        raise ValueError(f"Unexpected v{previous} source")
    gallery = stamp(room)
    templates = manifest["templates"]["SwatchHouse"]
    selector, = (obj for obj in home["world"]["objects"] if obj["objectID"]=="room-next-solid")
    props = selector["authoredProperties"]
    for checked in (False,True):
        ref = work/("checked" if checked else "baseline")
        seed(ref,atelier=True,exhibition=True,pair=True,gallery=True,collection=True,
             pinning=True,coherent=True,compact=True,deferred=True,archived=True,
             discovery=True,live=True,rotation=True,providers=True,scoped=True,catalogs=True,
             projections=True,orientation=True,checked=checked or recheck,
             distinct=recheck,recheck=recheck and checked)
        def declaration(rel):
            return json.loads(json.dumps(load(ref/rel)).replace(stamp(ref),gallery))
        trial = declaration(MANIFEST)
        records = trial["templates"]["SwatchHouse"]
        body = declaration(path)
        if not checked:
            # v19 retained v17's injector signatures, logs and descriptions.
            def controls(r):
                return {k:v for k,v in r.items() if k!="injected_by"}
            # Continuations append new templates. Compare identities and full
            # declarations without moving any record in the author's manifest.
            def ordered(group):
                return sorted((controls(r) for r in group),key=lambda r:r["identifier"])
            if (ordered(templates)!=ordered(records) or
                    any(manifest.get(k)!=trial[k] for k in ("schema","source","predicate","routes")) or
                    any(search.get(k)!=v for k,v in body.items() if k not in ("law","injected_by")) or
                    any(search["law"].get(k)!=v for k,v in body["law"].items())):
                raise ValueError(f"Local v{previous} search changes need reconciliation")
            continue
        candidate = "room-solid-candidate-__WORK__"
        original, = (r for r in templates if r["identifier"]==candidate)
        revised, = (r for r in records if r["identifier"]==candidate)
        original["law"]["conditionModel"] = revised["law"]["conditionModel"]
        added = "room-solid-recheck-__WORK__" if recheck else "room-solid-account-__WORK__"
        extra, = (r for r in records if r["identifier"]==added)
        templates.append(extra)
        manifest[marker] = dict(source=f"garden-room-exhibition-v{previous}",
                                injected_by=trial["injected_by"] if recheck else SIGN.replace("v19","v20"))
        search["law"]["actionModel"] = body["law"]["actionModel"]
        if "actionDescriptions" in search["law"]:
            search["law"]["actionDescriptions"] = ["sequence(2)"]
        donor, = (o for o in load(ref/"homes/SwatchHouse/home.json")["world"]["objects"]
                  if o["objectID"]=="room-next-solid")
        keys = ("rechecked","spent") if recheck else ("emptyRank","winnerUnit","accounted")
        for key in keys:
            if key in props:
                raise ValueError("Existing search Property: "+key)
            props[key] = donor["authoredProperties"][key]
    store(room/MANIFEST,manifest)
    store(room/path,search)
    store(room/HOME,home)


def patch_distinct(room,work,seed,author):
    """Change only the accounting recipe. Never replace locally edited templates."""
    manifest = load(room/MANIFEST)
    if (manifest.get("author")!=author or "checkedSearch" not in manifest or
            "distinctSearch" in manifest):
        raise ValueError("Unexpected v20 source")
    home = load(room/HOME)
    selector, = (o for o in home["world"]["objects"] if o["objectID"]=="room-next-solid")
    if (home.get("authors")!=[author] or home.get("identifier")!="SwatchHouse"
            or (room/HOME.with_suffix(".json")).exists()
            or any(k.startswith("counted-") for k in selector["authoredProperties"])):
        raise ValueError("Unexpected v20 Home or occupied counting Properties")
    gallery = stamp(room)
    templates = manifest["templates"]["SwatchHouse"]
    name = "room-solid-account-__WORK__"
    original, = (r for r in templates if r["identifier"]==name)
    for distinct in (False,True):
        ref = work/("distinct" if distinct else "baseline")
        seed(ref,atelier=True,exhibition=True,pair=True,gallery=True,collection=True,
             pinning=True,coherent=True,compact=True,deferred=True,archived=True,
             discovery=True,live=True,rotation=True,providers=True,scoped=True,catalogs=True,
             projections=True,orientation=True,checked=True,distinct=distinct)
        trial = json.loads(json.dumps(load(ref/MANIFEST)).replace(stamp(ref),gallery))
        records = trial["templates"]["SwatchHouse"]
        account, = (r for r in records if r["identifier"]==name)
        if not distinct:
            if (original!=account or any(manifest.get(k)!=trial[k] for k in ("schema","source","predicate"))
                    or any(r["identifier"]=="room-solid-reset-__WORK__" for r in templates)):
                raise ValueError("Local v20 accounting changes need reconciliation")
            continue
        reset, = (r for r in records if r["identifier"]=="room-solid-reset-__WORK__")
        templates[templates.index(original)] = account
        templates.append(reset)
        manifest["distinctSearch"] = dict(source="garden-room-exhibition-v20",injected_by=trial["injected_by"])
    store(room/MANIFEST,manifest)


def patch_atomic(room,work,seed,author):
    """Opt just the rotating selection into scoped publication."""
    manifest = load(room/MANIFEST)
    if (manifest.get("author")!=author or "recheckedSearch" not in manifest or
            "atomicSearch" in manifest or manifest.get("schema")!=4):
        raise ValueError("Unexpected v22 source")
    ref = work/"baseline"
    seed(ref,atelier=True,exhibition=True,pair=True,gallery=True,collection=True,
         pinning=True,coherent=True,compact=True,deferred=True,archived=True,
         discovery=True,live=True,rotation=True,providers=True,scoped=True,catalogs=True,
         projections=True,orientation=True,checked=True,distinct=True,recheck=True)
    baseline = json.loads(json.dumps(load(ref/MANIFEST)).replace(stamp(ref),stamp(room)))
    def controls(data):
        return sorted(({k:v for k,v in r.items() if k!="injected_by"}
                       for r in data["templates"]["SwatchHouse"]),key=lambda r:r["identifier"])
    if (controls(manifest)!=controls(baseline) or
            any(manifest.get(k)!=baseline[k] for k in ("source","predicate","routes"))):
        raise ValueError("Local v22 search changes need reconciliation")
    route, = (r for r in manifest["routes"] if r["button"]=="room-next-solid")
    scope = "solid-rotation"
    route["readSet"] = dict(scope=scope,requiredSource=["forge.count"],
                            requiredMember=["shapeGardenGenerated","gallery.edition","listedAtHome"],
                            whenRead=["offerKey","offerOrder","gallery.serial"])
    candidate, = (r for r in manifest["templates"]["SwatchHouse"]
                  if r["identifier"]=="room-solid-candidate-__WORK__")
    group = candidate["law"]["actionModel"]["children"][0]["afterWrite"][0]
    group["validatedTogether"] = dict(scope=scope,writes=group.pop("bindTogether"))
    manifest["schema"] = 5
    manifest["atomicSearch"] = dict(source="garden-room-exhibition-v22",
                                    injected_by="Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-23")
    store(room/MANIFEST,manifest)


def fork(source, destination, seed, author, verify_history, *, checked=False, distinct=False, recheck=False, atomic=False):
    """Publish once under the caller's destination lock. Never merge on resume."""
    if destination.exists() or destination.is_symlink() or source.resolve()!=source:
        raise ValueError("Expected absent destination and a local source")
    distinct = distinct or recheck
    checked = checked or distinct
    previous, current = (22,23) if atomic else (21,22) if recheck else (20,21) if distinct else (19,20) if checked else (17,19)
    lock = source.parent/".lock"
    if lock.is_symlink():
        raise ValueError("Redirected source lock")
    with lock.open("rb") as handle:
        try:
            fcntl.flock(handle,fcntl.LOCK_SH|fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit(f"Close the running v{previous} room before the first v{current} launch.") from None
        original = inventory(source)
        if HOME not in original or Path("zones/PixelAtelier/zone.ecform") not in original:
            raise ValueError("Expected native Home and Pixel Atelier saves")
        with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
            work = Path(temp)
            clone = work/"copy"
            shutil.copytree(source,clone,symlinks=True)
            if inventory(clone)!=original:
                raise ValueError("Incomplete source copy")
            if atomic:
                patch_atomic(clone,work,seed,author)
            elif distinct and not recheck:
                patch_distinct(clone,work,seed,author)
            elif checked:
                patch_checked(clone,work,seed,author,recheck=recheck)
            else:
                patch(clone,work,seed,author)
            verify_history(clone,True,True)
            result = inventory(clone)
            edits = ("room-solid-search",) if checked else CHANGED
            additions = set() if checked or atomic else {law_file(n) for n in NOTICES}
            changed = {MANIFEST} if atomic or (distinct and not recheck) else {MANIFEST,HOME,*(law_file(n) for n in edits)}
            if (result.keys()-original.keys()!=additions or
                    original.keys()-result.keys() or
                    {k for k in original if original[k]!=result[k]}!=changed or
                    inventory(source)!=original):
                raise ValueError("Unexpected file change during continuity check")
            if destination.exists() or destination.is_symlink():
                raise ValueError("Destination appeared during preparation")
            os.rename(clone,destination)
            print(f"Continued v{previous} into v{current}. Verified {len(original)} source files.",flush=True)
