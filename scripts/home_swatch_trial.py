"""Seed only disposable digital Home trials. Adapted from Sixth-One's Chess Study authoring."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

AUTHOR = "did:earthcall:dmvokvvtp4jwmhhkyzv23xanzyukspdv5aykm7okru3mdidyncga"
INJECTOR = "Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-11 20:43 PST"

SOURCE = "@home-palette.home-swatch.ink"


def value(v):
    if isinstance(v, tuple):
        return dict(t="vec3", x=v[0], y=v[1], z=v[2])
    return dict(t="string", v=v)


def cell(path, source, mode):
    # Exact existing ActionNode::{shareCell,weakCell,copyCell} serialization.
    return {"kind": 8, "path": path,
            "function": {"input": "x", "pieces": [{"mathNode": {"op": 1, "var": "_cell_src"}}]},
            "bindings": {"_cell_src": {"path": source, "mode": mode}}}


def identity(identifier):
    return {"kind": 8, "otherId": identifier}


def relation(a, b, kind):
    return {"entityA": a, "entityB": b, "type": kind, "directed": True,
            "weight": 1.0, "authors": [AUTHOR], "injected_by": INJECTOR}


def data_object(identifier, properties):
    # A zero-area, offscreen compatibility carrier, not a new rendered board.
    return {"objectID": identifier, "shapeKind": 12, "shapeParams": [0.0] * 11,
            "x2D": -10000.0, "y2D": -10000.0,
            "authors": [AUTHOR], "injected_by": INJECTOR,
            "authoredProperties": {k: value(v) for k, v in {
                **properties, "authoring.person": AUTHOR, "authoring.firstMover": INJECTOR}.items()}}


def law(identifier, subject, condition, actions, *, event=None):
    return {"identifier": identifier, "authors": [AUTHOR], "injected_by": INJECTOR,
            "law": {"id": identifier, "name": identifier, "authors": [AUTHOR],
                    "authority": 0, "enabled": True, "activation": 0 if event else 2,
                    "scope": 1, "drives": False, "retrigger": 0, "targets": [subject],
                    "conditionModel": condition,
                    "actionModel": {"kind": 5, "children": actions}},
            "triggers": [event] if event else []}


def zone(identifier, objects, refs, relations):
    return {"identifier": identifier, "name": identifier, "owner": AUTHOR,
            "authors": [AUTHOR], "injected_by": INJECTOR,
            "parentZone": "", "scope": "Local", "qualities": {"ownerKind": "person"},
            "lawRefs": refs, "materials": [], "formationRelations": relations,
            "world": {"objects": objects}}


def write(root, kind, name, data):
    folder = root / (kind + "s") / name
    folder.mkdir(parents=True)
    (folder / (kind + ".json")).write_text(json.dumps(data, indent=2, allow_nan=False))


def participant(handle, mode):
    return {"kind": 3, "children": [
        identity(handle),
        {"kind": 2, "relationType": mode + "-palette", "otherId": "home-palette"},
    ]}


def seed(root):
    swatch = data_object("home-swatch", {"ink": (1, 1, 1)})
    write(root, "zone", "home-palette", zone("home-palette", [swatch], [], []))
    for zid, handle, mode in [("home-picker", "swatch-editor", "share"),
                              ("home-preview", "swatch-view", "weak")]:
        bind = zid + "-bind"
        refs = [bind]
        props = {"ink": (0, 0, 0)}
        write(root, "law", bind, law(bind, handle, participant(handle, mode),
                                      [cell("ink", SOURCE, mode)]))
        if mode == "weak":
            props["sample"] = (0, 0, 0)
            refs.append("home-sample")
            write(root, "law", "home-sample", law("home-sample", handle, identity(handle),
                  [cell("sample", SOURCE, "copy")], event="swatch-sampled"))
        links = [relation(handle, "home-palette", mode + "-palette")]
        objects = [data_object(handle, props)]
        if mode == "share":
            # Both subjects must reach the typed candidate filter. Neither
            # satisfies the full directed edge required by its own bind Law.
            for probe, link in [
                ("wrong-end", relation("wrong-end", "home-preview", "share-palette")),
                ("reversed", relation("home-palette", "reversed", "share-palette")),
            ]:
                objects.append(data_object(probe, props))
                links.append(link)
                refs.append(probe + "-bind")
                write(root, "law", refs[-1], law(refs[-1], probe, participant(probe, mode),
                                                  [cell("ink", SOURCE, mode)]))
        write(root, "zone", zid, zone(zid, objects, refs, links))


def tool_document(folder):
    # Match SaveSystem precedence. Only decode the exact MigrationRoot envelopes
    # used by these fixtures. Never silently fall through to a stale sibling.
    if (folder / "zone.ecsave").exists():
        raise ValueError(f"Use the native storage office for {folder}/zone.ecsave")
    path = folder / "zone.ecform"
    if not path.exists():
        return json.loads((folder / "zone.json").read_bytes())
    raw = path.read_bytes()
    prefix = b"\x81\xadMigrationRoot"
    if not raw.startswith(prefix) or len(raw) <= len(prefix):
        raise ValueError(f"Unknown envelope in {path}")
    tag = raw[len(prefix)]
    size = {0xd9: 1, 0xda: 2, 0xdb: 4}.get(tag)
    start = len(prefix) + 1
    if not size or int.from_bytes(raw[start:start+size], "big") != len(raw)-start-size:
        raise ValueError(f"Unsupported or incomplete payload in {path}")
    return json.loads(raw[start+size:])


def add_tool(source, root, name, *, baseline=False):
    # Write a new disposable identity, never edit the source or its siblings.
    from author_basic_material_color_picker import material, object_2d
    doc = tool_document(source / "zones" / name)
    if doc["identifier"] != name:
        raise ValueError(f"Unexpected Zone in {name}")
    for ref in doc["lawRefs"]:
        if Path(ref).name != ref or ref in ("", ".", ".."):
            raise ValueError(ref)
        for file in (source / "laws" / ref).glob("law.*"):
            target = root / "laws" / ref / file.name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(file, target)

    if baseline:
        write(root, "zone", name, doc)
        return

    publish = name == "BasicPixelChanger"
    handle = "home-share-ink" if publish else "home-apply-ink"
    label = "Share ink" if publish else "Apply Home ink"
    mode = "share" if publish else "weak"
    x, y, width = (26, 606, 104) if publish else (310, 24, 164)
    ink = (0.09, 0.31, 0.36)
    paint = handle + "-paint"
    objects = doc["world"]["objects"]
    materials = doc.setdefault("materials", [])
    if any(o["objectID"] == handle for o in objects) or any(m["name"] == paint for m in materials):
        raise ValueError(f"Existing Home contribution in {name}")
    button = object_2d(handle, x, y, width, 36, paint, label, color=ink, z=45,
                       properties={"ink": value((0, 0, 0)), "authoring.person": value(AUTHOR),
                                   "authoring.firstMover": value(INJECTOR)})
    for item, items in [(button, objects), (material(paint, color=ink), materials)]:
        item.update(authors=[AUTHOR], injected_by=INJECTOR)
        items.append(item)
    doc["formationRelations"].append(relation(handle, "home-palette", mode + "-palette"))
    bind = handle + "-bind"
    action = handle + "-clicked"
    condition = participant(handle, mode)
    write(root, "law", bind, law(bind, handle, condition, [cell("ink", SOURCE, mode)]))
    dest, src = (("ink", "@BasicPixelChanger.material-color-picker.selectedColor") if publish
                 else ("@ShapeGarden.forge.color", "ink"))
    click = law(action, handle, condition, [cell(dest, src, "copy")], event="object-clicked")
    click["law"]["scope"] = 0  # Only the clicked subject may act.
    write(root, "law", action, click)
    doc["lawRefs"].extend([bind, action])
    write(root, "zone", name, doc)


def trial(executable, source=None):
    repo = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory(prefix="earthcall-swatch-") as directory:
        root = Path(directory)
        (root / ".home-swatch-trial").touch()
        seed(root)
        add_tool(source or repo / "saves", root, "BasicPixelChanger")
        add_tool(source or repo / "examples/law_line_shape_garden_bundle", root, "ShapeGarden")
        for phase in ("first", "return", "tools", "tools-return"):
            subprocess.run([executable, phase, directory], check=True)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path)
    parser.add_argument("source", type=Path, nargs="?")
    args = parser.parse_args()
    trial(args.executable.resolve(), args.source)
