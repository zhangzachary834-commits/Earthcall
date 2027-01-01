#!/usr/bin/env python3
"""First-Mover authoring of true 3D Chess (5x5x5 Raumschach) as Earthcall data.

Zero new C++ classes. Zero new enums. Zero buried y=-2 cubes. Zero forged "Player".
Zero ShapeKind::Cube anywhere in the Zone (all cells use RoundedBox crystal slabs;
all pieces use distinct 3D primitives: Sphere, Cylinder, Ovoid, Cone, Torus,
Ellipsoid, Paraboloid).

True 3D rules (Ferdinand Maack's 5x5x5 Raumschach, 1907):
  - Board: 5 files (x: 0..4, a..e) x 5 ranks (y: 0..4, 1..5) x 5 levels (z: 0..4, floor 1..5).
  - Rook (role 1): 6 face-orthogonal rays along X, Y, or Z (path-blocked).
  - Bishop (role 2): 12 edge-diagonal rays in XY, XZ, or YZ planes (path-blocked).
  - Unicorn (role 3): 8 true 3D space-diagonal rays |dx|==|dy|==|dz|>0 (path-blocked).
  - Queen (role 4): all 26 3D rays (Rook + Bishop + Unicorn, path-blocked).
  - Knight (role 5): 24 true 3D jumps (dx^2 + dy^2 + dz^2 == 5, leaps over blockers).
  - King (role 6): all 26 adjacent 3D cells (steps == 1).
  - Pawn (role 0): advances along +Y or +Z (White) / -Y or -Z (Black), captures
    diagonally in XY, XZ, or YZ toward its forward axes, promotes to Queen at far corner.
  - Friendly-fire blocked, enemy capture parks pieces visibly on side Capture Racks,
    King capture ends the game cleanly, turn alternates strictly on valid moves.

Author: Gemini Helium (Antigravity), acting as First Mover under Zach's commission.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AUTHOR = "GeminiHelium"
INJECTED_BY = "Antigravity / Gemini Helium, 2026-12-21 Raumschach 5x5x5 3D Chess Zone authoring"
ZONE_ID = "Chess3D"

BOARD_N = 5
TILE = 1.25          # world spacing between adjacent files/ranks
LEVEL_STEP = 2.00    # vertical world spacing between stacked glass tiers
BASE_Y = 0.65        # bottom level sits cleanly ABOVE the floor (y > 0)
CELL_HALF_H = 0.04   # cell slab thickness = 0.08 m

# Role constants (data values in dynamic property chessRole, NOT a C++ enum)
PAWN, ROOK, BISHOP, UNICORN, QUEEN, KNIGHT, KING = 0, 1, 2, 3, 4, 5, 6
WHITE, BLACK = 0, 1

# Distinct 3D ShapeKind per role (append-only ObjectTypes.hpp)
ROLE_SHAPE = {
    PAWN:    (2, [0.46, 0.50, 0.46], 0.29),  # Sphere
    ROOK:    (3, [0.64, 0.72, 0.64], 0.40),  # Cylinder
    BISHOP:  (6, [0.56, 0.88, 0.56], 0.48),  # Ovoid
    UNICORN: (4, [0.54, 0.98, 0.54], 0.53),  # Cone (iconic 3D space-diagonal horn!)
    QUEEN:   (8, [0.70, 0.70, 0.70], 0.48),  # Torus crown
    KNIGHT:  (5, [0.50, 0.72, 0.82], 0.40),  # Ellipsoid steed
    KING:    (7, [0.70, 1.06, 0.70], 0.57),  # Paraboloid spire
}

ROLE_NAME = {
    PAWN: "Pawn",
    ROOK: "Rook",
    BISHOP: "Bishop",
    UNICORN: "Unicorn",
    QUEEN: "Queen",
    KNIGHT: "Knight",
    KING: "King",
}

ROLE_SLUG = {
    PAWN: "pawn",
    ROOK: "rook",
    BISHOP: "bishop",
    UNICORN: "unicorn",
    QUEEN: "queen",
    KNIGHT: "knight",
    KING: "king",
}


def world_pos(gx: int, gy: int, gz: int, y_offset: float = 0.0) -> list[float]:
    return [
        round((gx - 2.0) * TILE, 4),
        round(BASE_Y + gz * LEVEL_STEP + y_offset, 4),
        round((gy - 2.0) * TILE, 4),
    ]


def col_major_scale_translate(sx: float, sy: float, sz: float, tx: float, ty: float, tz: float) -> list[float]:
    return [
        sx, 0.0, 0.0, 0.0,
        0.0, sy, 0.0, 0.0,
        0.0, 0.0, sz, 0.0,
        tx, ty, tz, 1.0,
    ]


def pv(t: str, v) -> dict:
    return {"t": t, "v": v}


# ---------------------------------------------------------------------------
# ConditionNode & ActionNode helpers (exact ConditionModel.hpp / ActionModel.hpp)
# ---------------------------------------------------------------------------
def cmp_lit(path: str, op: int, t: str, v) -> dict:
    return {"kind": 0, "path": path, "op": op, "operand": pv(t, v)}


def cmp_path(path: str, op: int, operand_path: str) -> dict:
    return {"kind": 0, "path": path, "op": op, "operandPath": operand_path}


def related(rel_type: str, other_id: str) -> dict:
    return {"kind": 2, "relationType": rel_type, "otherId": other_id}


def all_of(*children: dict) -> dict:
    return {"kind": 3, "children": list(children)}


def any_of(*children: dict) -> dict:
    return {"kind": 4, "children": list(children)}


def not_of(child: dict) -> dict:
    return {"kind": 5, "children": [child]}


def for_any(inner: dict, being_kind: int = 1) -> dict:
    return {"kind": 9, "beingKind": being_kind, "children": [inner]}


def set_lit(path: str, t: str, v) -> dict:
    return {"kind": 0, "path": path, "operand": pv(t, v)}


def add_lit(path: str, t: str, v) -> dict:
    return {"kind": 1, "path": path, "operand": pv(t, v)}


def seq(*children: dict) -> dict:
    return {"kind": 5, "children": list(children)}


def publish(event_type: str, subject: str = "", obj: str = "") -> dict:
    node = {"kind": 10, "eventType": event_type}
    if subject:
        node["publishSubject"] = subject
    if obj:
        node["publishObject"] = obj
    return node


def scalar_leaf(terms: list[dict]) -> dict:
    return {"op": 0, "scalarForm": {"terms": terms}}


def term(c: float, factors: dict[str, float] | None = None) -> dict:
    t = {"c": float(c)}
    if factors:
        t["factors"] = {k: float(v) for k, v in factors.items()}
    return t


def m_abs(child: dict) -> dict:
    return {"op": 25, "children": [child]}


def m_add(a: dict, b: dict) -> dict:
    return {"op": 4, "children": [a, b]}


def m_sub(a: dict, b: dict) -> dict:
    return {"op": 5, "children": [a, b]}


def m_scale(factor: float, child: dict) -> dict:
    return {"op": 6, "children": [scalar_leaf([term(factor)]), child]}


def m_clamp(val: dict, lo: float, hi: float) -> dict:
    return {"op": 26, "children": [val, scalar_leaf([term(lo)]), scalar_leaf([term(hi)])]}


def m_max(a: dict, b: dict) -> dict:
    # Exact continuous max(a, b) = 0.5 * (a + b + |a - b|)
    return m_scale(0.5, m_add(m_add(a, b), m_abs(m_sub(a, b))))


def map_node(path: str, bindings: dict[str, str], math_node: dict) -> dict:
    return {
        "kind": 8,
        "path": path,
        "bindings": bindings,
        "function": {
            "input": "x",
            "pieces": [{"hasLo": False, "hasHi": False, "mathNode": math_node}],
        },
    }


def map_linear(path: str, bindings: dict[str, str], terms: list[dict]) -> dict:
    return map_node(path, bindings, scalar_leaf(terms))


# ---------------------------------------------------------------------------
# Reusable first-order predicate helpers
# ---------------------------------------------------------------------------
def piece_at(gx_path: str, gy_path: str, gz_path: str, extra: list[dict] | None = None) -> dict:
    clauses = [
        related("instance-of", "category.chess3d.piece"),
        cmp_lit("onBoard", 0, "bool", True),
        cmp_path("gridX", 0, gx_path),
        cmp_path("gridY", 0, gy_path),
        cmp_path("gridZ", 0, gz_path),
    ]
    if extra:
        clauses.extend(extra)
    return for_any(all_of(*clauses), being_kind=1)


def target_empty() -> dict:
    return not_of(piece_at("@state.chess3d.targetX", "@state.chess3d.targetY", "@state.chess3d.targetZ"))


def target_has_friendly() -> dict:
    return piece_at(
        "@state.chess3d.targetX",
        "@state.chess3d.targetY",
        "@state.chess3d.targetZ",
        [cmp_path("chessColor", 0, "@state.chess3d.turn")],
    )


def friendly_clear() -> dict:
    return not_of(target_has_friendly())


def target_has_enemy() -> dict:
    return piece_at(
        "@state.chess3d.targetX",
        "@state.chess3d.targetY",
        "@state.chess3d.targetZ",
        [cmp_path("chessColor", 1, "@state.chess3d.turn")],
    )


def path_clear() -> dict:
    # Checks intermediate ray cells s1 (steps >= 2), s2 (steps >= 3), s3 (steps >= 4).
    # Evaluated atomically via first-order ForAny over all live onBoard pieces.
    return all_of(
        any_of(
            cmp_lit("@state.chess3d.steps", 2, "int", 2),
            not_of(piece_at("@state.chess3d.s1x", "@state.chess3d.s1y", "@state.chess3d.s1z")),
        ),
        any_of(
            cmp_lit("@state.chess3d.steps", 2, "int", 3),
            not_of(piece_at("@state.chess3d.s2x", "@state.chess3d.s2y", "@state.chess3d.s2z")),
        ),
        any_of(
            cmp_lit("@state.chess3d.steps", 2, "int", 4),
            not_of(piece_at("@state.chess3d.s3x", "@state.chess3d.s3y", "@state.chess3d.s3z")),
        ),
    )


def commit_move_actions() -> dict:
    return seq(
        map_linear("gridX", {"tx": "@state.chess3d.targetX"}, [term(1.0, {"tx": 1.0})]),
        map_linear("gridY", {"ty": "@state.chess3d.targetY"}, [term(1.0, {"ty": 1.0})]),
        map_linear("gridZ", {"tz": "@state.chess3d.targetZ"}, [term(1.0, {"tz": 1.0})]),
        set_lit("hasMoved", "bool", True),
        set_lit("isSelected", "bool", False),
        map_linear("position.x", {"tx": "@state.chess3d.targetX"}, [term(TILE, {"tx": 1.0}), term(-2.0 * TILE)]),
        map_linear("position.y", {"tz": "@state.chess3d.targetZ", "ro": "restOffset"},
                   [term(LEVEL_STEP, {"tz": 1.0}), term(1.0, {"ro": 1.0}), term(BASE_Y)]),
        map_linear("position.z", {"ty": "@state.chess3d.targetY"}, [term(TILE, {"ty": 1.0}), term(-2.0 * TILE)]),
        set_lit("@state.chess3d.selectionActive", "bool", False),
        set_lit("@state.chess3d.selectedX", "int", -1),
        set_lit("@state.chess3d.selectedY", "int", -1),
        set_lit("@state.chess3d.selectedZ", "int", -1),
        add_lit("@state.chess3d.moveCount", "int", 1),
        publish("piece-moved"),
    )


def base_move_condition(role: int, color: int | None = None) -> list[dict]:
    clauses = [
        related("instance-of", "category.chess3d.piece"),
        cmp_lit("onBoard", 0, "bool", True),
        cmp_lit("isSelected", 0, "bool", True),
        cmp_lit("chessRole", 0, "int", role),
        cmp_path("chessColor", 0, "@state.chess3d.turn"),
        cmp_lit("@state.chess3d.selectionActive", 0, "bool", True),
        cmp_lit("@state.chess3d.gameOver", 0, "bool", False),
    ]
    if color is not None:
        clauses.append(cmp_lit("chessColor", 0, "int", color))
    return clauses


def make_law(law_id: str, name: str, scope: int, triggers: list[str], condition: dict, action: dict) -> dict:
    return {
        "authors": [AUTHOR],
        "identifier": law_id,
        "injected_by": INJECTED_BY,
        "law": {
            "id": law_id,
            "name": name,
            "enabled": True,
            "activation": 0,  # OnEvent
            "scope": scope,   # 0 = event subject, 1 = Everyone in Zone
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

    # 1. Click intake: object-clicked -> board-clicked with full 3D ray geometry
    dx_node = scalar_leaf([term(1.0, {"dx": 1.0})])
    dy_node = scalar_leaf([term(1.0, {"dy": 1.0})])
    dz_node = scalar_leaf([term(1.0, {"dz": 1.0})])
    adx_var = scalar_leaf([term(1.0, {"adx": 1.0})])
    ady_var = scalar_leaf([term(1.0, {"ady": 1.0})])
    adz_var = scalar_leaf([term(1.0, {"adz": 1.0})])

    laws.append(make_law(
        "law-chess3d-click",
        "handle-chess3d-click",
        scope=0,
        triggers=["object-clicked"],
        condition=all_of(
            cmp_lit("@state.chess3d.gameOver", 0, "bool", False),
            any_of(
                related("instance-of", "category.chess3d.cell"),
                all_of(
                    related("instance-of", "category.chess3d.piece"),
                    cmp_lit("onBoard", 0, "bool", True),
                ),
            ),
        ),
        action=seq(
            map_linear("@state.chess3d.targetX", {"gx": "gridX"}, [term(1.0, {"gx": 1.0})]),
            map_linear("@state.chess3d.targetY", {"gy": "gridY"}, [term(1.0, {"gy": 1.0})]),
            map_linear("@state.chess3d.targetZ", {"gz": "gridZ"}, [term(1.0, {"gz": 1.0})]),
            map_linear("@state.chess3d.dx", {"tx": "@state.chess3d.targetX", "sx": "@state.chess3d.selectedX"},
                       [term(1.0, {"tx": 1.0}), term(-1.0, {"sx": 1.0})]),
            map_linear("@state.chess3d.dy", {"ty": "@state.chess3d.targetY", "sy": "@state.chess3d.selectedY"},
                       [term(1.0, {"ty": 1.0}), term(-1.0, {"sy": 1.0})]),
            map_linear("@state.chess3d.dz", {"tz": "@state.chess3d.targetZ", "sz": "@state.chess3d.selectedZ"},
                       [term(1.0, {"tz": 1.0}), term(-1.0, {"sz": 1.0})]),
            map_node("@state.chess3d.adx", {"dx": "@state.chess3d.dx"}, m_abs(dx_node)),
            map_node("@state.chess3d.ady", {"dy": "@state.chess3d.dy"}, m_abs(dy_node)),
            map_node("@state.chess3d.adz", {"dz": "@state.chess3d.dz"}, m_abs(dz_node)),
            map_linear(
                "@state.chess3d.distSq",
                {"dx": "@state.chess3d.dx", "dy": "@state.chess3d.dy", "dz": "@state.chess3d.dz"},
                [term(1.0, {"dx": 2.0}), term(1.0, {"dy": 2.0}), term(1.0, {"dz": 2.0})],
            ),
            map_node(
                "@state.chess3d.steps",
                {"adx": "@state.chess3d.adx", "ady": "@state.chess3d.ady", "adz": "@state.chess3d.adz"},
                m_max(m_max(adx_var, ady_var), adz_var),
            ),
            map_node("@state.chess3d.ux", {"dx": "@state.chess3d.dx"}, m_clamp(dx_node, -1.0, 1.0)),
            map_node("@state.chess3d.uy", {"dy": "@state.chess3d.dy"}, m_clamp(dy_node, -1.0, 1.0)),
            map_node("@state.chess3d.uz", {"dz": "@state.chess3d.dz"}, m_clamp(dz_node, -1.0, 1.0)),
            # Intermediate ray coordinates s1, s2, s3 (used only when steps >= 2, 3, 4)
            map_linear("@state.chess3d.s1x", {"sx": "@state.chess3d.selectedX", "ux": "@state.chess3d.ux"},
                       [term(1.0, {"sx": 1.0}), term(1.0, {"ux": 1.0})]),
            map_linear("@state.chess3d.s1y", {"sy": "@state.chess3d.selectedY", "uy": "@state.chess3d.uy"},
                       [term(1.0, {"sy": 1.0}), term(1.0, {"uy": 1.0})]),
            map_linear("@state.chess3d.s1z", {"sz": "@state.chess3d.selectedZ", "uz": "@state.chess3d.uz"},
                       [term(1.0, {"sz": 1.0}), term(1.0, {"uz": 1.0})]),
            map_linear("@state.chess3d.s2x", {"sx": "@state.chess3d.selectedX", "ux": "@state.chess3d.ux"},
                       [term(1.0, {"sx": 1.0}), term(2.0, {"ux": 1.0})]),
            map_linear("@state.chess3d.s2y", {"sy": "@state.chess3d.selectedY", "uy": "@state.chess3d.uy"},
                       [term(1.0, {"sy": 1.0}), term(2.0, {"uy": 1.0})]),
            map_linear("@state.chess3d.s2z", {"sz": "@state.chess3d.selectedZ", "uz": "@state.chess3d.uz"},
                       [term(1.0, {"sz": 1.0}), term(2.0, {"uz": 1.0})]),
            map_linear("@state.chess3d.s3x", {"sx": "@state.chess3d.selectedX", "ux": "@state.chess3d.ux"},
                       [term(1.0, {"sx": 1.0}), term(3.0, {"ux": 1.0})]),
            map_linear("@state.chess3d.s3y", {"sy": "@state.chess3d.selectedY", "uy": "@state.chess3d.uy"},
                       [term(1.0, {"sy": 1.0}), term(3.0, {"uy": 1.0})]),
            map_linear("@state.chess3d.s3z", {"sz": "@state.chess3d.selectedZ", "uz": "@state.chess3d.uz"},
                       [term(1.0, {"sz": 1.0}), term(3.0, {"uz": 1.0})]),
            set_lit("@state.chess3d.justDeselected", "bool", False),
            publish("board-clicked", subject="state.chess3d"),
        ),
    ))

    # 2. Selection switching: deselect previous piece when clicking a different friendly piece
    laws.append(make_law(
        "law-chess3d-deselect-others",
        "deselect-other-chess3d-pieces",
        scope=1,
        triggers=["board-clicked"],
        condition=all_of(
            related("instance-of", "category.chess3d.piece"),
            cmp_lit("onBoard", 0, "bool", True),
            cmp_lit("isSelected", 0, "bool", True),
            target_has_friendly(),
            any_of(
                cmp_path("gridX", 1, "@state.chess3d.targetX"),
                cmp_path("gridY", 1, "@state.chess3d.targetY"),
                cmp_path("gridZ", 1, "@state.chess3d.targetZ"),
            ),
        ),
        action=seq(
            set_lit("isSelected", "bool", False),
            map_linear("position.y", {"gz": "gridZ", "ro": "restOffset"},
                       [term(LEVEL_STEP, {"gz": 1.0}), term(1.0, {"ro": 1.0}), term(BASE_Y)]),
        ),
    ))

    # 3. Self-deselect when clicking the already-selected piece
    laws.append(make_law(
        "law-chess3d-deselect-self",
        "deselect-self-chess3d-piece",
        scope=1,
        triggers=["board-clicked"],
        condition=all_of(
            related("instance-of", "category.chess3d.piece"),
            cmp_lit("onBoard", 0, "bool", True),
            cmp_lit("isSelected", 0, "bool", True),
            cmp_path("gridX", 0, "@state.chess3d.targetX"),
            cmp_path("gridY", 0, "@state.chess3d.targetY"),
            cmp_path("gridZ", 0, "@state.chess3d.targetZ"),
        ),
        action=seq(
            set_lit("isSelected", "bool", False),
            map_linear("position.y", {"gz": "gridZ", "ro": "restOffset"},
                       [term(LEVEL_STEP, {"gz": 1.0}), term(1.0, {"ro": 1.0}), term(BASE_Y)]),
            set_lit("@state.chess3d.selectionActive", "bool", False),
            set_lit("@state.chess3d.justDeselected", "bool", True),
            set_lit("@state.chess3d.selectedX", "int", -1),
            set_lit("@state.chess3d.selectedY", "int", -1),
            set_lit("@state.chess3d.selectedZ", "int", -1),
        ),
    ))

    # 4. Select friendly piece (lifts piece by +0.35 m for unmistakable 3D feedback!)
    laws.append(make_law(
        "law-chess3d-select",
        "select-chess3d-piece",
        scope=1,
        triggers=["board-clicked"],
        condition=all_of(
            related("instance-of", "category.chess3d.piece"),
            cmp_lit("onBoard", 0, "bool", True),
            cmp_lit("isSelected", 0, "bool", False),
            cmp_lit("@state.chess3d.justDeselected", 0, "bool", False),
            cmp_path("chessColor", 0, "@state.chess3d.turn"),
            cmp_path("gridX", 0, "@state.chess3d.targetX"),
            cmp_path("gridY", 0, "@state.chess3d.targetY"),
            cmp_path("gridZ", 0, "@state.chess3d.targetZ"),
        ),
        action=seq(
            set_lit("isSelected", "bool", True),
            map_linear("position.y", {"gz": "gridZ", "ro": "restOffset"},
                       [term(LEVEL_STEP, {"gz": 1.0}), term(1.0, {"ro": 1.0}), term(BASE_Y + 0.35)]),
            set_lit("@state.chess3d.selectionActive", "bool", True),
            map_linear("@state.chess3d.selectedX", {"gx": "gridX"}, [term(1.0, {"gx": 1.0})]),
            map_linear("@state.chess3d.selectedY", {"gy": "gridY"}, [term(1.0, {"gy": 1.0})]),
            map_linear("@state.chess3d.selectedZ", {"gz": "gridZ"}, [term(1.0, {"gz": 1.0})]),
        ),
    ))

    # 5. White Pawn quiet step: (0, +1, 0) OR (0, 0, +1) into EMPTY cell
    laws.append(make_law(
        "law-chess3d-pawn-w-step",
        "raumschach-white-pawn-step",
        scope=1,
        triggers=["board-clicked"],
        condition=all_of(
            *base_move_condition(PAWN, WHITE),
            target_empty(),
            cmp_lit("@state.chess3d.dx", 0, "int", 0),
            any_of(
                all_of(cmp_lit("@state.chess3d.dy", 0, "int", 1), cmp_lit("@state.chess3d.dz", 0, "int", 0)),
                all_of(cmp_lit("@state.chess3d.dy", 0, "int", 0), cmp_lit("@state.chess3d.dz", 0, "int", 1)),
            ),
        ),
        action=commit_move_actions(),
    ))

    # 6. White Pawn capture: (+-1, +1, 0) OR (+-1, 0, +1) OR (0, +1, +1) onto ENEMY
    laws.append(make_law(
        "law-chess3d-pawn-w-capture",
        "raumschach-white-pawn-capture",
        scope=1,
        triggers=["board-clicked"],
        condition=all_of(
            *base_move_condition(PAWN, WHITE),
            target_has_enemy(),
            any_of(
                all_of(cmp_lit("@state.chess3d.adx", 0, "int", 1), cmp_lit("@state.chess3d.dy", 0, "int", 1), cmp_lit("@state.chess3d.dz", 0, "int", 0)),
                all_of(cmp_lit("@state.chess3d.adx", 0, "int", 1), cmp_lit("@state.chess3d.dy", 0, "int", 0), cmp_lit("@state.chess3d.dz", 0, "int", 1)),
                all_of(cmp_lit("@state.chess3d.adx", 0, "int", 0), cmp_lit("@state.chess3d.dy", 0, "int", 1), cmp_lit("@state.chess3d.dz", 0, "int", 1)),
            ),
        ),
        action=commit_move_actions(),
    ))

    # 7. Black Pawn quiet step: (0, -1, 0) OR (0, 0, -1) into EMPTY cell
    laws.append(make_law(
        "law-chess3d-pawn-b-step",
        "raumschach-black-pawn-step",
        scope=1,
        triggers=["board-clicked"],
        condition=all_of(
            *base_move_condition(PAWN, BLACK),
            target_empty(),
            cmp_lit("@state.chess3d.dx", 0, "int", 0),
            any_of(
                all_of(cmp_lit("@state.chess3d.dy", 0, "int", -1), cmp_lit("@state.chess3d.dz", 0, "int", 0)),
                all_of(cmp_lit("@state.chess3d.dy", 0, "int", 0), cmp_lit("@state.chess3d.dz", 0, "int", -1)),
            ),
        ),
        action=commit_move_actions(),
    ))

    # 8. Black Pawn capture: (+-1, -1, 0) OR (+-1, 0, -1) OR (0, -1, -1) onto ENEMY
    laws.append(make_law(
        "law-chess3d-pawn-b-capture",
        "raumschach-black-pawn-capture",
        scope=1,
        triggers=["board-clicked"],
        condition=all_of(
            *base_move_condition(PAWN, BLACK),
            target_has_enemy(),
            any_of(
                all_of(cmp_lit("@state.chess3d.adx", 0, "int", 1), cmp_lit("@state.chess3d.dy", 0, "int", -1), cmp_lit("@state.chess3d.dz", 0, "int", 0)),
                all_of(cmp_lit("@state.chess3d.adx", 0, "int", 1), cmp_lit("@state.chess3d.dy", 0, "int", 0), cmp_lit("@state.chess3d.dz", 0, "int", -1)),
                all_of(cmp_lit("@state.chess3d.adx", 0, "int", 0), cmp_lit("@state.chess3d.dy", 0, "int", -1), cmp_lit("@state.chess3d.dz", 0, "int", -1)),
            ),
        ),
        action=commit_move_actions(),
    ))

    # Shared 3D ray geometry predicates
    rook_geom = any_of(
        all_of(cmp_lit("@state.chess3d.adx", 4, "int", 0), cmp_lit("@state.chess3d.ady", 0, "int", 0), cmp_lit("@state.chess3d.adz", 0, "int", 0)),
        all_of(cmp_lit("@state.chess3d.adx", 0, "int", 0), cmp_lit("@state.chess3d.ady", 4, "int", 0), cmp_lit("@state.chess3d.adz", 0, "int", 0)),
        all_of(cmp_lit("@state.chess3d.adx", 0, "int", 0), cmp_lit("@state.chess3d.ady", 0, "int", 0), cmp_lit("@state.chess3d.adz", 4, "int", 0)),
    )
    bishop_geom = any_of(
        all_of(cmp_lit("@state.chess3d.adx", 4, "int", 0), cmp_path("@state.chess3d.adx", 0, "@state.chess3d.ady"), cmp_lit("@state.chess3d.adz", 0, "int", 0)),
        all_of(cmp_lit("@state.chess3d.adx", 4, "int", 0), cmp_path("@state.chess3d.adx", 0, "@state.chess3d.adz"), cmp_lit("@state.chess3d.ady", 0, "int", 0)),
        all_of(cmp_lit("@state.chess3d.ady", 4, "int", 0), cmp_path("@state.chess3d.ady", 0, "@state.chess3d.adz"), cmp_lit("@state.chess3d.adx", 0, "int", 0)),
    )
    unicorn_geom = all_of(
        cmp_lit("@state.chess3d.adx", 4, "int", 0),
        cmp_path("@state.chess3d.adx", 0, "@state.chess3d.ady"),
        cmp_path("@state.chess3d.adx", 0, "@state.chess3d.adz"),
    )

    # 9. Rook: 6 face-orthogonal 3D rays, path-blocked
    laws.append(make_law(
        "law-chess3d-rook",
        "raumschach-rook-move",
        scope=1,
        triggers=["board-clicked"],
        condition=all_of(*base_move_condition(ROOK), friendly_clear(), path_clear(), rook_geom),
        action=commit_move_actions(),
    ))

    # 10. Bishop: 12 plane-diagonal rays across XY, XZ, YZ, path-blocked
    laws.append(make_law(
        "law-chess3d-bishop",
        "raumschach-bishop-move",
        scope=1,
        triggers=["board-clicked"],
        condition=all_of(*base_move_condition(BISHOP), friendly_clear(), path_clear(), bishop_geom),
        action=commit_move_actions(),
    ))

    # 11. Unicorn: 8 TRUE 3D SPACE DIAGONALS (|dx| == |dy| == |dz| > 0), path-blocked
    laws.append(make_law(
        "law-chess3d-unicorn",
        "raumschach-unicorn-move",
        scope=1,
        triggers=["board-clicked"],
        condition=all_of(*base_move_condition(UNICORN), friendly_clear(), path_clear(), unicorn_geom),
        action=commit_move_actions(),
    ))

    # 12. Queen: all 26 3D rays (Rook + Bishop + Unicorn), path-blocked
    laws.append(make_law(
        "law-chess3d-queen",
        "raumschach-queen-move",
        scope=1,
        triggers=["board-clicked"],
        condition=all_of(
            *base_move_condition(QUEEN),
            friendly_clear(),
            path_clear(),
            any_of(rook_geom, bishop_geom, unicorn_geom),
        ),
        action=commit_move_actions(),
    ))

    # 13. Knight: exact 3D leap dx^2 + dy^2 + dz^2 == 5 (unique to {2,1,0} permutations!)
    laws.append(make_law(
        "law-chess3d-knight",
        "raumschach-knight-move",
        scope=1,
        triggers=["board-clicked"],
        condition=all_of(
            *base_move_condition(KNIGHT),
            friendly_clear(),
            cmp_lit("@state.chess3d.distSq", 0, "int", 5),
        ),
        action=commit_move_actions(),
    ))

    # 14. King: all 26 adjacent 3D cells (Chebyshev radius steps == 1)
    laws.append(make_law(
        "law-chess3d-king",
        "raumschach-king-move",
        scope=1,
        triggers=["board-clicked"],
        condition=all_of(
            *base_move_condition(KING),
            friendly_clear(),
            cmp_lit("@state.chess3d.steps", 0, "int", 1),
        ),
        action=commit_move_actions(),
    ))

    # 15. Capture White piece -> visible White Capture Rack (x = -4.8, above floor!)
    laws.append(make_law(
        "law-chess3d-capture-white",
        "capture-white-piece-to-rack",
        scope=1,
        triggers=["piece-moved"],
        condition=all_of(
            related("instance-of", "category.chess3d.piece"),
            cmp_lit("onBoard", 0, "bool", True),
            cmp_lit("chessColor", 0, "int", WHITE),
            cmp_lit("@event.subject.chessColor", 0, "int", BLACK),
            cmp_path("gridX", 0, "@state.chess3d.targetX"),
            cmp_path("gridY", 0, "@state.chess3d.targetY"),
            cmp_path("gridZ", 0, "@state.chess3d.targetZ"),
        ),
        action=seq(
            set_lit("onBoard", "bool", False),
            set_lit("isSelected", "bool", False),
            set_lit("gridX", "int", -1),
            set_lit("gridY", "int", -1),
            set_lit("gridZ", "int", -1),
            map_linear("capturedSlot", {"s": "@state.chess3d.nextWhiteCapturedSlot"}, [term(1.0, {"s": 1.0})]),
            set_lit("position.x", "double", -4.8),
            map_linear("position.y", {"s": "@state.chess3d.nextWhiteCapturedSlot"}, [term(0.42, {"s": 1.0}), term(0.85)]),
            set_lit("position.z", "double", 0.0),
            add_lit("@state.chess3d.nextWhiteCapturedSlot", "int", 1),
            add_lit("@state.chess3d.blackCaptures", "int", 1),
            publish("piece-captured"),
        ),
    ))

    # 16. Capture Black piece -> visible Black Capture Rack (x = +4.8, above floor!)
    laws.append(make_law(
        "law-chess3d-capture-black",
        "capture-black-piece-to-rack",
        scope=1,
        triggers=["piece-moved"],
        condition=all_of(
            related("instance-of", "category.chess3d.piece"),
            cmp_lit("onBoard", 0, "bool", True),
            cmp_lit("chessColor", 0, "int", BLACK),
            cmp_lit("@event.subject.chessColor", 0, "int", WHITE),
            cmp_path("gridX", 0, "@state.chess3d.targetX"),
            cmp_path("gridY", 0, "@state.chess3d.targetY"),
            cmp_path("gridZ", 0, "@state.chess3d.targetZ"),
        ),
        action=seq(
            set_lit("onBoard", "bool", False),
            set_lit("isSelected", "bool", False),
            set_lit("gridX", "int", -1),
            set_lit("gridY", "int", -1),
            set_lit("gridZ", "int", -1),
            map_linear("capturedSlot", {"s": "@state.chess3d.nextBlackCapturedSlot"}, [term(1.0, {"s": 1.0})]),
            set_lit("position.x", "double", 4.8),
            map_linear("position.y", {"s": "@state.chess3d.nextBlackCapturedSlot"}, [term(0.42, {"s": 1.0}), term(0.85)]),
            set_lit("position.z", "double", 0.0),
            add_lit("@state.chess3d.nextBlackCapturedSlot", "int", 1),
            add_lit("@state.chess3d.whiteCaptures", "int", 1),
            publish("piece-captured"),
        ),
    ))

    # 17. King captured -> game over!
    laws.append(make_law(
        "law-chess3d-king-captured",
        "end-game-on-king-capture",
        scope=0,
        triggers=["piece-captured"],
        condition=all_of(
            related("instance-of", "category.chess3d.piece"),
            cmp_lit("chessRole", 0, "int", KING),
        ),
        action=seq(
            set_lit("@state.chess3d.gameOver", "bool", True),
            map_linear("@state.chess3d.winner", {"c": "chessColor"}, [term(-1.0, {"c": 1.0}), term(1.0)]),
        ),
    ))

    # 18. White pawn promotion at far upper corner (y == 4 && z == 4)
    laws.append(make_law(
        "law-chess3d-promote-white",
        "promote-white-pawn-to-queen",
        scope=0,
        triggers=["piece-moved"],
        condition=all_of(
            related("instance-of", "category.chess3d.piece"),
            cmp_lit("onBoard", 0, "bool", True),
            cmp_lit("chessColor", 0, "int", WHITE),
            cmp_lit("chessRole", 0, "int", PAWN),
            cmp_lit("gridY", 0, "int", 4),
            cmp_lit("gridZ", 0, "int", 4),
        ),
        action=seq(
            set_lit("chessRole", "int", QUEEN),
            set_lit("displayName", "string", "White Promoted Queen"),
        ),
    ))

    # 19. Black pawn promotion at far lower corner (y == 0 && z == 0)
    laws.append(make_law(
        "law-chess3d-promote-black",
        "promote-black-pawn-to-queen",
        scope=0,
        triggers=["piece-moved"],
        condition=all_of(
            related("instance-of", "category.chess3d.piece"),
            cmp_lit("onBoard", 0, "bool", True),
            cmp_lit("chessColor", 0, "int", BLACK),
            cmp_lit("chessRole", 0, "int", PAWN),
            cmp_lit("gridY", 0, "int", 0),
            cmp_lit("gridZ", 0, "int", 0),
        ),
        action=seq(
            set_lit("chessRole", "int", QUEEN),
            set_lit("displayName", "string", "Black Promoted Queen"),
        ),
    ))

    # 20. Turn alternation: exactly once per piece-moved (scope: 0!)
    laws.append(make_law(
        "law-chess3d-turn-advance",
        "advance-raumschach-turn",
        scope=0,
        triggers=["piece-moved"],
        condition=cmp_lit("@state.chess3d.gameOver", 0, "bool", False),
        action=map_linear("@state.chess3d.turn", {"t": "@state.chess3d.turn"},
                          [term(-1.0, {"t": 1.0}), term(1.0)]),
    ))

    return laws


def build_materials() -> list[dict]:
    return [
        {
            "id": "material.chess3d.tile_light",
            "name": "Frosted Pearl Glass Tile",
            "baseColor": [0.90, 0.92, 0.96],
            "opacity": 0.46,
            "roughness": 0.22,
            "metallic": 0.05,
        },
        {
            "id": "material.chess3d.tile_dark",
            "name": "Sapphire Slate Glass Tile",
            "baseColor": [0.22, 0.34, 0.50],
            "opacity": 0.54,
            "roughness": 0.26,
            "metallic": 0.08,
        },
        {
            "id": "material.chess3d.frame_brass",
            "name": "Brushed Brass Pillar",
            "baseColor": [0.76, 0.62, 0.34],
            "opacity": 1.0,
            "roughness": 0.30,
            "metallic": 0.80,
        },
        {
            "id": "material.chess3d.piece_white",
            "name": "Ivory Pearl Piece",
            "baseColor": [0.96, 0.94, 0.88],
            "opacity": 1.0,
            "roughness": 0.24,
            "metallic": 0.04,
        },
        {
            "id": "material.chess3d.piece_black",
            "name": "Obsidian Bronze Piece",
            "baseColor": [0.20, 0.22, 0.28],
            "opacity": 1.0,
            "roughness": 0.28,
            "metallic": 0.16,
        },
        {
            "id": "material.chess3d.unicorn_white",
            "name": "White Unicorn Pearl Gold",
            "baseColor": [0.98, 0.86, 0.52],
            "opacity": 1.0,
            "roughness": 0.20,
            "metallic": 0.35,
        },
        {
            "id": "material.chess3d.unicorn_black",
            "name": "Black Unicorn Royal Amethyst",
            "baseColor": [0.54, 0.28, 0.72],
            "opacity": 1.0,
            "roughness": 0.22,
            "metallic": 0.35,
        },
        {
            "id": "material.chess3d.rack",
            "name": "Walnut Gallery Capture Rack",
            "baseColor": [0.26, 0.19, 0.14],
            "opacity": 1.0,
            "roughness": 0.55,
            "metallic": 0.0,
        },
    ]


def build_zone(law_refs: list[str]) -> dict:
    objects: list[dict] = []
    formation_relations: list[dict] = []

    def add_rel(child_id: str, rel_type: str, parent_id: str) -> None:
        formation_relations.append({
            "entityA": child_id,
            "entityB": parent_id,
            "type": rel_type,
            "directed": True,
            "weight": 1.0,
        })

    def extra_spatial(obj_id: str, props: dict) -> dict:
        return {
            "objectID": obj_id,
            "shapeKind": 12,  # extra-spatial placeholder (zero 3D geometry, never y=-2!)
            "materialId": "",
            "center": [0.0, 0.0, 0.0],
            "transform": col_major_scale_translate(0.01, 0.01, 0.01, 0.0, 0.0, 0.0),
            "authoredProperties": props,
            "authors": [AUTHOR],
        }

    # First Mover identity (NOT a fake "Zach" Plush Object!)
    objects.append(extra_spatial(AUTHOR, {
        "displayName": pv("string", "Gemini Helium (First Mover)"),
        "onBehalfOf": pv("string", "Zach"),
    }))

    # Extra-spatial game state carrier
    objects.append(extra_spatial("state.chess3d", {
        "displayName": pv("string", "Raumschach 5x5x5 State"),
        "turn": pv("int", WHITE),
        "selectionActive": pv("bool", False),
        "justDeselected": pv("bool", False),
        "selectedX": pv("int", -1),
        "selectedY": pv("int", -1),
        "selectedZ": pv("int", -1),
        "targetX": pv("int", -1),
        "targetY": pv("int", -1),
        "targetZ": pv("int", -1),
        "dx": pv("int", 0),
        "dy": pv("int", 0),
        "dz": pv("int", 0),
        "adx": pv("int", 0),
        "ady": pv("int", 0),
        "adz": pv("int", 0),
        "distSq": pv("int", 0),
        "steps": pv("int", 0),
        "ux": pv("int", 0),
        "uy": pv("int", 0),
        "uz": pv("int", 0),
        "s1x": pv("int", -1),
        "s1y": pv("int", -1),
        "s1z": pv("int", -1),
        "s2x": pv("int", -1),
        "s2y": pv("int", -1),
        "s2z": pv("int", -1),
        "s3x": pv("int", -1),
        "s3y": pv("int", -1),
        "s3z": pv("int", -1),
        "nextWhiteCapturedSlot": pv("int", 0),
        "nextBlackCapturedSlot": pv("int", 0),
        "whiteCaptures": pv("int", 0),
        "blackCaptures": pv("int", 0),
        "moveCount": pv("int", 0),
        "gameOver": pv("bool", False),
        "winner": pv("int", -1),
    }))

    # Categories (extra-spatial Formation roots, ZERO y=-2 cubes!)
    for cat_id, label in [
        ("category.chess3d.cell", "Chess 3D Board Cell"),
        ("category.chess3d.piece", "Chess 3D Piece"),
        ("category.chess3d.decor", "Chess 3D Tower Architecture"),
    ]:
        objects.append(extra_spatial(cat_id, {"displayName": pv("string", label)}))

    # 125 clickable 5x5x5 translucent glass cells (RoundedBox = 9, ZERO ShapeKind::Cube!)
    for gz in range(BOARD_N):
        for gy in range(BOARD_N):
            for gx in range(BOARD_N):
                cid = f"cell-{gx}-{gy}-{gz}"
                pos = world_pos(gx, gy, gz, 0.0)
                is_light = (gx + gy + gz) % 2 == 0
                mat_id = "material.chess3d.tile_light" if is_light else "material.chess3d.tile_dark"
                col = [0.90, 0.92, 0.96] if is_light else [0.22, 0.34, 0.50]
                objects.append({
                    "objectID": cid,
                    "shapeKind": 9,  # RoundedBox crystal slab
                    "materialId": mat_id,
                    "center": pos,
                    "transform": col_major_scale_translate(1.12, 0.08, 1.12, pos[0], pos[1], pos[2]),
                    "faceColors": [col for _ in range(6)],
                    "authoredProperties": {
                        "displayName": pv("string", f"{'abcde'[gx]}{gy + 1} (Level {gz + 1})"),
                        "gridX": pv("int", gx),
                        "gridY": pv("int", gy),
                        "gridZ": pv("int", gz),
                    },
                    "authors": [AUTHOR],
                })
                add_rel(cid, "instance-of", "category.chess3d.cell")

    # 4 slender brushed brass corner pillars framing the 5-tier tower (strictly outside cells)
    pillar_h = BASE_Y + (BOARD_N - 1) * LEVEL_STEP + 0.35
    pillar_cy = pillar_h * 0.5
    for idx, (px, pz) in enumerate([(-3.35, -3.35), (3.35, -3.35), (-3.35, 3.35), (3.35, 3.35)]):
        pid = f"decor.chess3d.pillar.{idx}"
        objects.append({
            "objectID": pid,
            "shapeKind": 3,  # Cylinder
            "materialId": "material.chess3d.frame_brass",
            "center": [px, round(pillar_cy, 4), pz],
            "transform": col_major_scale_translate(0.14, pillar_h, 0.14, px, pillar_cy, pz),
            "faceColors": [[0.76, 0.62, 0.34] for _ in range(6)],
            "authoredProperties": {"displayName": pv("string", f"Tower Brass Pillar {idx + 1}")},
            "authors": [AUTHOR],
        })
        add_rel(pid, "instance-of", "category.chess3d.decor")

    # 2 side gallery Capture Rack pedestals (strictly above floor y = 0.22)
    for rack_id, rx, label in [
        ("decor.chess3d.rack.white", -4.8, "Captured White Gallery"),
        ("decor.chess3d.rack.black", 4.8, "Captured Black Gallery"),
    ]:
        objects.append({
            "objectID": rack_id,
            "shapeKind": 9,  # RoundedBox
            "materialId": "material.chess3d.rack",
            "center": [rx, 0.22, 0.0],
            "transform": col_major_scale_translate(1.25, 0.44, 1.85, rx, 0.22, 0.0),
            "faceColors": [[0.26, 0.19, 0.14] for _ in range(6)],
            "authoredProperties": {"displayName": pv("string", label)},
            "authors": [AUTHOR],
        })
        add_rel(rack_id, "instance-of", "category.chess3d.decor")

    # Authentic 5x5x5 Raumschach starting pieces (20 White + 20 Black = 40 pieces)
    setup: list[tuple[int, int, int, int, int]] = []
    # White back ranks (z = 0 & z = 1, y = 0) + pawn walls (y = 1)
    for gx, role in enumerate([ROOK, KNIGHT, KING, KNIGHT, ROOK]):
        setup.append((WHITE, role, gx, 0, 0))
    for gx in range(BOARD_N):
        setup.append((WHITE, PAWN, gx, 1, 0))
    for gx, role in enumerate([BISHOP, UNICORN, QUEEN, BISHOP, UNICORN]):
        setup.append((WHITE, role, gx, 0, 1))
    for gx in range(BOARD_N):
        setup.append((WHITE, PAWN, gx, 1, 1))

    # Black back ranks (z = 4 & z = 3, y = 4) + pawn walls (y = 3)
    for gx, role in enumerate([ROOK, KNIGHT, KING, KNIGHT, ROOK]):
        setup.append((BLACK, role, gx, 4, 4))
    for gx in range(BOARD_N):
        setup.append((BLACK, PAWN, gx, 3, 4))
    for gx, role in enumerate([BISHOP, UNICORN, QUEEN, BISHOP, UNICORN]):
        setup.append((BLACK, role, gx, 4, 3))
    for gx in range(BOARD_N):
        setup.append((BLACK, PAWN, gx, 3, 3))

    for color, role, gx, gy, gz in setup:
        cname = "white" if color == WHITE else "black"
        oid = f"piece-{cname}-{ROLE_SLUG[role]}-{gx}-{gy}-{gz}"
        shape_kind, scale, rest_offset = ROLE_SHAPE[role]
        pos = world_pos(gx, gy, gz, rest_offset)
        if role == UNICORN:
            mat_id = "material.chess3d.unicorn_white" if color == WHITE else "material.chess3d.unicorn_black"
            col = [0.98, 0.86, 0.52] if color == WHITE else [0.54, 0.28, 0.72]
        else:
            mat_id = "material.chess3d.piece_white" if color == WHITE else "material.chess3d.piece_black"
            col = [0.96, 0.94, 0.88] if color == WHITE else [0.20, 0.22, 0.28]

        objects.append({
            "objectID": oid,
            "shapeKind": shape_kind,
            "materialId": mat_id,
            "center": pos,
            "transform": col_major_scale_translate(scale[0], scale[1], scale[2], pos[0], pos[1], pos[2]),
            "faceColors": [col for _ in range(6)],
            "authoredProperties": {
                "displayName": pv("string", f"{cname.title()} {ROLE_NAME[role]}"),
                "chessColor": pv("int", color),
                "chessRole": pv("int", role),
                "gridX": pv("int", gx),
                "gridY": pv("int", gy),
                "gridZ": pv("int", gz),
                "restOffset": pv("double", rest_offset),
                "onBoard": pv("bool", True),
                "isSelected": pv("bool", False),
                "hasMoved": pv("bool", False),
                "capturedSlot": pv("int", -1),
            },
            "authors": [AUTHOR],
        })
        add_rel(oid, "instance-of", "category.chess3d.piece")

    return {
        "identifier": ZONE_ID,
        "name": "Chess 3D (Raumschach 5x5x5)",
        "owner": "Zach",
        "parentZone": "",
        "scope": 1,
        "deletable": True,
        "authors": [AUTHOR],
        "injected_by": INJECTED_BY,
        "qualities": ["game", "chess", "3d", "raumschach", "board"],
        "lexemes": [
            {
                "id": "lexeme.helium.chess3d.commission",
                "symbol": "Zach commissioned Gemini Helium (Antigravity) to build true 3D Chess (5x5x5 Raumschach with real 3D rules), 2026-12-21.",
            },
            {
                "id": "lexeme.helium.chess3d.rules",
                "symbol": "5x5x5 Raumschach: Rook (6 orthogonal rays), Bishop (12 plane diagonals), Unicorn (8 space diagonals), Queen (26 rays), Knight (dx^2+dy^2+dz^2=5 leaps), King (26 adjacent), Pawn (forward +Y or +Z for White, -Y or -Z for Black; diagonal captures; promotes at far corner).",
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

    print(f"Wrote {zone_file.relative_to(ROOT)} ({len(zone['world']['objects'])} objects, "
          f"{len(zone['materials'])} materials, {len(law_refs)} laws, "
          f"{len(zone['formationRelations'])} formationRelations)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
