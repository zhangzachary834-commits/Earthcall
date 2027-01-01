"""Generate Atelier v2, a pasteable Law Line 2D pixel & symmetry canvas editor.

Origination:
- Builds directly on Zach's direct Screen / Law Line direction, Codex / GPT-6.1 Sol's
  original 16x16 pixel-art editor (`scripts/author_law_line_pixel_art.py`, 2026-10-07),
  and Shape Garden's authored bitmap font / highlight / press-latch patterns
  (`scripts/author_law_line_shape_garden.py`, 2026-10-20).
- Extended here by Antigravity / Gemini Helium (session 2d5c1371-3a61-42a8-a353-152d8a2614a0)
  with: 16-color 2x8 palette, framed live brush preview swatch, active swatch & tool
  highlights, press-origin button latching, 3-step undo/redo with visual availability pips,
  eyedropper (PICK), canvas fill (FILL), horizontal mirror-stamp (SYM), flip H/V,
  rotate 90 CW, 3-way grid backdrop toggle, and mathematically centered OntoMath labels.

Zero C++ is added. Zero saves are modified by this script: it emits only the
reviewable single-line Law program `examples/law_line_canvas_editor_v2.txt`.
"""
from pathlib import Path

N = 16
ROOT = "my.atelier2"
SCREEN = "@screen-channel"
INPUT = "@interaction-channel"
RECORDER = "@screen-recorder"

# 16-color studio palette arranged 2 columns x 8 rows.
PALETTE = [
    (0.06, 0.08, 0.13), (1.00, 1.00, 1.00),  # Obsidian ink, Pure white
    (0.42, 0.47, 0.56), (0.98, 0.92, 0.80),  # Slate, Warm cream
    (0.95, 0.27, 0.36), (1.00, 0.52, 0.18),  # Coral red, Sunset orange
    (1.00, 0.82, 0.12), (0.48, 0.88, 0.32),  # Amber gold, Lime
    (0.14, 0.72, 0.46), (0.04, 0.78, 0.82),  # Emerald, Bright cyan
    (0.18, 0.52, 0.98), (0.36, 0.30, 0.88),  # Sky cobalt, Royal indigo
    (0.68, 0.30, 0.92), (0.94, 0.32, 0.74),  # Violet, Magenta
    (0.54, 0.31, 0.18), (0.76, 0.82, 0.90),  # Espresso, Ice silver
]

# Crisp 3x5 authored bitmap font (rendered as pure OntoMath Pieces; no Text2D).
FONT = {
    "A": ["010", "101", "111", "101", "101"],
    "B": ["110", "101", "110", "101", "110"],
    "C": ["011", "100", "100", "100", "011"],
    "D": ["110", "101", "101", "101", "110"],
    "E": ["111", "100", "110", "100", "111"],
    "F": ["111", "100", "110", "100", "100"],
    "G": ["011", "100", "101", "101", "011"],
    "H": ["101", "101", "111", "101", "101"],
    "I": ["111", "010", "010", "010", "111"],
    "K": ["101", "101", "110", "101", "101"],
    "L": ["100", "100", "100", "100", "111"],
    "M": ["101", "111", "111", "101", "101"],
    "N": ["110", "101", "101", "101", "101"],
    "O": ["010", "101", "101", "101", "010"],
    "P": ["110", "101", "110", "100", "100"],
    "R": ["110", "101", "110", "101", "101"],
    "S": ["011", "100", "010", "001", "110"],
    "T": ["111", "010", "010", "010", "010"],
    "U": ["101", "101", "101", "101", "111"],
    "V": ["101", "101", "101", "101", "010"],
    "W": ["101", "101", "111", "111", "101"],
    "X": ["101", "101", "010", "101", "101"],
    "Y": ["101", "101", "010", "010", "010"],
    "0": ["111", "101", "101", "101", "111"],
    "1": ["010", "110", "010", "010", "111"],
    "2": ["111", "001", "111", "100", "111"],
    "9": ["111", "101", "111", "001", "111"],
    " ": ["000", "000", "000", "000", "000"],
}

# Canvas geometry (centered 16x16 studio grid).
CV_X0, CV_Y0, CV_W, CV_H = 0.22, 0.08, 0.56, 0.84
CELL_W = CV_W / N
CELL_H = CV_H / N
GAP = 0.0008

# Studio colors.
COL_BG = (0.040, 0.050, 0.082)
COL_PANEL = (0.068, 0.086, 0.132)
COL_BORDER = (0.145, 0.190, 0.275)
COL_DIVIDER = (0.130, 0.165, 0.240)
COL_MAT = (0.046, 0.058, 0.095)
COL_TILE = (0.105, 0.132, 0.198)
COL_TILE_HIST = (0.205, 0.305, 0.525)
COL_TILE_CLEAR = (0.680, 0.235, 0.300)
COL_TILE_PNG = (0.115, 0.505, 0.455)
COL_TILE_CLOSE = (0.285, 0.305, 0.365)
COL_TILE_ERASE = (0.860, 0.875, 0.910)
COL_GOLD = (0.985, 0.745, 0.240)
COL_CYAN = (0.120, 0.820, 0.860)
COL_MUTED = (0.200, 0.245, 0.335)
COL_TEXT = (0.860, 0.895, 0.955)
COL_DARK_TEXT = (0.080, 0.100, 0.155)
COL_GRID_DARK = (0.075, 0.092, 0.145)
COL_GRID_LIGHT = (0.820, 0.845, 0.895)
COL_GRID_NONE = (1.000, 1.000, 1.000)


def num(x: float) -> str:
    return f"{x:.7g}"


def vec(c) -> str:
    return "(" + ", ".join(num(x) for x in c) + ")"


def selector(x0: float, y0: float, x1: float, y1: float) -> str:
    cx, hx = 0.5 * (x0 + x1), 0.5 * (x1 - x0)
    cy, hy = 0.5 * (y0 + y1), 0.5 * (y1 - y0)
    return (
        f"Intersection <a: $(Abs <value: $(u - {num(cx)})> - {num(hx)}), "
        f"b: $(Abs <value: $(v - {num(cy)})> - {num(hy)})>"
    )


def piece(c, rect=None) -> str:
    if rect is None:
        return f"Piece <value: $({vec(c)})>"
    return f"Piece <value: $({vec(c)})" + f", where: $({selector(*rect)})>"


def ink(c) -> str:
    return f"Piece <value: $({vec(c)})>"


def seq(actions) -> str:
    return "Sequence <children: [" + ", ".join(actions) + "]>"


def law(name: str, cond: str, actions, mode: str = "becomes true") -> str:
    return (
        f'called "Atelier2 {name}" {mode} if @terminal-channel.zone is "LawLine" and {cond} '
        f"then {seq(actions)}"
    )


def in_rect(prefix: str, x0: float, y0: float, x1: float, y1: float) -> str:
    return " and ".join(
        f"{prefix}{axis} {op} {num(val)}"
        for axis, op, val in [("U", ">=", x0), ("U", "<", x1), ("V", ">=", y0), ("V", "<", y1)]
    )


def live_hit(rect) -> str:
    return (
        f"is a Person and {ROOT}.enabled is true and {INPUT}.pointerLocked is false "
        f"and {INPUT}.leftDown is true and not {ROOT}.btnHeld is true and "
        + in_rect(f"{INPUT}.pointer", *rect)
    )


def btn_hit(rect) -> str:
    return (
        f"is a Person and {ROOT}.enabled is true and {ROOT}.ready is true "
        f"and {INPUT}.pointerLocked is false and {INPUT}.leftDown is true and "
        + in_rect(f"{ROOT}.press", *rect)
    )


def cell_path(field_name: str, idx: int) -> str:
    return f"{ROOT}.{field_name}.astDefinition.pieces.{idx}.mathNode"


def set_piece_ink(idx: int, ink_prop: str) -> str:
    return f"set {cell_path('canvas', idx)} to {ROOT}.{ink_prop}.mathNode"


def text_pieces(word: str, x: float, y: float, p: float = 0.0028, color=COL_TEXT, gap_y: float = 1.5):
    """Merge horizontal runs of '1' bits per glyph row to keep Piece count compact."""
    out = []
    for k, ch in enumerate(word):
        glyph = FONT.get(ch, FONT[" "])
        gx = x + k * 4 * p
        for j, row in enumerate(glyph):
            i = 0
            while i < 3:
                if row[i] == "1":
                    end = i + 1
                    while end < 3 and row[end] == "1":
                        end += 1
                    out.append(
                        piece(
                            color,
                            (
                                gx + i * p,
                                y + j * p * gap_y,
                                gx + end * p - 0.12 * p,
                                y + (j + 0.88) * p * gap_y,
                            ),
                        )
                    )
                    i = end
                else:
                    i += 1
    return out


def centered_text(word: str, rect, p: float, color=COL_TEXT, gap_y: float = 1.5, left_pad: float = 0.0):
    x0, y0, x1, y1 = rect
    tw = (len(word) * 4 - 1) * p
    th = 5 * p * gap_y
    tx = (x0 + left_pad) + 0.5 * ((x1 - (x0 + left_pad)) - tw)
    ty = y0 + 0.5 * ((y1 - y0) - th)
    return text_pieces(word, tx, ty, p, color, gap_y=gap_y)


def checkpoint() -> list[str]:
    return [
        f"set {ROOT}.undo3 to {ROOT}.undo2",
        f"set {ROOT}.undo2 to {ROOT}.undo1",
        f"set {ROOT}.undo1 to {ROOT}.canvas",
        f"set {ROOT}.canUndo3 to {ROOT}.canUndo2",
        f"set {ROOT}.canUndo2 to {ROOT}.canUndo1",
        f"set {ROOT}.canUndo1 to true",
        f"set {ROOT}.canRedo1 to false",
        f"set {ROOT}.canRedo2 to false",
        f"set {ROOT}.canRedo3 to false",
    ]


def btn_latch() -> list[str]:
    return [f"set {ROOT}.ready to false", f"set {ROOT}.btnHeld to true"]


def program():
    pieces = []
    sentences = []

    # --- 1. Foreground UI pieces (drawn FIRST because Piecewise is first-match) ---

    # Left panel header & framed live brush preview (inner dark mat makes gold pop!).
    pieces += text_pieces("ATELIER", 0.044, 0.068, 0.0038, COL_GOLD, gap_y=1.6)
    pieces += text_pieces("2", 0.158, 0.068, 0.0038, COL_CYAN, gap_y=1.6)

    preview_idx = len(pieces)
    pieces.append(piece(PALETTE[6], (0.055, 0.149, 0.165, 0.219)))
    pieces.append(piece(COL_MAT, (0.050, 0.143, 0.170, 0.225)))
    pieces.append(piece(COL_GOLD, (0.047, 0.139, 0.173, 0.229)))

    # 16-color 2x8 palette swatches + active indicator bar directly below each swatch.
    swatch_rects = []
    swatch_marks = []
    for i, rgb in enumerate(PALETTE):
        col = i % 2
        row = i // 2
        x0 = 0.047 + col * 0.066
        y0 = 0.258 + row * 0.072
        x1 = x0 + 0.056
        y1 = y0 + 0.048
        swatch_rects.append((x0, y0, x1, y1))
        swatch_marks.append(len(pieces))
        pieces.append(piece(COL_GOLD if i == 6 else COL_MUTED, (x0, y1 + 0.005, x1, y1 + 0.011)))
        pieces.append(piece(rgb, (x0, y0, x1, y1)))

    # Grid backdrop toggle under palette.
    grid_rect = (0.047, 0.848, 0.173, 0.900)
    pieces += centered_text("GRID", grid_rect, 0.0029, COL_TEXT, gap_y=1.55, left_pad=0.006)
    grid_mark_idx = len(pieces)
    pieces.append(piece(COL_CYAN, (0.047, 0.848, 0.053, 0.900)))
    pieces.append(piece(COL_TILE, grid_rect))

    # Right panel header & tools.
    pieces += centered_text("TOOLS", (0.818, 0.058, 0.966, 0.118), 0.0038, COL_TEXT, gap_y=1.6)

    def add_tool_tile(rect, label, bg, text_col=COL_TEXT, indicator_col=None, p=0.0026):
        x0, y0, x1, y1 = rect
        pad = 0.0055 if indicator_col is not None else 0.0
        pieces.extend(centered_text(label, rect, p, text_col, gap_y=1.5, left_pad=pad))
        ind_idx = None
        if indicator_col is not None:
            ind_idx = len(pieces)
            pieces.append(piece(indicator_col, (x0, y0, x0 + 0.0055, y1)))
        pieces.append(piece(bg, rect))
        return ind_idx

    pen_rect = (0.818, 0.136, 0.888, 0.192)
    pick_rect = (0.896, 0.136, 0.966, 0.192)
    erase_rect = (0.818, 0.206, 0.966, 0.260)
    fill_rect = (0.818, 0.276, 0.966, 0.330)
    sym_rect = (0.818, 0.354, 0.888, 0.408)
    rot_rect = (0.896, 0.354, 0.966, 0.408)
    fliph_rect = (0.818, 0.422, 0.888, 0.476)
    flipv_rect = (0.896, 0.422, 0.966, 0.476)

    undo_rect = (0.818, 0.512, 0.888, 0.572)
    redo_rect = (0.896, 0.512, 0.966, 0.572)
    clear_rect = (0.818, 0.622, 0.966, 0.680)
    png_rect = (0.818, 0.696, 0.966, 0.754)
    close_rect = (0.818, 0.844, 0.966, 0.900)

    pen_mark = add_tool_tile(pen_rect, "PEN", COL_TILE, COL_TEXT, COL_GOLD, p=0.0026)
    pick_mark = add_tool_tile(pick_rect, "PICK", COL_TILE, COL_TEXT, COL_MUTED, p=0.0025)
    erase_mark = add_tool_tile(erase_rect, "ERASE", COL_TILE_ERASE, COL_DARK_TEXT, COL_MUTED, p=0.0028)
    add_tool_tile(fill_rect, "FILL", COL_TILE, COL_TEXT, COL_CYAN, p=0.0028)

    # Subtle studio divider bars separating tool / transform / history / export / close groups.
    pieces.append(piece(COL_DIVIDER, (0.818, 0.341, 0.966, 0.344)))
    add_tool_tile(sym_rect, "SYM", COL_TILE, COL_TEXT, None, p=0.0026)
    add_tool_tile(rot_rect, "ROT", COL_TILE, COL_TEXT, None, p=0.0026)
    add_tool_tile(fliph_rect, "FLIPH", COL_TILE, COL_TEXT, None, p=0.0023)
    add_tool_tile(flipv_rect, "FLIPV", COL_TILE, COL_TEXT, None, p=0.0023)

    pieces.append(piece(COL_DIVIDER, (0.818, 0.493, 0.966, 0.496)))
    add_tool_tile(undo_rect, "UNDO", COL_TILE_HIST, COL_TEXT, None, p=0.0025)
    add_tool_tile(redo_rect, "REDO", COL_TILE_HIST, COL_TEXT, None, p=0.0025)

    # 3 undo availability pips & 3 redo availability pips under UNDO / REDO.
    undo_pips = []
    redo_pips = []
    for k in range(3):
        ux = 0.822 + k * 0.022
        undo_pips.append(len(pieces))
        pieces.append(piece(COL_MUTED, (ux, 0.582, ux + 0.018, 0.593)))
        rx = 0.900 + k * 0.022
        redo_pips.append(len(pieces))
        pieces.append(piece(COL_MUTED, (rx, 0.582, rx + 0.018, 0.593)))

    pieces.append(piece(COL_DIVIDER, (0.818, 0.606, 0.966, 0.609)))
    add_tool_tile(clear_rect, "CLEAR", COL_TILE_CLEAR, COL_TEXT, None, p=0.0028)
    add_tool_tile(png_rect, "PNG", COL_TILE_PNG, COL_TEXT, None, p=0.0030)
    pieces.append(piece(COL_DIVIDER, (0.818, 0.798, 0.966, 0.801)))
    add_tool_tile(close_rect, "CLOSE", COL_TILE_CLOSE, COL_TEXT, None, p=0.0028)

    # --- 2. Canvas cells (256 contiguous pieces starting at first_cell_idx) ---
    first_cell_idx = len(pieces)
    cell_rects = []
    for y in range(N):
        for x in range(N):
            x0 = CV_X0 + x * CELL_W
            y0 = CV_Y0 + y * CELL_H
            x1 = x0 + CELL_W
            y1 = y0 + CELL_H
            cell_rects.append((x0, y0, x1, y1))
            pieces.append(piece((1.0, 1.0, 1.0), (x0 + GAP, y0 + GAP, x1 - GAP, y1 - GAP)))

    def cidx(x: int, y: int) -> int:
        return first_cell_idx + y * N + x

    # --- 3. Background chrome layers (drawn LAST because first-match wins) ---
    grid_bg_idx = len(pieces)
    pieces.append(piece(COL_GRID_DARK, (CV_X0, CV_Y0, CV_X0 + CV_W, CV_Y0 + CV_H)))
    pieces.append(piece(COL_BORDER, (CV_X0 - 0.005, CV_Y0 - 0.008, CV_X0 + CV_W + 0.005, CV_Y0 + CV_H + 0.008)))
    pieces.append(piece(COL_PANEL, (0.025, 0.040, 0.195, 0.928)))
    pieces.append(piece(COL_BORDER, (0.022, 0.036, 0.198, 0.932)))
    pieces.append(piece(COL_PANEL, (0.805, 0.040, 0.975, 0.928)))
    pieces.append(piece(COL_BORDER, (0.802, 0.036, 0.978, 0.932)))
    pieces.append(piece(COL_BG))

    # --- 4. Laws ---
    source = "VectorField <pieces: [" + ", ".join(pieces) + "]>"
    sync_event = 'Publish "atelier2-ui-synced"'

    def on_sync(name: str, cond: str, actions) -> str:
        return (
            f'called "Atelier2 {name}" on "atelier2-ui-synced" '
            f'if @terminal-channel.zone is "LawLine" and {cond} then {seq(actions)}'
        )

    # Install (once per Person, guarded by my.atelier2.installed).
    setup = law(
        "Install",
        f"is a Person and not {ROOT}.installed is true",
        [
            f"remove property {SCREEN}.output.colorPath",
            f"remove property {SCREEN}.output.opacityPath",
            f"remove property {SCREEN}.output.opacity",
            f"remove property {SCREEN}.output.timePath",
            f"remove property {SCREEN}.output.time",
            f"remove property {SCREEN}.sample.request",
            f"add property {ROOT}.installed to true",
            f"add property {ROOT}.enabled to true",
            f"add property {ROOT}.ready to true",
            f"add property {ROOT}.btnHeld to false",
            f"add property {ROOT}.pressU to -1",
            f"add property {ROOT}.pressV to -1",
            f'add property {ROOT}.tool to "PEN"',
            f"add property {ROOT}.activeInk to 6",
            f"add property {ROOT}.gridMode to 0",
            f"add property {ROOT}.canUndo1 to false",
            f"add property {ROOT}.canUndo2 to false",
            f"add property {ROOT}.canUndo3 to false",
            f"add property {ROOT}.canRedo1 to false",
            f"add property {ROOT}.canRedo2 to false",
            f"add property {ROOT}.canRedo3 to false",
            f"add property {ROOT}.canvas to {source}",
            f"add property {ROOT}.blank to 0",
            f"add property {ROOT}.undo1 to 0",
            f"add property {ROOT}.undo2 to 0",
            f"add property {ROOT}.undo3 to 0",
            f"add property {ROOT}.redo1 to 0",
            f"add property {ROOT}.redo2 to 0",
            f"add property {ROOT}.redo3 to 0",
            f"add property {ROOT}.brush to {ink(PALETTE[6])}",
            *[f"add property {ROOT}.ink{i} to {ink(rgb)}" for i, rgb in enumerate(PALETTE)],
            f"add property {ROOT}.inkWhite to {ink((1.0, 1.0, 1.0))}",
            f"add property {ROOT}.inkGold to {ink(COL_GOLD)}",
            f"add property {ROOT}.inkCyan to {ink(COL_CYAN)}",
            f"add property {ROOT}.inkMuted to {ink(COL_MUTED)}",
            f"add property {ROOT}.inkText to {ink(COL_TEXT)}",
            f"add property {ROOT}.gridDark to {ink(COL_GRID_DARK)}",
            f"add property {ROOT}.gridLight to {ink(COL_GRID_LIGHT)}",
            f"add property {ROOT}.gridNone to {ink(COL_GRID_NONE)}",
            f"set {ROOT}.blank to {ROOT}.canvas",
            f"set {ROOT}.undo1 to {ROOT}.canvas",
            f"set {ROOT}.undo2 to {ROOT}.canvas",
            f"set {ROOT}.undo3 to {ROOT}.canvas",
            f"set {ROOT}.redo1 to {ROOT}.canvas",
            f"set {ROOT}.redo2 to {ROOT}.canvas",
            f"set {ROOT}.redo3 to {ROOT}.canvas",
            f"add property {SCREEN}.output.color to 0",
            f"set {SCREEN}.output.color to {ROOT}.canvas",
        ],
    )
    sentences.append(setup)

    # Display binding & release latch (the ONLY two `always` Laws — scoped to LawLine).
    sentences.append(
        law(
            "Display",
            f"is a Person and {ROOT}.enabled is true",
            [f"set {SCREEN}.output.color to {ROOT}.canvas"],
            mode="always",
        )
    )
    # Auto-withdraw direct Screen output whenever leaving LawLine or turning Atelier2 off.
    sentences.append(
        f'called "Atelier2 Hide Off" becomes true if is a Person and {ROOT}.installed is true '
        f"and not {ROOT}.enabled is true then "
        + seq(
            [
                f"remove property {SCREEN}.output.color",
                f"remove property {SCREEN}.output.colorPath",
            ]
        )
    )
    sentences.append(
        f'called "Atelier2 Hide Away" becomes true if is a Person and {ROOT}.installed is true '
        f'and not @terminal-channel.zone is "LawLine" then '
        + seq(
            [
                f"remove property {SCREEN}.output.color",
                f"remove property {SCREEN}.output.colorPath",
            ]
        )
    )
    sentences.append(
        law(
            "PressOrigin",
            f"is a Person and {ROOT}.enabled is true and {INPUT}.pointerLocked is false and {INPUT}.leftDown is true",
            [f"set {ROOT}.pressU to {INPUT}.pointerU", f"set {ROOT}.pressV to {INPUT}.pointerV"],
        )
    )
    sentences.append(
        law(
            "Release",
            f"is a Person and {ROOT}.installed is true and {INPUT}.leftDown is false",
            [
                f"set {ROOT}.ready to true",
                f"set {ROOT}.btnHeld to false",
                f"set {ROOT}.pressU to -1",
                f"set {ROOT}.pressV to -1",
            ],
            mode="always",
        )
    )

    # Event-driven UI indicator sync (single MathNode copy each, zero per-tick churn!).
    for k in range(3):
        n_idx = k + 1
        sentences.append(
            on_sync(
                f"UndoPipOn {n_idx}",
                f"is a Person and {ROOT}.enabled is true and {ROOT}.canUndo{n_idx} is true",
                [set_piece_ink(undo_pips[k], "inkGold")],
            )
        )
        sentences.append(
            on_sync(
                f"UndoPipOff {n_idx}",
                f"is a Person and {ROOT}.enabled is true and not {ROOT}.canUndo{n_idx} is true",
                [set_piece_ink(undo_pips[k], "inkMuted")],
            )
        )
        sentences.append(
            on_sync(
                f"RedoPipOn {n_idx}",
                f"is a Person and {ROOT}.enabled is true and {ROOT}.canRedo{n_idx} is true",
                [set_piece_ink(redo_pips[k], "inkCyan")],
            )
        )
        sentences.append(
            on_sync(
                f"RedoPipOff {n_idx}",
                f"is a Person and {ROOT}.enabled is true and not {ROOT}.canRedo{n_idx} is true",
                [set_piece_ink(redo_pips[k], "inkMuted")],
            )
        )
    # Keep preview swatch, grid backdrop, tool marks & active swatch synced after Undo/Redo/Clear.
    sentences.append(
        on_sync(
            "PreviewSync",
            f"is a Person and {ROOT}.enabled is true",
            [set_piece_ink(preview_idx, "brush")],
        )
    )
    for mode_idx, bg_prop, ind_prop in [
        (0, "gridDark", "inkCyan"),
        (1, "gridLight", "inkGold"),
        (2, "gridNone", "inkText"),
    ]:
        sentences.append(
            on_sync(
                f"GridSync {mode_idx}",
                f"is a Person and {ROOT}.enabled is true and {ROOT}.gridMode == {mode_idx}",
                [set_piece_ink(grid_bg_idx, bg_prop), set_piece_ink(grid_mark_idx, ind_prop)],
            )
        )
    for mode_name, pen_ink, pick_ink in [("PEN", "inkGold", "inkMuted"), ("PICK", "inkMuted", "inkCyan")]:
        sentences.append(
            on_sync(
                f"ToolSync {mode_name}",
                f'is a Person and {ROOT}.enabled is true and {ROOT}.tool == "{mode_name}"',
                [set_piece_ink(pen_mark, pen_ink), set_piece_ink(pick_mark, pick_ink)],
            )
        )
    sentences.append(
        on_sync(
            "EraseMarkOn",
            f"is a Person and {ROOT}.enabled is true and {ROOT}.activeInk == -1",
            [set_piece_ink(erase_mark, "inkGold")],
        )
    )
    sentences.append(
        on_sync(
            "EraseMarkOff",
            f"is a Person and {ROOT}.enabled is true and not {ROOT}.activeInk == -1",
            [set_piece_ink(erase_mark, "inkMuted")],
        )
    )
    for i, mark in enumerate(swatch_marks):
        sentences.append(
            on_sync(
                f"SwatchOn {i}",
                f"is a Person and {ROOT}.enabled is true and {ROOT}.activeInk == {i}",
                [set_piece_ink(mark, "inkGold")],
            )
        )
        sentences.append(
            on_sync(
                f"SwatchOff {i}",
                f"is a Person and {ROOT}.enabled is true and not {ROOT}.activeInk == {i}",
                [set_piece_ink(mark, "inkMuted")],
            )
        )

    # Palette swatch selection (copies from immutable palette Piece prototypes so
    # eyedropper Pick can never mutate a Law's literal Piece pointer in place).
    for i, _rgb in enumerate(PALETTE):
        actions = btn_latch() + [
            f"set {ROOT}.brush.mathNode to {ROOT}.ink{i}.mathNode",
            f"set {ROOT}.activeInk to {i}",
            f'set {ROOT}.tool to "PEN"',
            sync_event,
        ]
        sentences.append(law(f"Ink {i}", btn_hit(swatch_rects[i]), actions))

    # Tool buttons.
    sentences.append(
        law(
            "ToolPen",
            btn_hit(pen_rect),
            btn_latch() + [f'set {ROOT}.tool to "PEN"', sync_event],
        )
    )
    sentences.append(
        law(
            "ToolPick",
            btn_hit(pick_rect),
            btn_latch() + [f'set {ROOT}.tool to "PICK"', sync_event],
        )
    )
    sentences.append(
        law(
            "Eraser",
            btn_hit(erase_rect),
            btn_latch()
            + [
                f"set {ROOT}.brush.mathNode to {ROOT}.inkWhite.mathNode",
                f"set {ROOT}.activeInk to -1",
                f'set {ROOT}.tool to "PEN"',
                sync_event,
            ],
        )
    )

    # Grid backdrop cycle (0 -> 1 -> 2 -> 0).
    for mode_idx, next_mode in [(0, 1), (1, 2), (2, 0)]:
        sentences.append(
            law(
                f"GridMode {mode_idx}",
                btn_hit(grid_rect) + f" and {ROOT}.gridMode == {mode_idx}",
                btn_latch() + [f"set {ROOT}.gridMode to {next_mode}", sync_event],
            )
        )

    # Canvas actions: Fill, Mirror Left->Right, Flip H, Flip V, Rotate 90 CW.
    fill_writes = [set_piece_ink(cidx(x, y), "brush") for y in range(N) for x in range(N)]
    sentences.append(law("Fill", btn_hit(fill_rect), btn_latch() + checkpoint() + fill_writes + [sync_event]))

    sym_writes = [
        f"set {cell_path('canvas', cidx(N - 1 - x, y))} to {cell_path('undo1', cidx(x, y))}"
        for y in range(N)
        for x in range(N // 2)
    ]
    sentences.append(law("MirrorSym", btn_hit(sym_rect), btn_latch() + checkpoint() + sym_writes + [sync_event]))

    fliph_writes = [
        f"set {cell_path('canvas', cidx(x, y))} to {cell_path('undo1', cidx(N - 1 - x, y))}"
        for y in range(N)
        for x in range(N)
    ]
    sentences.append(law("FlipH", btn_hit(fliph_rect), btn_latch() + checkpoint() + fliph_writes + [sync_event]))

    flipv_writes = [
        f"set {cell_path('canvas', cidx(x, y))} to {cell_path('undo1', cidx(x, N - 1 - y))}"
        for y in range(N)
        for x in range(N)
    ]
    sentences.append(law("FlipV", btn_hit(flipv_rect), btn_latch() + checkpoint() + flipv_writes + [sync_event]))

    rot_writes = [
        f"set {cell_path('canvas', cidx(N - 1 - y, x))} to {cell_path('undo1', cidx(x, y))}"
        for y in range(N)
        for x in range(N)
    ]
    sentences.append(law("Rotate90", btn_hit(rot_rect), btn_latch() + checkpoint() + rot_writes + [sync_event]))

    # 3-step Undo / Redo / Clear / PNG / Close.
    sentences.append(
        law(
            "Undo",
            btn_hit(undo_rect) + f" and {ROOT}.canUndo1 is true",
            btn_latch()
            + [
                f"set {ROOT}.redo3 to {ROOT}.redo2",
                f"set {ROOT}.redo2 to {ROOT}.redo1",
                f"set {ROOT}.redo1 to {ROOT}.canvas",
                f"set {ROOT}.canRedo3 to {ROOT}.canRedo2",
                f"set {ROOT}.canRedo2 to {ROOT}.canRedo1",
                f"set {ROOT}.canRedo1 to true",
                f"set {ROOT}.canvas to {ROOT}.undo1",
                f"set {ROOT}.undo1 to {ROOT}.undo2",
                f"set {ROOT}.undo2 to {ROOT}.undo3",
                f"set {ROOT}.canUndo1 to {ROOT}.canUndo2",
                f"set {ROOT}.canUndo2 to {ROOT}.canUndo3",
                f"set {ROOT}.canUndo3 to false",
                sync_event,
            ],
        )
    )
    sentences.append(
        law(
            "Redo",
            btn_hit(redo_rect) + f" and {ROOT}.canRedo1 is true",
            btn_latch()
            + [
                f"set {ROOT}.undo3 to {ROOT}.undo2",
                f"set {ROOT}.undo2 to {ROOT}.undo1",
                f"set {ROOT}.undo1 to {ROOT}.canvas",
                f"set {ROOT}.canUndo3 to {ROOT}.canUndo2",
                f"set {ROOT}.canUndo2 to {ROOT}.canUndo1",
                f"set {ROOT}.canUndo1 to true",
                f"set {ROOT}.canvas to {ROOT}.redo1",
                f"set {ROOT}.redo1 to {ROOT}.redo2",
                f"set {ROOT}.redo2 to {ROOT}.redo3",
                f"set {ROOT}.canRedo1 to {ROOT}.canRedo2",
                f"set {ROOT}.canRedo2 to {ROOT}.canRedo3",
                f"set {ROOT}.canRedo3 to false",
                sync_event,
            ],
        )
    )
    sentences.append(
        law(
            "Clear",
            btn_hit(clear_rect),
            btn_latch() + checkpoint() + [f"set {ROOT}.canvas to {ROOT}.blank", sync_event],
        )
    )
    sentences.append(
        law(
            "PNG",
            btn_hit(png_rect),
            btn_latch()
            + [f"set {RECORDER}.recordCursor to false", f"set {RECORDER}.snapshot to true"],
        )
    )
    sentences.append(
        law(
            "Close",
            btn_hit(close_rect),
            btn_latch()
            + [
                f"set {ROOT}.enabled to false",
                f"remove property {SCREEN}.output.color",
                f"remove property {SCREEN}.output.colorPath",
            ],
        )
    )

    # Pixel paint (drag-friendly in PEN mode) & Eyedropper sample (click in PICK mode).
    for y in range(N):
        for x in range(N):
            idx = cidx(x, y)
            rect = cell_rects[y * N + x]
            sentences.append(
                law(
                    f"Paint {x} {y}",
                    live_hit(rect) + f' and {ROOT}.tool == "PEN"',
                    checkpoint() + [set_piece_ink(idx, "brush"), sync_event],
                )
            )
            sentences.append(
                law(
                    f"Pick {x} {y}",
                    btn_hit(rect) + f' and {ROOT}.tool == "PICK"',
                    btn_latch()
                    + [
                        f"set {ROOT}.brush.mathNode to {cell_path('canvas', idx)}",
                        f"set {ROOT}.activeInk to -2",
                        f'set {ROOT}.tool to "PEN"',
                        sync_event,
                    ],
                )
            )

    metadata = {
        "total_laws": len(sentences),
        "total_pieces": len(pieces),
        "first_cell_idx": first_cell_idx,
        "preview_idx": preview_idx,
        "grid_bg_idx": grid_bg_idx,
    }
    return "; ".join(sentences) + "\n", metadata


if __name__ == "__main__":
    text, meta = program()
    target = Path(__file__).resolve().parents[1] / "examples/law_line_canvas_editor_v2.txt"
    target.write_text(text)
    print(
        f"Authored Atelier v2 ({N}x{N}): {len(text.encode()):,} bytes, "
        f"{meta['total_laws']} cooperating Laws, {meta['total_pieces']} VectorField pieces "
        f"(first cell piece {meta['first_cell_idx']}). No saves modified."
    )
