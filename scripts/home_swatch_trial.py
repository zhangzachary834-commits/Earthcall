"""Seed only disposable digital Home trials. Adapted from Sixth-One's Chess Study authoring."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

AUTHOR = "did:earthcall:dmvokvvtp4jwmhhkyzv23xanzyukspdv5aykm7okru3mdidyncga"
INJECTOR = "Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-12 19:50 PST"

SOURCE = "@home-palette.home-swatch.ink"


def value(v):
    if isinstance(v, bool):
        return dict(t="bool", v=v)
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
    return migration_root(path)


def migration_root(path):
    """Decode the isolated fixture's native envelope for a Zone or Home."""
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


def add_tool(source, root, name, *, baseline=False, extend=None):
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

    objects = doc["world"]["objects"]
    materials = doc.setdefault("materials", [])
    if name == "BasicPixelChanger":
        from author_basic_material_color_picker import solid_texture
        panel_colors = {
            "color-picker-panel": (0.065, 0.075, 0.10),
            "material-color-picker-panel": (0.065, 0.075, 0.10),
            "tool-panel-material": (0.055, 0.062, 0.082),
            "tool-panel": (0.055, 0.062, 0.082),
            "card-bg-material": (0.105, 0.125, 0.165),
            "layers-deck-card": (0.105, 0.125, 0.165),
            "studio-specs-card": (0.105, 0.125, 0.165),
            "artboard-frame-material": (0.085, 0.10, 0.135),
            "basic-pixel-canvas-frame": (0.085, 0.10, 0.135),
            "bar-header-material": (0.07, 0.08, 0.11),
            "canvas-header-bar": (0.07, 0.08, 0.11),
            "canvas-footer-bar": (0.07, 0.08, 0.11),
            "tool-pen-material": (0.15, 0.22, 0.35),
            "tool-btn-pen": (0.15, 0.22, 0.35),
            "tool-brush-material": (0.16, 0.28, 0.45),
            "tool-btn-brush": (0.16, 0.28, 0.45),
            "tool-eraser-material": (0.20, 0.23, 0.30),
            "tool-btn-eraser": (0.20, 0.23, 0.30),
            "tool-fill-material": (0.12, 0.24, 0.38),
            "tool-btn-fill": (0.12, 0.24, 0.38),
            "tool-clear-material": (0.26, 0.11, 0.14),
            "tool-btn-clear": (0.26, 0.11, 0.14),
            "tool-swap-material": (0.18, 0.18, 0.24),
            "tool-btn-swap": (0.18, 0.18, 0.24),
        }
        mat_by_name = {m.get("name"): m for m in materials if isinstance(m, dict)}
        obj_by_id = {o.get("objectID"): o for o in objects if isinstance(o, dict)}
        def stem(mid):
            return mid[len("material."):] if isinstance(mid, str) and mid.startswith("material.") else mid
        # Restore solid swatch/panel/button textures without altering canvas or material.default.
        for o in objects:
            oid = o.get("objectID", "")
            if oid == "basic-pixel-canvas":
                continue
            mname = stem(o.get("materialId", ""))
            mat = mat_by_name.get(mname)
            if not mat or mname == "default":
                continue
            col = None
            if oid.startswith("swatch-"):
                sc = o.get("authoredProperties", {}).get("swatchColor")
                if isinstance(sc, dict) and sc.get("t") == "vec3":
                    col = (sc["x"], sc["y"], sc["z"])
                elif o.get("faceColors"):
                    col = tuple(o["faceColors"][0][:3])
            elif mname in panel_colors:
                col = panel_colors[mname]
            elif oid in panel_colors:
                col = panel_colors[oid]
            if col is not None and col != (1.0, 1.0, 1.0):
                mat["faceTextures"] = [{"size": 4, "pixelsB64": solid_texture(col, size=4)}]
        # Point apply law and initial preview at the actual Material names in this closure.
        picker_obj = obj_by_id.get("material-color-picker", {})
        target_obj = obj_by_id.get("material-color-target", {})
        preview_mat = stem(picker_obj.get("materialId", "material-color-picker-preview"))
        target_mat = stem(target_obj.get("materialId", "authored-color-target"))
        sel = picker_obj.get("authoredProperties", {}).get("selectedColor")
        if preview_mat in mat_by_name and isinstance(sel, dict) and sel.get("t") == "vec3":
            mat_by_name[preview_mat]["baseColor"] = [sel["x"], sel["y"], sel["z"]]
        apply_path = root / "laws/law-material-color-picker-apply/law.json"
        if apply_path.exists():
            apply_law = json.loads(apply_path.read_text())
            for act in apply_law.get("law", {}).get("actionModel", {}).get("children", []):
                if act.get("path") == "@material.material-color-picker-preview.baseColor":
                    act["path"] = f"@material.{preview_mat}.baseColor"
                elif act.get("path") == "@material.authored-color-target.baseColor":
                    act["path"] = f"@material.{target_mat}.baseColor"
            apply_path.write_text(json.dumps(apply_law, indent=2))
        sync_id = "home-picker-preview-sync"
        write(root, "law", sync_id, law(
            sync_id, "material-color-picker", identity("material-color-picker"),
            [cell(f"@material.{preview_mat}.baseColor", "selectedColor", "copy")],
            event="zone-entered"))
        doc["lawRefs"].append(sync_id)

    publish = name == "BasicPixelChanger"
    handle = "home-share-ink" if publish else "home-apply-ink"
    label = "Share ink" if publish else "Apply Home ink"
    mode = "share" if publish else "weak"
    x, y, width = (26, 606, 104) if publish else (310, 24, 164)
    ink = (0.09, 0.31, 0.36)
    paint = handle + "-paint"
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
    actions = [cell(dest, src, "copy")]
    if not publish:
        # Un-highlight preset swatch bars when custom Home ink is applied.
        for idx in (267, 269, 271, 273):
            for c_idx, val in enumerate((0.22, 0.28, 0.37)):
                actions.append({
                    "kind": 0,
                    "path": f"@ShapeGarden.forge.panel.astDefinition.pieces.{idx}.mathNode.children.{c_idx}.scalarForm.terms.0.c",
                    "operand": {"t": "double", "v": val},
                })
    click = law(action, handle, condition, actions, event="object-clicked")
    click["law"]["scope"] = 0  # Only the clicked subject may act.
    write(root, "law", action, click)
    doc["lawRefs"].extend([bind, action])

    # Non-interactive color chips showing shared Home ink (and active Garden ink).
    chip = "home-share-chip" if publish else "home-apply-chip"
    cx, cy = (x + width - 18, y + 6)
    chip_obj = object_2d(chip, cx, cy, 12, 24, "", "", color=(1, 1, 1), z=46,
                         properties={"pickPriority": {"t": "double", "v": -1.0},
                                     "authoring.person": value(AUTHOR),
                                     "authoring.firstMover": value(INJECTOR)})
    chip_obj.update(authors=[AUTHOR], injected_by=INJECTOR)
    objects.append(chip_obj)
    chip_law = chip + "-follow"
    chip_src = f"@{name}.{handle}.ink"
    chip_rec = law(chip_law, chip, {"kind": 3, "children": [
        identity(chip),
        {"kind": 5, "children": [{"kind": 0, "path": "color", "op": 0, "operandPath": chip_src}]},
    ]}, [cell("color", chip_src, "copy")])
    chip_rec["law"]["activation"] = 1
    write(root, "law", chip_law, chip_rec)
    doc["lawRefs"].append(chip_law)
    if not publish:
        forge_chip = object_2d("home-forge-chip", x - 26, y, 20, 36, "", "", color=(0.15, 0.78, 0.87), z=45,
                               properties={"pickPriority": {"t": "double", "v": -1.0},
                                           "authoring.person": value(AUTHOR),
                                           "authoring.firstMover": value(INJECTOR)})
        forge_chip.update(authors=[AUTHOR], injected_by=INJECTOR)
        objects.append(forge_chip)
        fc_law = "home-forge-chip-follow"
        fc_src = "@ShapeGarden.forge.color"
        fc_rec = law(fc_law, "home-forge-chip", {"kind": 3, "children": [
            identity("home-forge-chip"),
            {"kind": 5, "children": [{"kind": 0, "path": "color", "op": 0, "operandPath": fc_src}]},
        ]}, [cell("color", fc_src, "copy")])
        fc_rec["law"]["activation"] = 1
        write(root, "law", fc_law, fc_rec)
        doc["lawRefs"].append(fc_law)
    if extend:
        extend(doc)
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
        from home_exhibition_trial import exhibit
        gallery = root / "exhibition"
        exhibit(root, gallery)
        subprocess.run([executable, "exhibit", gallery], check=True)
        # Challenge the saved, painted view with unavailable work and a
        # different version bearing the exact same generated identifier.
        for scenario in ("missing", "reused", "replaced", "refresh"):
            sandbox = root / scenario
            skip = shutil.ignore_patterns("ShapeGarden") if scenario in ("missing", "reused") else None
            shutil.copytree(gallery, sandbox, ignore=skip)
            if scenario == "missing":
                write(sandbox, "zone", "ShapeGarden", zone("ShapeGarden", [], [], []))
            if scenario == "reused":
                shutil.copytree(root / "zones/ShapeGarden", sandbox / "zones/ShapeGarden")
            subprocess.run([executable, scenario, sandbox], check=True)
        for phase in ("withdraw", "withdrawn"):
            subprocess.run([executable, phase, gallery], check=True)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path)
    parser.add_argument("source", type=Path, nargs="?")
    args = parser.parse_args()
    trial(args.executable.resolve(), args.source)
