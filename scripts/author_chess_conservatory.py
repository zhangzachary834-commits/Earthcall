#!/usr/bin/env python3
"""First-Mover authoring of the Chess Conservatory — unifying Chess, Chess2D, and Chess3D
as distinct sovereign Zones without modifying any existing game or Astra's Garden Room files.

Design principles (inspired by Astra's Garden Room v15-v23 + Property Memory Micromastery):
  1. Sovereignty preserved: Chess (8x8 3D, grok-4.6), Chess2D (8x8 2D, Gemini 3.8 Flash),
     and Chess3D (5x5x5 Raumschach, Gemini Helium) keep their own Zones, rules, pieces,
     Laws, and authorship untouched.
  2. Relation-declared registry: Each variant declares itself via directed Formation
     Relations (`offers-chess-variant`, `preserves-authority-of`, `projects-onto-marquee`,
     `has-epistemic-record`) — no hardcoded variant switch in C++.
  3. All three Property memory modes used for their true ontological meaning:
       - `share`: One mutable Curator Spotlight cell shared by desk + hall banner.
       - `weak`:  Non-owning Live Marquee observers (never retain/resurrect a detached
                  source cell and never confer move authority).
       - `copy`:  Atomic `bindTogether` + `afterWrite` frozen Folio snapshots (if
                  TransferPolicy denies ANY component, the entire publication refuses
                  and `folioRevision` does NOT increment).
  4. Epistemic honesty (Astra's en passant mirror): Every Folio explicitly records what
     it was NOT told (`enPassant`, `castling`, `checkLegality`, `lastMove`).
  5. Dimensional honesty: Comparing 5x5x5 Chess3D against 8x8 Chess/Chess2D explicitly
     refuses lossy projection (`refused-dimension-mismatch`).

Zero C++ added. Zero ShapeKind::Cube. Zero negative-Y objects. Zero forged "Player".
Zero fake "Zach" Plush Object.

Author: Antigravity / Gemini Helium (First Mover), commissioned by Zach.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AUTHOR = "GeminiHelium"
INJECTED_BY = (
    "Antigravity / Gemini Helium / session e1346ea7-7d86-4945-8831-01e3e33dd09a / "
    "2026-12-23 Chess Conservatory authoring"
)
ZONE_ID = "ChessConservatory"

VARIANTS = [
    {
        "key": "chess",
        "index": 0,
        "zone_id": "Chess",
        "state_id": "state.chess",
        "display_name": "Chess (8x8 Standard 3D)",
        "origin_author": "grok-4.6",
        "board_rank": 2,
        "board_files": 8,
        "board_levels": 1,
        "has_castling": True,
        "has_en_passant": True,
        "has_vertical_axis": False,
        "has_space_diagonals": False,
        "records_last_move": False,
        "epistemic_note": (
            "coordinates+turn only; en passant, castling, and check legality remain "
            "owned solely by Chess (grok-4.6)"
        ),
        "emblem_shape": 3,  # Cylinder (rook turret)
        "emblem_pos": [-4.0, 2.25, 0.0],
        "emblem_scale": [0.72, 1.05, 0.72],
        "plinth_x": -4.0,
        "mat_id": "material.conservatory.emblem_chess",
        "color": [0.92, 0.88, 0.78],
        "copy_fields": [
            ("turn", "int", 0),
            ("selectionActive", "bool", False),
            ("selectedX", "int", -1),
            ("selectedY", "int", -1),
        ],
    },
    {
        "key": "chess2d",
        "index": 1,
        "zone_id": "Chess2D",
        "state_id": "state.chess2d",
        "display_name": "Chess2D (8x8 Screen-Space 2D)",
        "origin_author": "Gemini 3.8 Flash",
        "board_rank": 2,
        "board_files": 8,
        "board_levels": 1,
        "has_castling": False,
        "has_en_passant": False,
        "has_vertical_axis": False,
        "has_space_diagonals": False,
        "records_last_move": False,
        "epistemic_note": (
            "coordinates+turn only; no en passant, castling, or check history recorded "
            "by Chess2D (I wasn't told)"
        ),
        "emblem_shape": 2,  # Sphere
        "emblem_pos": [0.0, 2.25, 0.0],
        "emblem_scale": [0.85, 0.85, 0.85],
        "plinth_x": 0.0,
        "mat_id": "material.conservatory.emblem_chess2d",
        "color": [0.38, 0.68, 0.88],
        "copy_fields": [
            ("turn", "int", 0),
            ("selectionActive", "bool", False),
            ("selectedX", "int", -1),
            ("selectedY", "int", -1),
        ],
    },
    {
        "key": "chess3d",
        "index": 2,
        "zone_id": "Chess3D",
        "state_id": "state.chess3d",
        "display_name": "Chess3D (5x5x5 Raumschach)",
        "origin_author": "Gemini Helium",
        "board_rank": 3,
        "board_files": 5,
        "board_levels": 5,
        "has_castling": False,
        "has_en_passant": False,
        "has_vertical_axis": True,
        "has_space_diagonals": True,
        "records_last_move": False,
        "epistemic_note": (
            "5x5x5 Raumschach coordinates+turn+moveCount; Unicorn/Z-axis rules owned "
            "by Chess3D; check prevention not modeled"
        ),
        "emblem_shape": 4,  # Cone (Unicorn horn!)
        "emblem_pos": [4.0, 2.35, 0.0],
        "emblem_scale": [0.76, 1.25, 0.76],
        "plinth_x": 4.0,
        "mat_id": "material.conservatory.emblem_chess3d",
        "color": [0.72, 0.48, 0.90],
        "copy_fields": [
            ("turn", "int", 0),
            ("selectionActive", "bool", False),
            ("selectedX", "int", -1),
            ("selectedY", "int", -1),
            ("selectedZ", "int", -1),
            ("moveCount", "int", 0),
            ("gameOver", "bool", False),
        ],
    },
]


def pv(t: str, v) -> dict:
    return {"t": t, "v": v}


def col_major_scale_translate(sx: float, sy: float, sz: float, tx: float, ty: float, tz: float) -> list[float]:
    return [
        sx, 0.0, 0.0, 0.0,
        0.0, sy, 0.0, 0.0,
        0.0, 0.0, sz, 0.0,
        tx, ty, tz, 1.0,
    ]


def cmp_lit(path: str, op: int, t: str, v) -> dict:
    return {"kind": 0, "path": path, "op": op, "operand": pv(t, v)}


def cmp_path(path: str, op: int, operand_path: str) -> dict:
    return {"kind": 0, "path": path, "op": op, "operandPath": operand_path}


def identity(other_id: str) -> dict:
    return {"kind": 8, "otherId": other_id}


def all_of(*children: dict) -> dict:
    return {"kind": 3, "children": list(children)}


def any_of(*children: dict) -> dict:
    return {"kind": 4, "children": list(children)}


def set_lit(path: str, t: str, v) -> dict:
    return {"kind": 0, "path": path, "operand": pv(t, v)}


def add_lit(path: str, t: str, v) -> dict:
    return {"kind": 1, "path": path, "operand": pv(t, v)}


def seq(*children: dict) -> dict:
    return {"kind": 5, "children": list(children)}


def bind_together(*writes: dict) -> dict:
    return {"kind": 5, "bindTogether": list(writes)}


def after_write(first: dict, continuation: dict) -> dict:
    return {"kind": 5, "afterWrite": [first, continuation]}


def publish(event_type: str, subject: str = "") -> dict:
    node = {"kind": 10, "eventType": event_type}
    if subject:
        node["publishSubject"] = subject
    return node


def cell_op(target_path: str, source_path: str, mode: str) -> dict:
    # Exact ActionNode::{shareCell, weakCell, copyCell} serialization
    return {
        "kind": 8,
        "path": target_path,
        "function": {"input": "x", "pieces": [{"mathNode": {"op": 1, "var": "_cell_src"}}]},
        "bindings": {"_cell_src": {"path": source_path, "mode": mode}},
    }


def make_law(law_id: str, name: str, triggers: list[str], condition: dict, action: dict, scope: int = 1) -> dict:
    return {
        "authors": [AUTHOR],
        "identifier": law_id,
        "injected_by": INJECTED_BY,
        "law": {
            "id": law_id,
            "name": name,
            "enabled": True,
            "activation": 0,
            "scope": scope,
            "authority": 0,
            "drives": False,
            "retrigger": 0,
            "conditionMode": "all",
            "authors": [AUTHOR],
            "conditionModel": condition,
            "actionModel": action,
            "targets": [],
        },
        "triggers": triggers,
    }


def build_laws() -> list[dict]:
    laws: list[dict] = []

    # 1. Shared Curator Spotlight (mode: "share" — one mutable cell shared by desk & hall banner)
    laws.append(make_law(
        "law-conservatory-bind-spotlight",
        "bind-shared-curator-spotlight",
        ["bind-conservatory-spotlight"],
        identity("conservatory.registry"),
        seq(
            cell_op("@ui.conservatory.spotlight.variantIndex", "@curator.desk.activeVariant", "share"),
            cell_op("@ui.conservatory.spotlight.label", "@curator.desk.activeLabel", "share"),
            set_lit("@conservatory.registry.spotlightBound", "bool", True),
        ),
    ))

    # 2-4. Switch Spotlight exhibit (writes the shared cell once; banner follows automatically!)
    for v in VARIANTS:
        k = v["key"]
        laws.append(make_law(
            f"law-conservatory-select-{k}",
            f"select-exhibit-{k}",
            [f"select-exhibit-{k}"],
            identity("curator.desk"),
            seq(
                set_lit("@curator.desk.activeVariant", "int", v["index"]),
                set_lit("@curator.desk.activeLabel", "string", v["display_name"]),
                set_lit("@conservatory.registry.activeSourceZone", "string", v["zone_id"]),
                publish("exhibit-selected", subject=f"exhibit.{k}"),
            ),
        ))

    # 5-7. Non-owning Weak Marquee Observers (mode: "weak" — never keeps source alive!)
    for v in VARIANTS:
        k = v["key"]
        s = v["state_id"]
        laws.append(make_law(
            f"law-conservatory-watch-{k}",
            f"watch-live-{k}-weakly",
            [f"watch-live-{k}"],
            identity(f"marquee.{k}"),
            seq(
                cell_op(f"@marquee.{k}.liveTurn", f"@{s}.turn", "weak"),
                cell_op(f"@marquee.{k}.liveSelection", f"@{s}.selectionActive", "weak"),
                set_lit(f"@marquee.{k}.epistemicNote", "string", v["epistemic_note"]),
                set_lit(f"@marquee.{k}.isBound", "bool", True),
            ),
        ))

    # 8-10. Atomic Frozen Folio Archive (`bindTogether` + `afterWrite` — zero torn revisions!)
    for v in VARIANTS:
        k = v["key"]
        s = v["state_id"]
        copies = [
            cell_op(f"@folio.{k}.{fname}", f"@{s}.{fname}", "copy")
            for fname, _, _ in v["copy_fields"]
        ]
        # Include variant metadata inside the SAME atomic commit group!
        copies.extend([
            cell_op(f"@folio.{k}.sourceZone", f"@exhibit.{k}.sourceZone", "copy"),
            cell_op(f"@folio.{k}.boardRank", f"@exhibit.{k}.boardRank", "copy"),
            cell_op(f"@folio.{k}.boardFiles", f"@exhibit.{k}.boardFiles", "copy"),
            cell_op(f"@folio.{k}.boardLevels", f"@exhibit.{k}.boardLevels", "copy"),
            cell_op(f"@folio.{k}.epistemicDisclosure", f"@exhibit.{k}.epistemicDisclosure", "copy"),
        ])
        laws.append(make_law(
            f"law-conservatory-archive-{k}",
            f"archive-{k}-folio-atomically",
            [f"archive-{k}-folio"],
            identity(f"folio.{k}"),
            after_write(
                bind_together(*copies),
                seq(
                    add_lit(f"@folio.{k}.folioRevision", "int", 1),
                    set_lit(f"@folio.{k}.hasSnapshot", "bool", True),
                    publish("folio-archived", subject=f"folio.{k}"),
                ),
            ),
        ))

    # 11. Projection compatibility check: compatible ONLY when rank, files, AND levels match!
    laws.append(make_law(
        "law-conservatory-project-compatible",
        "allow-compatible-coordinate-projection",
        ["request-projection"],
        all_of(
            identity("projection.gate"),
            cmp_path("@projection.gate.sourceRank", 0, "@projection.gate.targetRank"),
            cmp_path("@projection.gate.sourceFiles", 0, "@projection.gate.targetFiles"),
            cmp_path("@projection.gate.sourceLevels", 0, "@projection.gate.targetLevels"),
        ),
        seq(
            set_lit("@projection.gate.projectionAllowed", "bool", True),
            set_lit("@projection.gate.projectionStatus", "string", "compatible-coordinates-only"),
            set_lit("@projection.gate.epistemicWarning", "string",
                    "coordinates only; not a resumable game (en passant/check/castling not inferred)"),
            publish("projection-evaluated", subject="projection.gate"),
        ),
    ))

    # 12. Dimensional Honesty Guard: refuse lossy 5x5x5 <-> 8x8 projection aloud!
    laws.append(make_law(
        "law-conservatory-project-refuse-mismatch",
        "refuse-lossy-dimension-mismatch",
        ["request-projection"],
        all_of(
            identity("projection.gate"),
            any_of(
                cmp_path("@projection.gate.sourceRank", 1, "@projection.gate.targetRank"),
                cmp_path("@projection.gate.sourceFiles", 1, "@projection.gate.targetFiles"),
                cmp_path("@projection.gate.sourceLevels", 1, "@projection.gate.targetLevels"),
            ),
        ),
        seq(
            set_lit("@projection.gate.projectionAllowed", "bool", False),
            set_lit("@projection.gate.projectionStatus", "string", "refused-dimension-mismatch"),
            set_lit("@projection.gate.epistemicWarning", "string",
                    "cannot project between incompatible board geometries without falsifying positions"),
            publish("projection-refused", subject="projection.gate"),
        ),
    ))

    return laws


def build_materials() -> list[dict]:
    return [
        {
            "id": "material.conservatory.plinth",
            "name": "Travertine Exhibit Plinth",
            "baseColor": [0.84, 0.80, 0.72],
            "opacity": 1.0,
            "roughness": 0.52,
            "metallic": 0.0,
        },
        {
            "id": "material.conservatory.brass",
            "name": "Brushed Conservatory Brass",
            "baseColor": [0.78, 0.64, 0.34],
            "opacity": 1.0,
            "roughness": 0.28,
            "metallic": 0.82,
        },
        {
            "id": "material.conservatory.emblem_chess",
            "name": "Classic Ivory Emblem",
            "baseColor": [0.92, 0.88, 0.78],
            "opacity": 1.0,
            "roughness": 0.26,
            "metallic": 0.08,
        },
        {
            "id": "material.conservatory.emblem_chess2d",
            "name": "Cerulean Planar Emblem",
            "baseColor": [0.38, 0.68, 0.88],
            "opacity": 1.0,
            "roughness": 0.24,
            "metallic": 0.14,
        },
        {
            "id": "material.conservatory.emblem_chess3d",
            "name": "Amethyst Unicorn Emblem",
            "baseColor": [0.72, 0.48, 0.90],
            "opacity": 1.0,
            "roughness": 0.22,
            "metallic": 0.30,
        },
        {
            "id": "material.conservatory.lectern",
            "name": "Walnut Curator Lectern",
            "baseColor": [0.28, 0.20, 0.14],
            "opacity": 1.0,
            "roughness": 0.50,
            "metallic": 0.0,
        },
    ]


def build_zone(law_refs: list[str]) -> dict:
    objects: list[dict] = []
    formation_relations: list[dict] = []

    def add_rel(entity_a: str, rel_type: str, entity_b: str) -> None:
        formation_relations.append({
            "entityA": entity_a,
            "entityB": entity_b,
            "type": rel_type,
            "directed": True,
            "weight": 1.0,
        })

    def extra_spatial(obj_id: str, props: dict) -> dict:
        return {
            "objectID": obj_id,
            "shapeKind": 12,  # extra-spatial placeholder (zero 3D geometry, never y=-2)
            "materialId": "",
            "center": [0.0, 0.0, 0.0],
            "transform": col_major_scale_translate(0.01, 0.01, 0.01, 0.0, 0.0, 0.0),
            "authoredProperties": props,
            "authors": [AUTHOR],
        }

    # First Mover identity (never forging "Player", never creating a fake "Zach" Plush Object!)
    objects.append(extra_spatial(AUTHOR, {
        "displayName": pv("string", "Gemini Helium (Conservatory First Mover)"),
        "onBehalfOf": pv("string", "Zach"),
    }))

    # Hall Registry & Curator Desk & Spotlight Banner & Projection Gate
    objects.append(extra_spatial("conservatory.registry", {
        "displayName": pv("string", "Chess Conservatory Variant Registry"),
        "variantCount": pv("int", len(VARIANTS)),
        "spotlightBound": pv("bool", False),
        "activeSourceZone": pv("string", "Chess"),
    }))

    objects.append({
        "objectID": "curator.desk",
        "shapeKind": 9,  # RoundedBox walnut lectern
        "materialId": "material.conservatory.lectern",
        "center": [0.0, 0.60, 4.2],
        "transform": col_major_scale_translate(1.80, 1.20, 0.90, 0.0, 0.60, 4.2),
        "faceColors": [[0.28, 0.20, 0.14] for _ in range(6)],
        "authoredProperties": {
            "displayName": pv("string", "Curator Spotlight Desk"),
            "activeVariant": pv("int", 0),
            "activeLabel": pv("string", VARIANTS[0]["display_name"]),
        },
        "authors": [AUTHOR],
    })

    objects.append(extra_spatial("ui.conservatory.spotlight", {
        "displayName": pv("string", "Conservatory Spotlight Banner"),
        "variantIndex": pv("int", 0),
        "label": pv("string", VARIANTS[0]["display_name"]),
    }))

    objects.append(extra_spatial("projection.gate", {
        "displayName": pv("string", "Dimensional Compatibility Projection Gate"),
        "sourceRank": pv("int", 2),
        "sourceFiles": pv("int", 8),
        "sourceLevels": pv("int", 1),
        "targetRank": pv("int", 2),
        "targetFiles": pv("int", 8),
        "targetLevels": pv("int", 1),
        "projectionAllowed": pv("bool", False),
        "projectionStatus": pv("string", "idle"),
        "epistemicWarning": pv("string", ""),
    }))

    add_rel("curator.desk", "steers-spotlight", "ui.conservatory.spotlight")
    add_rel("projection.gate", "governs-projection-for", "conservatory.registry")

    # 2 Brass gallery arch pillars behind the three plinths (strictly above floor y = 0)
    for idx, px in enumerate([-6.2, 6.2]):
        objects.append({
            "objectID": f"decor.conservatory.arch.{idx}",
            "shapeKind": 3,  # Cylinder
            "materialId": "material.conservatory.brass",
            "center": [px, 2.5, -1.6],
            "transform": col_major_scale_translate(0.24, 5.0, 0.24, px, 2.5, -1.6),
            "faceColors": [[0.78, 0.64, 0.34] for _ in range(6)],
            "authoredProperties": {"displayName": pv("string", f"Gallery Brass Pillar {idx + 1}")},
            "authors": [AUTHOR],
        })

    # Per-variant Exhibit Pedestals, Emblems, Live Marquees (weak), and Frozen Folios (copy)
    for v in VARIANTS:
        k = v["key"]
        ex_id = f"exhibit.{k}"
        emb_id = f"emblem.{k}"
        mar_id = f"marquee.{k}"
        fol_id = f"folio.{k}"

        objects.append({
            "objectID": ex_id,
            "shapeKind": 9,  # RoundedBox travertine plinth
            "materialId": "material.conservatory.plinth",
            "center": [v["plinth_x"], 0.65, 0.0],
            "transform": col_major_scale_translate(2.10, 1.30, 2.10, v["plinth_x"], 0.65, 0.0),
            "faceColors": [[0.84, 0.80, 0.72] for _ in range(6)],
            "authoredProperties": {
                "displayName": pv("string", v["display_name"]),
                "sourceZone": pv("string", v["zone_id"]),
                "sourceState": pv("string", v["state_id"]),
                "originAuthor": pv("string", v["origin_author"]),
                "boardRank": pv("int", v["board_rank"]),
                "boardFiles": pv("int", v["board_files"]),
                "boardLevels": pv("int", v["board_levels"]),
                "hasCastling": pv("bool", v["has_castling"]),
                "hasEnPassant": pv("bool", v["has_en_passant"]),
                "hasVerticalAxis": pv("bool", v["has_vertical_axis"]),
                "hasSpaceDiagonals": pv("bool", v["has_space_diagonals"]),
                "recordsLastMove": pv("bool", v["records_last_move"]),
                "epistemicDisclosure": pv("string", v["epistemic_note"]),
            },
            "authors": [AUTHOR],
        })

        # Hovering sculpted emblem representing each variant's signature identity
        ex, ey, ez = v["emblem_pos"]
        sx, sy, sz = v["emblem_scale"]
        objects.append({
            "objectID": emb_id,
            "shapeKind": v["emblem_shape"],
            "materialId": v["mat_id"],
            "center": [ex, ey, ez],
            "transform": col_major_scale_translate(sx, sy, sz, ex, ey, ez),
            "faceColors": [v["color"] for _ in range(6)],
            "authoredProperties": {
                "displayName": pv("string", f"{v['zone_id']} Emblem"),
            },
            "authors": [AUTHOR],
        })

        # Non-owning Live Marquee (populated via mode: "weak")
        objects.append(extra_spatial(mar_id, {
            "displayName": pv("string", f"{v['zone_id']} Live Marquee (weak observer)"),
            "liveTurn": pv("int", 0),
            "liveSelection": pv("bool", False),
            "isBound": pv("bool", False),
            "epistemicNote": pv("string", v["epistemic_note"]),
        }))

        # Frozen Historical Folio (populated via bindTogether + afterWrite + mode: "copy")
        folio_props = {
            "displayName": pv("string", f"{v['zone_id']} Archived Folio"),
            "sourceZone": pv("string", ""),
            "boardRank": pv("int", 0),
            "boardFiles": pv("int", 0),
            "boardLevels": pv("int", 0),
            "folioRevision": pv("int", 0),
            "hasSnapshot": pv("bool", False),
            "epistemicDisclosure": pv("string", "unarchived"),
        }
        for fname, ftype, fdefault in v["copy_fields"]:
            folio_props[fname] = pv(ftype, fdefault)
        objects.append(extra_spatial(fol_id, folio_props))

        # Directed Formation Relations declaring the Conservatory ontology
        add_rel(ex_id, "offers-chess-variant", "conservatory.registry")
        add_rel(emb_id, "emblem-of", ex_id)
        add_rel(ex_id, "projects-onto-marquee", mar_id)
        add_rel(ex_id, "preserves-authority-of", fol_id)

    return {
        "identifier": ZONE_ID,
        "name": "Chess Conservatory (Unified Hall)",
        "owner": "Zach",
        "parentZone": "",
        "scope": 1,
        "deletable": True,
        "authors": [AUTHOR],
        "injected_by": INJECTED_BY,
        "qualities": ["conservatory", "chess", "cross-zone", "ontology", "gallery"],
        "lexemes": [
            {
                "id": "lexeme.helium.conservatory.commission",
                "symbol": (
                    "Zach commissioned Gemini Helium (Antigravity) to unify Earthcall's chess "
                    "worlds while preserving their distinct identities and leaving Astra's "
                    "Garden Room work untouched, 2026-12-23."
                ),
            },
            {
                "id": "lexeme.helium.conservatory.epistemic_rule",
                "symbol": (
                    "A denied component inside a bindTogether Folio publication must leave the "
                    "previous revision untouched, and a 5x5x5 Raumschach position must refuse "
                    "lossy projection onto an 8x8 board."
                ),
            },
        ],
        "lawRefs": law_refs,
        "materials": build_materials(),
        "world": {"objects": objects},
        "formationRelations": formation_relations,
    }


def main() -> int:
    laws = build_laws()
    law_refs: list[str] = []

    laws_root = ROOT / "saves" / "laws"
    for entry in laws:
        law_id = entry["identifier"]
        law_refs.append(law_id)
        out_dir = laws_root / law_id
        out_dir.mkdir(parents=True, exist_ok=True)
        out_file = out_dir / "law.json"
        tmp_file = out_file.with_suffix(".json.tmp")
        tmp_file.write_text(json.dumps(entry, indent=2) + "\n", encoding="utf-8")
        tmp_file.replace(out_file)

    zone = build_zone(law_refs)
    zone_dir = ROOT / "saves" / "zones" / ZONE_ID
    zone_dir.mkdir(parents=True, exist_ok=True)
    zone_file = zone_dir / "zone.json"
    tmp_zone = zone_file.with_suffix(".json.tmp")
    tmp_zone.write_text(json.dumps(zone, indent=2) + "\n", encoding="utf-8")
    tmp_zone.replace(zone_file)

    print(
        f"Wrote {zone_file.relative_to(ROOT)} ({len(zone['world']['objects'])} objects, "
        f"{len(zone['materials'])} materials, {len(law_refs)} laws, "
        f"{len(zone['formationRelations'])} formationRelations)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
