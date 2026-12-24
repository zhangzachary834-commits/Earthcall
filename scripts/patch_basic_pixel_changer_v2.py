"""Idempotent, atomic patcher upgrading BasicPixelChanger to Studio v2.

Origination:
- BasicPixelChanger canvas & WritePixel/ElevatePixels: Zach & Codex / GPT-5 (2026-09-07).
- Color Inspector & 64x64 Studio UI: Gemini Spark, session 2026-09-14-02-45.
- Studio v2 refinements & upgrades: Antigravity / Gemini Helium,
  session 2d5c1371-3a61-42a8-a353-152d8a2614a0, 2026-12-23.

Patch, never regenerate:
- Preserves every existing object, relation, and material unless explicitly updated.
- Preserves all existing test coordinates (chromatic, value, RGB ramps, canvas,
  PEN [1px], BRUSH [2px], FILL INK, CLEAR [WHT]).
- Adds a real `law-basic-pixel-export` Law root (`Set @screen-recorder.snapshot = true`)
  so EXPORT PNG uses real bool actions with no dead controls or coercion hacks.
- Stages each write to a sibling temp file, verifies JSON/msgpack integrity and
  that no existing objectID was dropped, then atomically replaces the target.
- Does NOT touch the live data home `~/Library/Application Support/Earthcall`.
- Zero C++ is added.
"""
from __future__ import annotations

import base64
import json
import os
import tempfile
from pathlib import Path
from typing import Any

import msgpack

ROOT = Path(__file__).resolve().parents[1]
ZONE_JSON = ROOT / "saves/zones/BasicPixelChanger/zone.json"
ZONE_ECFORM = ROOT / "saves/zones/BasicPixelChanger/zone.ecform"
APPLY_LAW = ROOT / "saves/laws/law-material-color-picker-apply/law.json"
EXPORT_LAW = ROOT / "saves/laws/law-basic-pixel-export/law.json"
AUTHOR = "Zach"
INJECTED_BY = "Antigravity / Gemini Helium, session 2d5c1371-3a61-42a8-a353-152d8a2614a0"

EXPORT_LAW_ID = "law-basic-pixel-export"


def solid_texture(rgb: tuple[float, float, float], size: int = 4) -> str:
    r, g, b = (round(max(0.0, min(1.0, c)) * 255) for c in rgb)
    return base64.b64encode(bytes((r, g, b, 255)) * (size * size)).decode("ascii")


def make_material(name: str, rgb: tuple[float, float, float], *, white_tex: bool = False) -> dict[str, Any]:
    tex = solid_texture((1.0, 1.0, 1.0) if white_tex else rgb)
    return {
        "ambient": 0.2,
        "baseColor": list(rgb),
        "diffuse": 0.8,
        "faceTextures": [{"pixelsB64": tex, "size": 4}],
        "name": name,
        "opacity": 1.0,
        "shininess": 32.0,
        "specular": 1.0,
    }


def make_object_2d(
    object_id: str,
    x: float,
    y: float,
    w: float,
    h: float,
    material_id: str,
    label: str = "",
    color: tuple[float, float, float] = (1.0, 1.0, 1.0),
    z: int = 20,
    properties: dict[str, Any] | None = None,
    text: bool = False,
) -> dict[str, Any]:
    props = dict(properties or {})
    if label:
        props.setdefault("displayName", {"t": "string", "v": label})
        props.setdefault("label.size2D", {"t": "double", "v": min(16.0, max(10.0, h * 0.42))})
    if text:
        props["label2D"] = {"t": "string", "v": label}
    return {
        "authoredProperties": props,
        "authoritativeAxis": [0.0, 1.0, 0.0],
        "center": [0.0, 0.0, 0.0],
        "faceColors": [list(color) for _ in range(6)],
        "geometryType": 13 if text else 12,
        "materialId": material_id,
        "objectID": object_id,
        "renderMode": 0,
        "rotationResponsiveness": 10.0,
        "shapeKind": 13 if text else 12,
        "shapeParams": [1.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, w, h],
        "targetRotation": [0.0, 0.0, 0.0],
        "transform": [
            1.0, 0.0, 0.0, 0.0,
            0.0, 1.0, 0.0, 0.0,
            0.0, 0.0, 1.0, 0.0,
            0.0, 0.0, 0.0, 1.0,
        ],
        "x2D": x,
        "y2D": y,
        "zOrder2D": z,
    }


def relation(a: str, b: str, rtype: str = "part-of") -> dict[str, Any]:
    return {
        "attachment": {
            "childAnchor": [0.0, 0.0, 0.0],
            "enabled": False,
            "inheritRotation": True,
            "inheritScale": True,
            "inheritTranslation": True,
            "localOffset": [
                1.0, 0.0, 0.0, 0.0,
                0.0, 1.0, 0.0, 0.0,
                0.0, 0.0, 1.0, 0.0,
                0.0, 0.0, 0.0, 1.0,
            ],
            "parentAnchor": [0.0, 0.0, 0.0],
        },
        "directed": True,
        "entityA": a,
        "entityB": b,
        "events": [],
        "type": rtype,
        "weight": 1.0,
    }


def vec_node(var: str) -> dict[str, Any]:
    return {"op": 1, "var": var}


def scalar_terms(*terms: tuple[float, dict[str, float]]) -> dict[str, Any]:
    return {"op": 0, "scalarForm": {"terms": [{"c": c, "factors": f} for c, f in terms]}}


def vec_construct(x_node: dict[str, Any], y_node: dict[str, Any], z_node: dict[str, Any]) -> dict[str, Any]:
    return {"op": 2, "children": [x_node, y_node, z_node]}


def map_action(path: str, node: dict[str, Any], inp: str, bindings: dict[str, str]) -> dict[str, Any]:
    return {
        "kind": 8,
        "path": path,
        "function": {"input": inp, "pieces": [{"mathNode": node}]},
        "bindings": bindings,
    }


def rgb_bindings() -> dict[str, str]:
    return {
        "r": "@material-color-picker.selectedColor.r",
        "g": "@material-color-picker.selectedColor.g",
        "b": "@material-color-picker.selectedColor.b",
    }


def affine_rgb(scale: float, bias: float) -> dict[str, Any]:
    return vec_construct(
        scalar_terms((bias, {}), (scale, {"r": 1.0})),
        scalar_terms((bias, {}), (scale, {"g": 1.0})),
        scalar_terms((bias, {}), (scale, {"b": 1.0})),
    )


def patch_zone_doc(doc: dict[str, Any], *, is_ecform: bool) -> dict[str, Any]:
    out = json.loads(json.dumps(doc))  # deep copy
    old_ids = {o["objectID"] for o in out["world"]["objects"]}

    refs = list(out.setdefault("lawRefs", []))
    if EXPORT_LAW_ID not in refs:
        refs.append(EXPORT_LAW_ID)
    out["lawRefs"] = refs

    mats = {m["name"]: m for m in out.setdefault("materials", [])}
    # White textures let baseColor tint the 4 Harmony Tone swatches & live Active Brush bar dynamically.
    tone_defaults = {
        "swatch-tone-light-material": (1.0, 0.5325, 0.5325),
        "swatch-tone-mid-material": (0.78, 0.117, 0.117),
        "swatch-tone-dark-material": (0.40, 0.06, 0.06),
        "swatch-tone-accent-material": (0.00, 0.85, 0.85),
        "material-brush-preview": (1.0, 0.15, 0.15),
    }
    for mname, rgb in tone_defaults.items():
        if mname in mats:
            mats[mname]["faceTextures"] = [{"pixelsB64": solid_texture((1.0, 1.0, 1.0)), "size": 4}]
            mats[mname]["baseColor"] = list(rgb)
        else:
            mats[mname] = make_material(mname, rgb, white_tex=True)

    # Also update ecform's per-object material clones so both zone.json and zone.ecform stay live.
    if is_ecform:
        for short_name, rgb in [
            ("swatch-tone-light", (1.0, 0.5325, 0.5325)),
            ("swatch-tone-mid", (0.78, 0.117, 0.117)),
            ("swatch-tone-dark", (0.40, 0.06, 0.06)),
            ("swatch-tone-accent", (0.00, 0.85, 0.85)),
        ]:
            if short_name in mats:
                mats[short_name]["faceTextures"] = [{"pixelsB64": solid_texture((1.0, 1.0, 1.0)), "size": 4}]
                mats[short_name]["baseColor"] = list(rgb)

    extra_mats = {
        "tool-marker-material": (0.14, 0.34, 0.52),
        "tool-wide-material": (0.16, 0.40, 0.58),
        "tool-clear-dark-material": (0.10, 0.11, 0.16),
        "tool-export-material": (0.11, 0.46, 0.42),
    }
    for mname, rgb in extra_mats.items():
        mats[mname] = make_material(mname, rgb, white_tex=False)

    out["materials"] = list(mats.values())

    objs = {o["objectID"]: o for o in out["world"]["objects"]}

    # 1. Fix ERASER: sets paintColor to white WITHOUT destroying selectedColor/preview/target,
    #    and preserves the user's chosen brushRadius!
    eraser = objs["tool-btn-eraser"]
    eraser_props = eraser.setdefault("authoredProperties", {})
    eraser_props.pop("swatchColor", None)
    eraser_props.pop("swatchBrushRadius", None)
    eraser_props.pop("inkModeTrigger", None)
    eraser_props["eraserColor"] = {"t": "vec3", "x": 1.0, "y": 1.0, "z": 1.0}
    eraser_props["displayName"] = {"t": "string", "v": "ERASER [WHT]"}

    # 2. Tag color sources & draw tools with inkModeTrigger so clicking them exits ERASER
    #    and restores paintColor = selectedColor — while clicking basic-pixel-canvas keeps
    #    ERASER active across repeated clicks and drags!
    #    Tag primary color sources (NOT swatch-tone-*) with harmonySyncTrigger so Harmony
    #    Tones live-update on every HSV/RGB/primary-swatch pick without self-compounding when
    #    a Person clicks SHADE/TINT/MIDTONE/COMPLEMENT directly.
    for oid, obj in objs.items():
        if oid in ("material-color-picker", "tool-btn-pen", "tool-btn-brush", "tool-btn-swap") or (
            oid.startswith("swatch-")
        ):
            obj.setdefault("authoredProperties", {})["inkModeTrigger"] = {"t": "double", "v": 1.0}
        if oid in ("material-color-picker", "tool-btn-swap") or (
            oid.startswith("swatch-") and not oid.startswith("swatch-tone-")
        ):
            obj.setdefault("authoredProperties", {})["harmonySyncTrigger"] = {"t": "double", "v": 1.0}

    # 3. Honest live labels for upgraded Studio v2.
    objs["tool-btn-swap"]["authoredProperties"]["displayName"] = {"t": "string", "v": "INK [BLK]"}
    objs["canvas-header-badge"]["authoredProperties"]["displayName"] = {
        "t": "string",
        "v": "64x64 • 1-6px • LIVE HARMONY",
    }
    objs["canvas-status-text"]["authoredProperties"]["displayName"] = {
        "t": "string",
        "v": "DRAG: SMOOTH LINE • ERASER KEEPS INK • LIVE HARMONY TONES ON RIGHT",
    }
    objs["color-tones-header"]["authoredProperties"]["displayName"] = {
        "t": "string",
        "v": "LIVE HARMONY TONES (AUTO-SYNC)",
    }
    objs["swatch-tone-light"]["authoredProperties"]["displayName"] = {"t": "string", "v": "TINT [PASTEL]"}
    objs["swatch-tone-mid"]["authoredProperties"]["displayName"] = {"t": "string", "v": "MIDTONE [78%]"}
    objs["swatch-tone-dark"]["authoredProperties"]["displayName"] = {"t": "string", "v": "SHADE [40%]"}
    objs["swatch-tone-accent"]["authoredProperties"]["displayName"] = {"t": "string", "v": "COMPLEMENT"}

    # Initial harmony colors consistent with default selectedColor (1.0, 0.15, 0.15).
    for oid, rgb in [
        ("swatch-tone-light", (1.0, 0.5325, 0.5325)),
        ("swatch-tone-mid", (0.78, 0.117, 0.117)),
        ("swatch-tone-dark", (0.40, 0.06, 0.06)),
        ("swatch-tone-accent", (0.0, 0.85, 0.85)),
    ]:
        objs[oid]["authoredProperties"]["swatchColor"] = {"t": "vec3", "x": rgb[0], "y": rgb[1], "z": rgb[2]}

    # Reposition target material slightly down to make clean room for the live ACTIVE BRUSH bar.
    objs["color-target-header"]["y2D"] = 248.0
    objs["material-color-target"]["y2D"] = 266.0
    objs["material-color-target"]["shapeParams"][10] = 108.0

    # Refresh Layers & Engine deck text to describe real capabilities honestly.
    objs["layers-deck-l1"]["authoredProperties"]["displayName"] = {"t": "string", "v": "BRUSH: 1 / 2 / 4 / 6 px"}
    objs["layers-deck-l0"]["authoredProperties"]["displayName"] = {"t": "string", "v": "CANVAS: 64x64 RGBA8 COW"}
    objs["layers-deck-blend"]["authoredProperties"]["displayName"] = {"t": "string", "v": "STROKE: BRESENHAM LINE"}
    objs["layers-deck-scale"]["authoredProperties"]["displayName"] = {"t": "string", "v": "EXPORT: VIEWPORT PNG"}

    # Compact Studio Guide below the new extended toolbar rack (y=608..686).
    objs["tool-guide-title"]["y2D"] = 474.0
    objs["tool-guide-title"]["authoredProperties"]["displayName"] = {"t": "string", "v": "EXTRA TOOLS"}
    guide_updates = [
        ("tool-guide-1", 608.0, "* Drag: Smooth line"),
        ("tool-guide-2", 623.0, "* Eraser: Keeps ink"),
        ("tool-guide-3", 638.0, "* Tones: Auto-update"),
        ("tool-guide-4", 653.0, "* 4/6px: Wide brush"),
        ("tool-guide-5", 668.0, "* Export: PNG shot"),
    ]
    for gid, gy, text in guide_updates:
        objs[gid]["y2D"] = gy
        objs[gid]["authoredProperties"]["displayName"] = {"t": "string", "v": text}

    # 4. New Studio v2 objects (idempotent add/update).
    new_objects = [
        make_object_2d(
            "tool-btn-marker", 26.0, 492.0, 104.0, 24.0,
            "tool-marker-material", "MARKER [4px]",
            color=(0.14, 0.34, 0.52), z=20,
            properties={
                "swatchBrushRadius": {"t": "double", "v": 4.0},
                "inkModeTrigger": {"t": "double", "v": 1.0},
            },
        ),
        make_object_2d(
            "tool-btn-wide", 26.0, 520.0, 104.0, 24.0,
            "tool-wide-material", "WIDE [6px]",
            color=(0.16, 0.40, 0.58), z=20,
            properties={
                "swatchBrushRadius": {"t": "double", "v": 6.0},
                "inkModeTrigger": {"t": "double", "v": 1.0},
            },
        ),
        make_object_2d(
            "tool-btn-clear-dark", 26.0, 548.0, 104.0, 24.0,
            "tool-clear-dark-material", "CLEAR [BLK]",
            color=(0.10, 0.11, 0.16), z=20,
            properties={"clearCanvasColor": {"t": "vec3", "x": 0.04, "y": 0.04, "z": 0.06}},
        ),
        make_object_2d(
            "tool-btn-export", 26.0, 576.0, 104.0, 24.0,
            "tool-export-material", "EXPORT PNG",
            color=(0.11, 0.46, 0.42), z=20,
        ),
        make_object_2d(
            "material-brush-preview", 1040.0, 224.0, 190.0, 18.0,
            "material-brush-preview", "ACTIVE BRUSH",
            color=(1.0, 0.15, 0.15), z=20,
        ),
    ]
    for obj in new_objects:
        objs[obj["objectID"]] = obj

    assert old_ids.issubset(objs.keys()), "Refusing patch: an existing objectID would be lost!"
    out["world"]["objects"] = list(objs.values())

    # 5. Relations (idempotent append).
    rels = out.setdefault("formationRelations", [])
    existing_rels = {(r.get("entityA"), r.get("entityB"), r.get("type")) for r in rels if isinstance(r, dict)}
    for child, parent in [
        ("tool-btn-marker", "tool-panel"),
        ("tool-btn-wide", "tool-panel"),
        ("tool-btn-clear-dark", "tool-panel"),
        ("tool-btn-export", "tool-panel"),
        ("material-brush-preview", "material-color-picker"),
    ]:
        if (child, parent, "part-of") not in existing_rels:
            rels.append(relation(child, parent, "part-of"))
            existing_rels.add((child, parent, "part-of"))

    return out


def patch_apply_law(law_doc: dict[str, Any]) -> dict[str, Any]:
    out = json.loads(json.dumps(law_doc))
    rb = rgb_bindings()

    tint = affine_rgb(0.55, 0.45)
    mid = affine_rgb(0.78, 0.0)
    shade = affine_rgb(0.40, 0.0)
    complement = affine_rgb(-1.0, 1.0)

    actions = [
        # 1. Swatch / Harmony Tone selection -> selectedColor (skipped for ERASER & draw tools).
        map_action("@material-color-picker.selectedColor", vec_node("c"), "c",
                   {"c": "@event.subject.swatchColor"}),
        # 2. Immediate canvas pixel/line paint when clicking or dragging on basic-pixel-canvas.
        {
            "kind": 21,
            "pixelColorPath": "paintColor",
            "pixelFacePath": "@interaction-channel.hoveredFace",
            "pixelUPath": "@interaction-channel.hoveredU",
            "pixelVPath": "@interaction-channel.hoveredV",
        },
        # 3. Brush radius buttons (1px / 2px / 4px / 6px).
        map_action("@basic-pixel-canvas.brushRadius", scalar_terms((1.0, {"r": 1.0})), "r",
                   {"r": "@event.subject.swatchBrushRadius"}),
        # 4. Clear Canvas (WHT or BLK).
        map_action("@basic-pixel-canvas.authored.full-canvas", vec_node("c"), "c",
                   {"c": "@event.subject.clearCanvasColor"}),
        # 5. Fill Canvas with active selectedColor (works even while ERASER is active!).
        map_action("@basic-pixel-canvas.authored.full-canvas", vec_node("c"), "c",
                   {"c": "@material-color-picker.selectedColor", "t": "@event.subject.fillCanvasTrigger"}),
        # 6. Restore canvas paintColor from selectedColor ONLY when picking a color or draw tool
        #    (inkModeTrigger), so ERASER stays white across repeated canvas clicks & drags!
        map_action("@basic-pixel-canvas.paintColor", vec_node("c"), "c",
                   {"c": "@material-color-picker.selectedColor", "t": "@event.subject.inkModeTrigger"}),
        # 7. Apply ERASER override when ERASER is clicked — leaves selectedColor/preview/target intact!
        map_action("@basic-pixel-canvas.paintColor", vec_node("c"), "c",
                   {"c": "@event.subject.eraserColor"}),
        # 8. Live Preview, Active Brush bar, Target Material, and Creation Channel bridge.
        map_action("@material.material-color-picker-preview.baseColor", vec_node("c"), "c",
                   {"c": "@material-color-picker.selectedColor"}),
        map_action("@material.material-brush-preview.baseColor", vec_node("c"), "c",
                   {"c": "@basic-pixel-canvas.paintColor"}),
        map_action("@material.authored-color-target.baseColor", vec_node("c"), "c",
                   {"c": "@material-color-picker.selectedColor"}),
        map_action("@creation-channel.activeColor", vec_node("c"), "c",
                   {"c": "@material-color-picker.selectedColor"}),
        # 9. LIVE OntoMath Harmony Tones — recomputed automatically from selectedColor whenever
        #    a primary color source (HSV/RGB/primary swatch) changes, gated by harmonySyncTrigger
        #    so clicking SHADE/TINT/MIDTONE/COMPLEMENT doesn't recursively compound itself!
        map_action("@swatch-tone-light.swatchColor", tint, "r", {**rb, "t": "@event.subject.harmonySyncTrigger"}),
        map_action("@material.swatch-tone-light-material.baseColor", tint, "r", {**rb, "t": "@event.subject.harmonySyncTrigger"}),
        map_action("@swatch-tone-mid.swatchColor", mid, "r", {**rb, "t": "@event.subject.harmonySyncTrigger"}),
        map_action("@material.swatch-tone-mid-material.baseColor", mid, "r", {**rb, "t": "@event.subject.harmonySyncTrigger"}),
        map_action("@swatch-tone-dark.swatchColor", shade, "r", {**rb, "t": "@event.subject.harmonySyncTrigger"}),
        map_action("@material.swatch-tone-dark-material.baseColor", shade, "r", {**rb, "t": "@event.subject.harmonySyncTrigger"}),
        map_action("@swatch-tone-accent.swatchColor", complement, "r", {**rb, "t": "@event.subject.harmonySyncTrigger"}),
        map_action("@material.swatch-tone-accent-material.baseColor", complement, "r", {**rb, "t": "@event.subject.harmonySyncTrigger"}),
    ]
    out["law"]["actionModel"] = {"kind": 5, "children": actions}
    out["authors"] = [AUTHOR]
    out["law"]["authors"] = [AUTHOR]
    out["injected_by"] = INJECTED_BY
    return out


def build_export_law() -> dict[str, Any]:
    return {
        "authors": [AUTHOR],
        "identifier": EXPORT_LAW_ID,
        "injected_by": INJECTED_BY,
        "law": {
            "actionModel": {
                "kind": 5,
                "children": [
                    {"kind": 0, "path": "@screen-recorder.recordCursor", "operand": {"t": "bool", "v": False}},
                    {"kind": 0, "path": "@screen-recorder.snapshot", "operand": {"t": "bool", "v": True}},
                ],
            },
            "activation": 0,
            "applicationLog": [],
            "authors": [AUTHOR],
            "authority": 0,
            "conditionMode": "all",
            "conditionModel": {"kind": 8, "otherId": "tool-btn-export"},
            "conditionSubjects": [],
            "drives": False,
            "enabled": True,
            "id": EXPORT_LAW_ID,
            "name": "Basic Pixel Changer — export viewport PNG",
            "provenance": [
                {
                    "directed": True,
                    "entityA": EXPORT_LAW_ID,
                    "entityB": AUTHOR,
                    "events": [],
                    "type": "authored-by",
                    "weight": 1.0,
                }
            ],
            "retrigger": 0,
            "scope": 0,
            "targets": [],
        },
        "triggers": ["object-clicked"],
    }


def atomic_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=str(path.parent))
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_name, path)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


def main() -> None:
    # 1. Patch saves/zones/BasicPixelChanger/zone.json
    old_json = json.loads(ZONE_JSON.read_text())
    new_json = patch_zone_doc(old_json, is_ecform=False)
    atomic_write(ZONE_JSON, (json.dumps(new_json, indent=2) + "\n").encode("utf-8"))

    # 2. Patch saves/zones/BasicPixelChanger/zone.ecform (preserving migration envelope!)
    old_ec_raw = msgpack.unpackb(ZONE_ECFORM.read_bytes(), raw=False)
    old_ec = json.loads(old_ec_raw["MigrationRoot"])
    new_ec = patch_zone_doc(old_ec, is_ecform=True)
    new_ec_raw = {"MigrationRoot": json.dumps(new_ec, separators=(",", ":"))}
    packed = msgpack.packb(new_ec_raw, use_bin_type=True)
    assert len(json.loads(msgpack.unpackb(packed, raw=False)["MigrationRoot"])["world"]["objects"]) == len(
        new_ec["world"]["objects"]
    )
    atomic_write(ZONE_ECFORM, packed)

    # 3. Patch saves/laws/law-material-color-picker-apply/law.json
    old_law = json.loads(APPLY_LAW.read_text())
    new_law = patch_apply_law(old_law)
    atomic_write(APPLY_LAW, (json.dumps(new_law, indent=2) + "\n").encode("utf-8"))

    # 4. Write new canonical saves/laws/law-basic-pixel-export/law.json
    export_law = build_export_law()
    atomic_write(EXPORT_LAW, (json.dumps(export_law, indent=2) + "\n").encode("utf-8"))

    print(
        f"Patched BasicPixelChanger v2 atomically: "
        f"{len(new_json['world']['objects'])} objects (zone.json), "
        f"{len(new_ec['world']['objects'])} objects (zone.ecform), "
        f"{len(new_law['law']['actionModel']['children'])} apply actions, "
        f"added {EXPORT_LAW_ID}. Live data home untouched."
    )


if __name__ == "__main__":
    main()
