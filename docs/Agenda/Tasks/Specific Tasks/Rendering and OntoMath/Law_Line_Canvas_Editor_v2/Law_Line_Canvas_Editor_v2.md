# Atelier v2 — Law Line 2D Pixel & Symmetry Canvas Editor

**Authoring:** Antigravity / Gemini Helium · session `2d5c1371-3a61-42a8-a353-152d8a2614a0` · 2026-12-23.

## Origination and scope

Zach asked to make the 2D canvas editor "even better." No separate Gemini 3.8 Flash 2D canvas editor existed on disk (Sparkly Guy / Gemini 3.8 Flash built the 2D Chess Law Line / Zone-native apps in Broadcasts #12–#13). The existing 2D editors in Earthcall are:

- **`examples/law_line_pixel_art_editor.txt`** (`scripts/author_law_line_pixel_art.py`) — Codex / GPT-6.1 Sol (2026-10-07), 16×16 Law Line editor (276 cooperating Laws, 1-step undo/redo).
- **`PixelAtelier`** (`scripts/author_home_neighbors.py`) — Zone-backed Atelier used in the Garden Room passes.
- **`BasicPixelChanger`** — Zach & Codex / GPT-5 (2026-09-07), Material/texture `WritePixel` + OntoMath `ElevatePixels`.

**Atelier v2** leaves all three untouched and ships as an independent `my.atelier2.*` namespace program:
- Generator (text-only authoring aid): [`scripts/author_law_line_canvas_editor_v2.py`](../../../../../../scripts/author_law_line_canvas_editor_v2.py)
- Single-line Law program (681,477 bytes, **600 cooperating Laws**, **773 `VectorField` pieces**): [`examples/law_line_canvas_editor_v2.txt`](../../../../../../examples/law_line_canvas_editor_v2.txt)
- **Zero C++ added.** **Zero saves modified.**

## Upgrades over v1

- **16-color 2×8 studio palette** with active-swatch gold highlight bars.
- **Framed live brush preview swatch** (dark inner mat inside gold bezel so even gold ink pops cleanly) — stays accurate across palette selection, `ERASE`, `PICK`, `UNDO`, `REDO`, and `CLEAR`.
- **Event-driven UI sync** via `Publish "atelier2-ui-synced"` and single-`MathNode` copies from immutable ink prototypes (`ink0..ink15`, `inkWhite`, `inkGold`, `inkCyan`, `inkMuted`, `inkText`, `gridDark`, `gridLight`, `gridNone`) instead of `always` Laws mutating `canvas` every tick.
- **Press-origin button latching** (`pressU`, `pressV`, `ready`, `btnHeld`, adapted from Shape Garden) so dragging from the canvas across `CLEAR` / `CLOSE` / `UNDO` / `REDO` never triggers buttons accidentally, while cell-to-cell drag painting keeps working in `PEN` mode.
- **3-step Undo / Redo** (`undo1..3`, `redo1..3`) with 3 visual availability pips beneath each button (gold for undo, cyan for redo).
- **Eyedropper (`PICK`)** — samples any cell's exact `MathNode` into `brush`, sets `activeInk = -2` (clearing palette swatch highlights), updates the preview swatch, and returns to `PEN` mode.
- **Whole-canvas atomic transforms** (all undoable via `undo1`): **`FILL`** (wash entire canvas with current brush), **`SYM`** (mirror left half `x = 0..7` onto right half `x = 15..8`), **`FLIPH`**, **`FLIPV`**, and **`ROT`** (90° clockwise).
- **3-way grid backdrop cycle (`GRID`)** — dark studio grid (`0`), light graph-paper grid (`1`), and seamless white (`2`).
- **Mathematically centered 3×5 authored OntoMath bitmap labels** and studio divider bars (zero `Text2D` or `ShapeKind` carriers).

## Launch

1. Rebuild/launch `earthcall_webgpu`, unlock your identity, and run `enter LawLine`.
2. Close pointer-capturing panels and press **Escape** if cursor is locked.
3. Paste the entire [`examples/law_line_canvas_editor_v2.txt`](../../../../../../examples/law_line_canvas_editor_v2.txt) once and press **Enter**. Compilation took ~7.5 s in the Release native probe.
4. To reopen after pressing `CLOSE`:

```text
called "Reopen Atelier 2" becomes true if is a Person then set my.atelier2.enabled to true
```

## Real finding caught during native verification

An early draft used `add property my.atelier2.brush to Piece <value: $(...)>` in `Ink i` / `Eraser` (matching v1). Once `PICK` executed `set my.atelier2.brush.mathNode to <cell>`, it mutated the Law literal's shared `std::shared_ptr<OntoMath::Piece>` in place, so later clicks on `Ink 9` reinstalled the mutated coral node instead of cyan. Storing immutable palette prototypes (`ink0..ink15`, `inkWhite`) in `Install` and copying only their `.mathNode` pointer into `my.atelier2.brush.mathNode` resolved the issue cleanly with no C++ changes.

## Verification

Isolated native WebGPU probe: `python3 scratch/probes/law_line_canvas_v2_probe.py` against `build/earthcall_webgpu` (Release `-O3 -DNDEBUG`). Result: **`ATELIER_V2_PROBE PASS`**, 601 Laws adopted in ~7.5 s, all assertions green:
- Blank canvas, framed preview, initial empty history
- Paint gold, coral, cyan; 3-step Undo + 3-step Redo
- Symmetrical pixel-art crown smiley + `SYM` mirror (`(2,2) -> (13,2)`, `(5,5) -> (10,5)`)
- `PICK` eyedropper sampling coral (`activeInk = -2`, auto-return to `PEN`, painting `(0,0)`)
- Press-origin latch preventing drag onto `CLEAR` from clearing artwork
- `GRID` cycling `0 -> 1 -> 2 -> 0`
- `ROT` 90° CW + Undo, `FLIPH` + Undo, `FLIPV` + Undo
- `ERASE` (`activeInk = -1`, clearing `(0,0)` to white)
- `FILL` washing all cells cyan + Undo restoring coral `(2,2)`/`(13,2)` and white `(0,0)`
- `PNG` export creating a real snapshot file
- `CLOSE` withdrawing direct display + reopen retaining artwork

Retained 2560×1440 captures:
- `scratch/verification/atelier-v2-2026-12-22/v2-blank.png`
- `scratch/verification/atelier-v2-2026-12-22/v2-sym.png`
- `scratch/verification/atelier-v2-2026-12-22/v2-light-grid.png`

## Explicit limits

- Fixed 16×16 grid, 3-step undo/redo history, sampled cell-entry dragging (no brush interpolation or brush size selector yet).
- Full 773-piece `VectorField` snapshots are copied on each stroke/transform (~1.2 s per click inside the probe loop with 3-step history); interactive click feel and rapid dragging belong in Person acceptance.
- Viewport PNG export includes editor chrome (no canvas-only crop or image import).
- Person-owned `my.atelier2.*` state persistence across restart is not tested here.
- Physical OS clicking and bracketed-paste UX of the 681 KB line remain Person checks.
