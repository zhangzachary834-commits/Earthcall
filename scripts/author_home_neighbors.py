#!/usr/bin/env python3
"""Additive, isolated Pass 4 neighbors for SwatchHouse: Living Instrument & Pixel Atelier.

Authors only into an explicit isolated disposable save root; refuses live data home
and leaves repository saves/ untouched.

Antigravity / Gemini 4 Hydrogen / session 70a22166-cb42-458f-8eb5-b20dcddbadc7 / 2026-12-13
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from author_basic_material_color_picker import object_2d  # noqa: E402
from home_swatch_trial import (  # noqa: E402
    AUTHOR,
    SOURCE as HOME_INK_SOURCE,
    cell,
    data_object,
    identity,
    law,
    participant,
    relation,
    seed as seed_home_palette,
    tool_document,
    value,
    zone as make_zone,
)


def write_record(root: Path, kind: str, name: str, data: dict) -> None:
    folder = root / (kind + "s") / name
    folder.mkdir(parents=True, exist_ok=True)
    (folder / (kind + ".json")).write_text(json.dumps(data, indent=2, allow_nan=False))

INJECTOR = "Antigravity / Gemini 4 Hydrogen / 70a22166-cb42-458f-8eb5-b20dcddbadc7 / 2026-12-13"

ATELIER_N = 16
ATELIER_U0, ATELIER_UW = 0.18, 0.62
ATELIER_V0, ATELIER_VH = 0.12, 0.76
ATELIER_PALETTE = [
    (0.08, 0.09, 0.12),
    (0.96, 0.96, 0.97),
    (1.0, 0.25, 0.35),
    (1.0, 0.55, 0.2),
    (1.0, 0.84, 0.0),
    (0.25, 0.85, 0.45),
    (0.0, 0.8, 0.85),
    (0.2, 0.5, 1.0),
    (0.5, 0.35, 0.95),
    (0.9, 0.35, 0.8),
    (0.55, 0.32, 0.18),
    (0.7, 0.75, 0.85),
]


def _refuse_live_root(root: Path) -> Path:
    resolved = root.expanduser().resolve()
    live = (Path.home() / "Library/Application Support/Earthcall").resolve()
    repo_saves = (SCRIPT_DIR.parent / "saves").resolve()
    if resolved == live or live in resolved.parents:
        raise ValueError(f"Refusing live data home: {resolved}")
    if resolved == repo_saves or repo_saves in resolved.parents:
        raise ValueError(f"Refusing repository saves/: {resolved}")
    return resolved


def _ensure_home_base(target_root: Path) -> None:
    if not (target_root / "zones" / "home-palette").exists():
        seed_home_palette(target_root)
    if not (target_root / "zones" / "SwatchHouse").exists():
        doc = make_zone("SwatchHouse", [], [], [])
        doc["isHome"] = True
        write_record(target_root, "zone", "SwatchHouse", doc)


def _num_val(v: float) -> dict:
    return {"t": "double", "v": float(v)}


def _bool_val(v: bool) -> dict:
    return {"t": "bool", "v": bool(v)}


def _str_val(v: str) -> dict:
    return {"t": "string", "v": str(v)}


def _cmp_eq(path: str, val: dict) -> dict:
    return {"kind": 0, "path": path, "op": 0, "operand": val}


def _cmp_ne(path: str, val: dict) -> dict:
    return {"kind": 0, "path": path, "op": 1, "operand": val}


def _cmp_eq_path(path: str, other_path: str) -> dict:
    return {"kind": 0, "path": path, "op": 0, "operandPath": other_path}


def _all(*children: dict) -> dict:
    return {"kind": 3, "children": list(children)}


def _any(*children: dict) -> dict:
    return {"kind": 4, "children": list(children)}


def _not(child: dict) -> dict:
    return {"kind": 5, "children": [child]}


def _set_val(path: str, val: dict) -> dict:
    return {"kind": 0, "path": path, "operand": val}


def _flip_bool_map(path: str) -> dict:
    return {
        "kind": 8,
        "path": path,
        "bindings": {"v": path},
        "function": {
            "pieces": [
                {
                    "expr": {
                        "terms": [
                            {"c": 1.0, "factors": {}},
                            {"c": -1.0, "factors": {"v": 1.0}},
                        ]
                    }
                }
            ]
        },
    }


def _copy_if_different_color_law(identifier: str, subject: str, source_path: str) -> dict:
    return {
        "identifier": identifier,
        "authors": [AUTHOR],
        "injected_by": INJECTOR,
        "law": {
            "id": identifier,
            "name": identifier,
            "authors": [AUTHOR],
            "authority": 0,
            "enabled": True,
            "activation": 1,
            "scope": 1,
            "drives": False,
            "retrigger": 0,
            "targets": [subject],
            "conditionModel": _all(
                identity(subject),
                _not({"kind": 0, "path": "color", "op": 0, "operandPath": source_path}),
            ),
            "actionModel": {"kind": 5, "children": [cell("color", source_path, "copy")]},
        },
        "triggers": [],
    }


def _copy_zone_dependencies(source_root: Path, target_root: Path, zone_name: str, zone_doc: dict) -> None:
    for lid in zone_doc.get("lawRefs", []):
        src = source_root / "laws" / lid / "law.json"
        dst = target_root / "laws" / lid / "law.json"
        if src.exists() and not dst.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
    for mref in zone_doc.get("materialRefs", []):
        stem = mref[len("material."):] if mref.startswith("material.") else mref
        for cand in (mref, stem):
            src = source_root / "materials" / cand / "material.json"
            if src.exists():
                dst = target_root / "materials" / cand / "material.json"
                if not dst.exists():
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(src, dst)


def install_living_instrument_home(source_saves: Path, target_root: Path) -> None:
    """Copy SynthesisStudio.LivingInstrument into target_root and add optional coherent Home ink."""
    target_root = _refuse_live_root(target_root)
    _ensure_home_base(target_root)
    zid = "SynthesisStudio.LivingInstrument"
    src_zone_dir = source_saves / "zones" / zid
    if not src_zone_dir.exists():
        raise FileNotFoundError(f"Missing {src_zone_dir}")
    doc = tool_document(src_zone_dir)
    _copy_zone_dependencies(source_saves, target_root, zid, doc)

    objects = doc["world"]["objects"]
    if any(o.get("objectID") == "home-studio-ink" for o in objects):
        raise ValueError("home-studio-ink already present in LivingInstrument")

    state_obj = next(o for o in objects if o.get("objectID") == "state.studio")
    state_props = state_obj.setdefault("authoredProperties", {})
    state_props["homeInkLinked"] = _bool_val(False)
    state_props["homeStrokeSampled"] = _bool_val(False)
    state_props["homeInkStage"] = _str_val("idle")
    state_props["homeInkDeniedThisStroke"] = _bool_val(False)

    toggle_btn = object_2d(
        "home-studio-ink",
        34,
        286,
        222,
        32,
        "",
        "HOME INK: OFF",
        color=(0.22, 0.28, 0.34),
        z=40,
        properties={
            "controlLabel": _str_val("HOME INK: OFF"),
            "homeInkToggle": _bool_val(True),
            "homeInk": value((0.0, 0.0, 0.0)),
            "sampledInk": value((-1.0, -1.0, -1.0)),
            "prevR": _num_val(1.0),
            "prevG": _num_val(0.85),
            "prevB": _num_val(0.15),
            "authoring.person": value(AUTHOR),
            "authoring.firstMover": value(INJECTOR),
        },
    )
    toggle_btn["authors"] = [AUTHOR]
    toggle_btn["injected_by"] = INJECTOR
    objects.append(toggle_btn)

    chip_obj = object_2d(
        "home-studio-chip",
        236,
        292,
        12,
        20,
        "",
        "",
        color=(1.0, 1.0, 1.0),
        z=41,
        properties={
            "pickPriority": _num_val(-1.0),
            "authoring.person": value(AUTHOR),
            "authoring.firstMover": value(INJECTOR),
        },
    )
    chip_obj["authors"] = [AUTHOR]
    chip_obj["injected_by"] = INJECTOR
    objects.append(chip_obj)

    doc.setdefault("formationRelations", []).append(
        relation("home-studio-ink", "home-palette", "weak-palette")
    )

    laws = {}
    laws["law-studio-home-ink-bind"] = law(
        "law-studio-home-ink-bind",
        "home-studio-ink",
        participant("home-studio-ink", "weak"),
        [cell("homeInk", HOME_INK_SOURCE, "weak")],
    )
    laws["law-studio-home-chip-follow"] = _copy_if_different_color_law(
        "law-studio-home-chip-follow", "home-studio-chip", "@home-studio-ink.homeInk"
    )
    toggle_law = law(
        "law-studio-home-ink-toggle",
        "home-studio-ink",
        _cmp_eq("homeInkToggle", _bool_val(True)),
        [
            _flip_bool_map("@state.studio.homeInkLinked"),
            _set_val("@state.studio.homeStrokeSampled", _bool_val(False)),
            _set_val("@state.studio.homeInkStage", _str_val("idle")),
            _set_val("@state.studio.homeInkDeniedThisStroke", _bool_val(False)),
        ],
        event="control-activated",
    )
    toggle_law["law"]["scope"] = 0
    laws["law-studio-home-ink-toggle"] = toggle_law

    for flag, label, col in [
        (True, "HOME INK: ON", (0.42, 0.85, 0.78)),
        (False, "HOME INK: OFF", (0.22, 0.28, 0.34)),
    ]:
        lid = f"law-studio-home-ink-label-{'true' if flag else 'false'}"
        rec = law(
            lid,
            "home-studio-ink",
            _all(
                _cmp_eq("homeInkToggle", _bool_val(True)),
                _cmp_eq("@state.studio.homeInkLinked", _bool_val(flag)),
                _cmp_ne("controlLabel", _str_val(label)),
            ),
            [_set_val("controlLabel", _str_val(label)), _set_val("color", value(col))],
        )
        rec["law"]["activation"] = 1
        laws[lid] = rec

    exit_law = law(
        "law-studio-home-ink-exit",
        "",
        _any(
            _cmp_eq("studioInk", _str_val("SOLAR")),
            _cmp_eq("studioInk", _str_val("TIDAL")),
            _cmp_eq("studioInk", _str_val("ORCHID")),
            _all(_cmp_eq("isChordPad", _bool_val(True)), _cmp_eq("@state.studio.soundInk", _bool_val(True))),
        ),
        [
            _set_val("@state.studio.homeInkLinked", _bool_val(False)),
            _set_val("@state.studio.homeStrokeSampled", _bool_val(False)),
            _set_val("@state.studio.homeInkStage", _str_val("idle")),
            _set_val("@state.studio.homeInkDeniedThisStroke", _bool_val(False)),
        ],
        event="control-activated",
    )
    exit_law["law"]["scope"] = 0
    exit_law["law"]["targets"] = []
    laws["law-studio-home-ink-exit"] = exit_law

    reset_law = law(
        "law-studio-home-ink-stroke-reset",
        "home-studio-ink",
        _all(
            identity("home-studio-ink"),
            _cmp_eq("@interaction-channel.leftDown", _bool_val(False)),
            _any(
                _cmp_eq("@state.studio.homeStrokeSampled", _bool_val(True)),
                _cmp_eq("@state.studio.homeInkDeniedThisStroke", _bool_val(True)),
            ),
        ),
        [
            _set_val("@state.studio.homeStrokeSampled", _bool_val(False)),
            _set_val("@state.studio.homeInkDeniedThisStroke", _bool_val(False)),
            _set_val("@state.studio.homeInkStage", _str_val("idle")),
        ],
    )
    reset_law["law"]["activation"] = 1
    laws["law-studio-home-ink-stroke-reset"] = reset_law

    sample_law = law(
        "law-studio-home-ink-sample",
        "home-studio-ink",
        _all(
            identity("home-studio-ink"),
            _cmp_eq("@state.studio.homeInkLinked", _bool_val(True)),
            _cmp_eq("@state.studio.homeStrokeSampled", _bool_val(False)),
            _cmp_eq("@interaction-channel.leftDown", _bool_val(True)),
        ),
        [
            cell("prevR", "@state.studio.inkR", "copy"),
            cell("prevG", "@state.studio.inkG", "copy"),
            cell("prevB", "@state.studio.inkB", "copy"),
            _set_val("sampledInk", value((-1.0, -1.0, -1.0))),
            cell("sampledInk", "homeInk", "copy"),
            _set_val("@state.studio.homeStrokeSampled", _bool_val(True)),
            _set_val("@state.studio.homeInkStage", _str_val("verifying")),
            cell("@state.studio.inkR", "sampledInk.r", "copy"),
            cell("@state.studio.inkG", "sampledInk.g", "copy"),
            cell("@state.studio.inkB", "sampledInk.b", "copy"),
            {"kind": 10, "eventType": "studio-home-ink-verify", "publishSubject": "home-studio-ink"},
        ],
    )
    sample_law["law"]["activation"] = 1
    laws["law-studio-home-ink-sample"] = sample_law

    coherent_ok = _all(
        _cmp_ne("sampledInk.r", _num_val(-1.0)),
        _cmp_eq_path("@state.studio.inkR", "sampledInk.r"),
        _cmp_eq_path("@state.studio.inkG", "sampledInk.g"),
        _cmp_eq_path("@state.studio.inkB", "sampledInk.b"),
    )
    laws["law-studio-home-ink-verify-ok"] = law(
        "law-studio-home-ink-verify-ok",
        "home-studio-ink",
        _all(identity("home-studio-ink"), coherent_ok),
        [
            _set_val("@state.studio.homeInkStage", _str_val("ok")),
            _set_val("@hud.resonance.ink-caption.label2D", _str_val("INK / HOME")),
        ],
        event="studio-home-ink-verify",
    )
    laws["law-studio-home-ink-rollback"] = law(
        "law-studio-home-ink-rollback",
        "home-studio-ink",
        _all(identity("home-studio-ink"), _not(coherent_ok)),
        [
            cell("@state.studio.inkR", "prevR", "copy"),
            cell("@state.studio.inkG", "prevG", "copy"),
            cell("@state.studio.inkB", "prevB", "copy"),
            _set_val("@state.studio.homeInkLinked", _bool_val(False)),
            _set_val("@state.studio.homeInkDeniedThisStroke", _bool_val(True)),
            _set_val("@state.studio.homeInkStage", _str_val("denied")),
            _set_val("@hud.resonance.ink-caption.label2D", _str_val("INK / HOME DENIED")),
        ],
        event="studio-home-ink-verify",
    )

    for lid, rec in laws.items():
        write_record(target_root, "law", lid, rec)

    # Patch the isolated copy of law-art-stroke-draw so strokes draw only when
    # unlinked-and-clean OR after coherent Home RGB verification passed.
    stroke_path = target_root / "laws" / "law-art-stroke-draw" / "law.json"
    stroke_law = json.loads(stroke_path.read_text())
    stroke_law["law"]["conditionModel"]["children"].append(
        _any(
            _all(
                _cmp_eq("@state.studio.homeInkLinked", _bool_val(False)),
                _cmp_eq("@state.studio.homeInkDeniedThisStroke", _bool_val(False)),
            ),
            _cmp_eq("@state.studio.homeInkStage", _str_val("ok")),
        )
    )
    stroke_path.write_text(json.dumps(stroke_law, indent=2))

    # Prepend our coordination Laws before law-art-stroke-draw and existing ink laws.
    doc["lawRefs"] = list(laws.keys()) + doc["lawRefs"]
    write_record(target_root, "zone", zid, doc)


# ---------------------------------------------------------------------------
# Pass 4B: Durable Pixel Atelier on an Object + artwork-only Home view
# ---------------------------------------------------------------------------

def _const_math_node(number: float) -> dict:
    return {"op": 0, "scalarForm": {"terms": [{"c": float(number), "factors": {}}]}}


def _vec3_math_node(rgb: tuple[float, float, float]) -> dict:
    return {"op": 2, "children": [_const_math_node(c) for c in rgb]}  # MathNode::Op::VectorConstruct = 2


def _rect_where_node(x0: float, y0: float, x1: float, y1: float) -> dict:
    cx, hx = 0.5 * (x0 + x1), 0.5 * (x1 - x0)
    cy, hy = 0.5 * (y0 + y1), 0.5 * (y1 - y0)

    def axis(var_name: str, center: float, half: float) -> dict:
        return {
            "op": 5,  # MathNode::Op::Sub(|var - center|, half) <= 0
            "children": [
                {
                    "op": 25,  # MathNode::Op::Abs
                    "children": [
                        {
                            "op": 5,  # MathNode::Op::Sub
                            "children": [
                                {"op": 1, "var": var_name},
                                _const_math_node(center),
                            ],
                        }
                    ],
                },
                _const_math_node(half),
            ],
        }

    return {"op": 21, "children": [axis("u", cx, hx), axis("v", cy, hy)]}  # MathNode::Op::Intersection = 21


ATELIER_BOUNDS = (ATELIER_U0, ATELIER_V0, ATELIER_UW, ATELIER_VH)


def _artwork_vector_field(bounds=ATELIER_BOUNDS) -> dict:
    """Return a pure 16x16 artwork VectorField with zero editor chrome."""
    pieces = []
    left, top, width, height = bounds
    cw = width / ATELIER_N
    ch = height / ATELIER_N
    inset = 0.0007
    for y in range(ATELIER_N):
        for x in range(ATELIER_N):
            x0 = left + x * cw
            y0 = top + y * ch
            pieces.append(
                {
                    "mathNode": _vec3_math_node((1.0, 1.0, 1.0)),
                    "where": _rect_where_node(x0 + inset, y0 + inset, x0 + cw - inset, y0 + ch - inset),
                }
            )
    pieces.append({"mathNode": _vec3_math_node((0.055, 0.068, 0.11))})
    return {
        "t": "vector_field",
        "v": {
            "mode": "AST",
            "astDefinition": {"input": "u", "pieces": pieces},
        },
    }


def _single_color_field(rgb: tuple[float, float, float]) -> dict:
    return {
        "t": "vector_field",
        "v": {
            "mode": "AST",
            "astDefinition": {"input": "u", "pieces": [{"mathNode": _vec3_math_node(rgb)}]},
        },
    }


def _pointer_in_rect(x0: float, y0: float, x1: float, y1: float) -> dict:
    return _all(
        _cmp_eq("@atelier-chrome.enabled", _bool_val(True)),
        _cmp_eq("@interaction-channel.pointerLocked", _bool_val(False)),
        _cmp_eq("@interaction-channel.leftDown", _bool_val(True)),
        {"kind": 0, "path": "@interaction-channel.pointerU", "op": 5, "operand": _num_val(x0)},
        {"kind": 0, "path": "@interaction-channel.pointerU", "op": 2, "operand": _num_val(x1)},
        {"kind": 0, "path": "@interaction-channel.pointerV", "op": 5, "operand": _num_val(y0)},
        {"kind": 0, "path": "@interaction-channel.pointerV", "op": 2, "operand": _num_val(y1)},
    )


# Shared by Hydrogen's standalone fixture and the connected Garden Room.
# Author both sides in memory before either Zone identity is written.
def author_atelier(target_root, swatch_doc, *, bounds=ATELIER_BOUNDS, direct=True, empty_frame=None,
                   request_event=None, history=1, pins=(), offered=False, pointer_guard=None, compact_history=False, deferred=False, archived=False):
    target_root = _refuse_live_root(target_root)
    # History flags already govern availability. An unused slot needs only
    # the same field type, never a second allocation of the editable grid.
    def unused():
        if deferred:
            return _str_val("")
        return _single_color_field((1.,1.,1.)) if compact_history else _artwork_vector_field(bounds)

    artwork = data_object(
        "atelier-artwork",
        {},
    )
    artwork["authoredProperties"].update(
        {
            "canvas": _artwork_vector_field(bounds),
            "undo": unused(),
            "redo": unused(),
            "blank": _artwork_vector_field(bounds),
            "brush": _single_color_field((1.0, 0.84, 0.0)),
            "canUndo": _bool_val(False),
            "canRedo": _bool_val(False),
            "revision": {"t": "int", "v": 0},
        }
    )

    # The same bounded shift works for undo and redo. Every snapshot
    # belongs to its work. A new stroke discards the entire redo branch.
    def slot(key, n):
        return key if n == 1 else key + str(n)

    for n in range(2, history+1):
        for key in ("undo", "redo"):
            artwork["authoredProperties"][slot(key, n)] = unused()
            artwork["authoredProperties"][slot("can"+key.title(), n)] = _bool_val(False)

    def push(key):
        flag = "can"+key.title()
        return [cell(slot(k,n), slot(k,n-1), "copy")
                for n in range(history, 1, -1) for k in (key,flag)] + [
                    cell(key, "canvas", "copy"), _set_val(flag, _bool_val(True))]

    def discard(key, n):
        flag = slot("can"+key.title(), n)
        clear = _set_val(flag, _bool_val(False))
        if not compact_history:
            return clear
        # Never discard a usable snapshot if its flag write was refused.
        return dict(kind=5, afterWrite=[clear,dict(kind=10,eventType="atelier-"+slot(key,n)+"-discarded")])

    def pop(key):
        flag = "can"+key.title()
        return [cell("canvas", key, "copy")] + [
            cell(slot(k,n), slot(k,n+1), "copy")
            for n in range(1,history) for k in (key,flag)] + [
            discard(key,history)]

    remember = push("undo") + [discard("redo",n)
                               for n in range(1,history+1)]

    undo_actions = push("redo") + pop("undo")
    redo_actions = push("undo") + pop("redo")
    if deferred:
        # The author chooses the representation and exactly when to decode.
        # No canvas identity travels through a string. Only its value does.
        artwork["authoredProperties"].update(historyEmpty=_str_val(""),
            historyPresent=_bool_val(True), historyAbsent=_bool_val(False))

        def shift(destination, source=None):
            dflag = "can"+destination.title()
            actions = [cell(slot(k,n),slot(k,n-1),"copy")
                       for n in range(2,history+1) for k in (destination,dflag)]
            actions += [dict(kind=25,propertyName="fieldToArchive" if archived else "fieldToJson",input="canvas",path=destination),
                        cell(dflag,"historyPresent","copy")]
            if source:
                flag = "can"+source.title()
                actions += [dict(kind=25,propertyName="fieldFromArchive" if archived else "fieldFromJson",input=source,path="canvas")]
                actions += [cell(slot(k,n),slot(k,n+1),"copy")
                            for n in range(1,history) for k in (source,flag)]
                actions += [cell(slot(source,history),"historyEmpty","copy"),
                            cell(slot(flag,history),"historyAbsent","copy")]
            else:
                for n in range(1,history+1):
                    actions += [cell(slot("redo",n),"historyEmpty","copy"),
                                cell(slot("canRedo",n),"historyAbsent","copy")]
            return [dict(kind=5, bindTogether=actions)]

        remember = shift("undo")
        undo_actions = shift("redo","undo")
        redo_actions = shift("undo","redo")

    def with_history(*edits):
        if deferred:
            return [dict(kind=5,afterWrite=[remember[0],dict(kind=5,children=list(edits))])]
        return [*remember,*edits]

    chrome_meta = data_object(
        "atelier-chrome",
        {"enabled": True},
    )
    atelier_objects = [artwork, chrome_meta]

    # Editor chrome objects live strictly inside PixelAtelier, never on SwatchHouse or canvas.
    for i, rgb in enumerate(ATELIER_PALETTE):
        btn = object_2d(
            f"atelier-ink-{i}",
            70,
            86 + i * 42,
            88,
            30,
            "",
            f"INK {i}",
            color=rgb,
            z=40,
            properties={"authoring.person": value(AUTHOR), "authoring.firstMover": value(INJECTOR)},
        )
        btn["authors"] = [AUTHOR]
        btn["injected_by"] = INJECTOR
        atelier_objects.append(btn)

    for oid, label, vy, col in [
        ("atelier-undo", "UNDO", 144, (0.30, 0.42, 0.70)),
        ("atelier-redo", "REDO", 238, (0.30, 0.42, 0.70)),
        ("atelier-clear", "CLEAR", 332, (0.85, 0.32, 0.38)),
        ("atelier-eraser", "ERASER", 518, (0.85, 0.85, 0.85)),
        ("atelier-close", "CLOSE", 612, (0.35, 0.37, 0.43)),
    ]:
        btn = object_2d(
            oid,
            1075,
            vy - 34,
            134,
            68,
            "",
            label,
            color=col,
            z=40,
            properties={"authoring.person": value(AUTHOR), "authoring.firstMover": value(INJECTOR)},
        )
        btn["authors"] = [AUTHOR]
        btn["injected_by"] = INJECTOR
        atelier_objects.append(btn)

    atelier_laws = []

    def add_atelier_law(lid: str, subject: str, cond: dict, actions: list[dict], *, activation: int = 2, event: str | None = None):
        # A held workshop can supply works while another view owns the pointer.
        if pointer_guard is not None and subject == "atelier-artwork" and not event:
            cond = _all(pointer_guard, cond)
        rec = law(lid, subject, cond, actions, event=event)
        rec["injected_by"] = INJECTOR
        rec["law"]["activation"] = 0 if event else activation
        write_record(target_root, "law", lid, rec)
        atelier_laws.append(lid)

    if compact_history and not deferred:
        # Shifts replace earlier slots. Only the last undo and the discarded
        # redo branch need explicit release. Recheck availability on delivery.
        for key, n in [("undo", history)] + [("redo", n) for n in range(1, history+1)]:
            name = slot(key, n)
            add_atelier_law("atelier-release-"+name, "atelier-artwork",
                _all(identity("atelier-artwork"), _cmp_eq(slot("can"+key.title(),n), _bool_val(False))),
                [_set_val(name, unused())], event="atelier-"+name+"-discarded")

    if direct:
        add_atelier_law(
            "atelier-screen-attach",
            "atelier-chrome",
            _all(identity("atelier-chrome"), _cmp_eq("enabled", _bool_val(True))),
            [
                {
                    "kind": 12,
                    "path": "@screen-channel",
                    "propertyName": "output.colorPath",
                    "operand": _str_val("@PixelAtelier.atelier-artwork.canvas"),
                }
            ],
            activation=2,
        )

    left, top, width, height = bounds
    cw = width / ATELIER_N
    ch = height / ATELIER_N
    for y in range(ATELIER_N):
        for x in range(ATELIER_N):
            idx = y * ATELIER_N + x
            x0 = left + x * cw
            y0 = top + y * ch
            add_atelier_law(
                f"atelier-pixel-{x}-{y}",
                "atelier-artwork",
                _all(identity("atelier-artwork"), _pointer_in_rect(x0, y0, x0 + cw, y0 + ch)),
                with_history(
                    cell(f"canvas.astDefinition.pieces.{idx}.mathNode", "brush.astDefinition.pieces.0.mathNode", "copy"),
                    {"kind": 1, "path": "revision", "operand": {"t": "int", "v": 1}},
                ),
                activation=2,
            )

    for i, rgb in enumerate(ATELIER_PALETTE):
        y0 = (86 + i * 42) / 720
        add_atelier_law(
            f"atelier-ink-pick-{i}",
            "atelier-artwork",
            _all(identity("atelier-artwork"), _pointer_in_rect(70/1280, y0, 158/1280, y0 + 30/720)),
            [_set_val("brush", _single_color_field(rgb))],
            activation=2,
        )

    add_atelier_law(
        "atelier-tool-undo",
        "atelier-artwork",
        _all(identity("atelier-artwork"), _pointer_in_rect(0.84, 0.153, 0.945, 0.247), _cmp_eq("canUndo", _bool_val(True))),
        undo_actions,
        activation=2,
    )
    add_atelier_law(
        "atelier-tool-redo",
        "atelier-artwork",
        _all(identity("atelier-artwork"), _pointer_in_rect(0.84, 0.283, 0.945, 0.377), _cmp_eq("canRedo", _bool_val(True))),
        redo_actions,
        activation=2,
    )
    add_atelier_law(
        "atelier-tool-clear",
        "atelier-artwork",
        _all(identity("atelier-artwork"), _pointer_in_rect(0.84, 0.413, 0.945, 0.507)),
        with_history(cell("canvas", "blank", "copy")),
        activation=2,
    )
    add_atelier_law(
        "atelier-tool-eraser",
        "atelier-artwork",
        _all(identity("atelier-artwork"), _pointer_in_rect(0.84, 0.673, 0.945, 0.767)),
        [_set_val("brush", _single_color_field((1.0, 1.0, 1.0)))],
        activation=2,
    )

    home_objs = swatch_doc["world"]["objects"]
    if any(o.get("objectID") == "atelier-exhibit" for o in home_objs):
        raise ValueError("atelier-exhibit already present in SwatchHouse")
    exhibit = data_object("atelier-exhibit", {})
    exhibit["authoredProperties"]["canvas"] = _artwork_vector_field(bounds)
    home_objs.append(exhibit)

    role = "weak-atelier-artwork"
    swatch_doc.setdefault("formationRelations", []).append(
        relation("atelier-exhibit", "PixelAtelier", role)
    )

    bind_id = "atelier-home-bind"
    # Each author supplies a participant. Home chooses a workshop, and the
    # workshop's own Formation chooses the original. No canvas travels on the edge.
    original_role = "presents"
    presented = relation("PixelAtelier", "atelier-artwork", original_role)
    injector = "Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-16"
    presented["injected_by"] = injector
    # The Relation codec round-trips authored Properties, while the outer
    # seed provenance keys alone are lost on the first native save.
    presented["authoredProperties"] = {
        "authoring.person": value(AUTHOR),
        "authoring.firstMover": value(injector),
    }
    atelier_edges = [presented]
    # Garden Room opts into reversible display. This is local presentation
    # intent, independent of the workshop's history and permission to read it.
    conditions = [identity("atelier-exhibit"), {"kind": 2, "relationType": role}]
    if empty_frame is not None:
        injector = "Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-17"
        exhibit["authoredProperties"].update(wantsPainting=value(True), emptyFrame=empty_frame)
        conditions.append(_cmp_eq("wantsPainting", value(True)))
        park_id = "atelier-home-empty"
        park = law(park_id, "atelier-exhibit",
                   _all(identity("atelier-exhibit"), _cmp_eq("wantsPainting", value(False))),
                   [cell("canvas", "emptyFrame", "weak")])

        def announce_write(record):
            # An OnEvent action can identify its actual triggering occurrence.
            # A standing condition alone loses that distinction.
            if request_event:
                record["law"].update(activation=0, scope=0)
                record["triggers"] = [request_event]
            model = record["law"]["actionModel"]
            binding, = model.pop("children")
            model["afterWrite"] = [binding, dict(kind=10, eventType="painting-observation-bound")]

        if pins or offered:
            exhibit["authoredProperties"]["pin"] = value("edit")
            for letter in pins:
                member = "presents-" + letter
                edge = relation("PixelAtelier", "atelier-original-"+letter, member)
                edge.update(injected_by=INJECTOR, authoredProperties={
                    "authoring.person": value(AUTHOR), "authoring.firstMover": value(INJECTOR)})
                atelier_edges.append(edge)
                lid = "atelier-pin-"+letter
                pinned = law(lid, "atelier-exhibit", _all(*conditions, _cmp_eq("pin", value(letter))),
                             [cell("canvas", f"@viaZone({role}).via.{member}.canvas", "weak")])
                announce_write(pinned)
                pinned["injected_by"] = INJECTOR
                write_record(target_root, "law", lid, pinned)
                swatch_doc["lawRefs"].append(lid)
            conditions.append(_cmp_eq("pin", value("edit")))
        announce_write(park)
        park["injected_by"] = injector
        write_record(target_root, "law", park_id, park)
        swatch_doc["lawRefs"].append(park_id)
    # Keep the Related condition so an initially absent edge can become true.
    observe = law(
        bind_id, "atelier-exhibit",
        _all(*conditions),
        [cell("canvas", f"@viaZone({role}).via.{original_role}.canvas", "weak")],
    )
    if empty_frame is not None:
        announce_write(observe)
    observe["injected_by"] = injector
    write_record(target_root, "law", bind_id, observe)
    swatch_doc["lawRefs"].append(bind_id)
    return make_zone("PixelAtelier", atelier_objects, atelier_laws, atelier_edges), exhibit


def install_pixel_atelier_home(target_root: Path) -> None:
    """Create durable PixelAtelier (artwork Object + separate editor chrome) and Home exhibit."""
    target_root = _refuse_live_root(target_root)
    _ensure_home_base(target_root)

    swatch_doc = tool_document(target_root / "zones" / "SwatchHouse")
    atelier, _ = author_atelier(target_root, swatch_doc)
    write_record(target_root, "zone", "PixelAtelier", atelier)
    home_objs = swatch_doc["world"]["objects"]
    show_btn = object_2d(
        "atelier-show-home",
        520,
        24,
        180,
        36,
        "",
        "Show Atelier Art",
        color=(0.18, 0.34, 0.44),
        z=45,
        properties={"authoring.person": value(AUTHOR), "authoring.firstMover": value(INJECTOR)},
    )
    show_btn["authors"] = [AUTHOR]
    show_btn["injected_by"] = INJECTOR
    home_objs.append(show_btn)

    show_id = "atelier-home-show"
    show_rec = law(
        show_id,
        "atelier-show-home",
        identity("atelier-show-home"),
        [
            {
                "kind": 12,
                "path": "@screen-channel",
                "propertyName": "output.colorPath",
                "operand": _str_val("@SwatchHouse.atelier-exhibit.canvas"),
            }
        ],
        event="object-clicked",
    )
    show_rec["law"]["scope"] = 0
    write_record(target_root, "law", show_id, show_rec)

    swatch_doc["lawRefs"].append(show_id)
    write_record(target_root, "zone", "SwatchHouse", swatch_doc)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path, help="isolated save root")
    parser.add_argument("--source", type=Path, default=SCRIPT_DIR.parent / "saves")
    parser.add_argument("--living-instrument", action="store_true")
    parser.add_argument("--pixel-atelier", action="store_true")
    args = parser.parse_args()
    if not args.living_instrument and not args.pixel_atelier:
        args.living_instrument = True
        args.pixel_atelier = True
    if args.living_instrument:
        install_living_instrument_home(args.source, args.root)
    if args.pixel_atelier:
        install_pixel_atelier_home(args.root)
    print(json.dumps({"root": str(args.root.resolve()), "authors": [AUTHOR], "injected_by": INJECTOR}, indent=2))


if __name__ == "__main__":
    main()
