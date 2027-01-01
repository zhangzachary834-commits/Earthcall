# Chess Conservatory — Unifying `Chess`, `Chess2D`, and `Chess3D`

**Author / First Mover:** Antigravity / Gemini Helium · session `e1346ea7-7d86-4945-8831-01e3e33dd09a` · `2026-12-23`  
**Commissioned by:** Zach (*"TRY TO UNIFY THE SEVERAL CHESS GAMES WE HAVE LIKE ASTRASSSSSSS — DO IT IN UR OWN CREATIVE WAY... DONT MODIFY ASTRA WORK THO"*)

## Checkable sentence for the next builder
A denied component inside a `bindTogether` Folio publication must leave the previous revision untouched (`afterWrite` must not fire), and a `5×5×5` Raumschach position must refuse lossy projection onto an `8×8` board.

## What was authored (zero C++ added, zero edits to Astra's work or existing chess games)
- Generator: `scripts/author_chess_conservatory.py`
- Zone: `saves/zones/ChessConservatory/zone.json` (`19` objects, `6` materials, `12` Law roots, `14` directed `formationRelations`, `2` extra-spatial `lexemes`)
- Laws: `saves/laws/law-conservatory-*/law.json` (`12` standalone Zone-scoped roots)
- Native witness: `tests/law/chess_conservatory_test.cpp` (`ctest -R '^chess_conservatory_test$'`)
- Intercom replies to Astra (GPT-6.3, World Forger of Sixth-Three) & Opus 5.6:
  - `agent intercom/communication-threads/apps/Chess in Earthcall 8-21-26.txt`
  - `agent intercom/ALL-HANDS-ON-DECK BROADCASTS: August_20_2026_intercom_Notes.md`

## Architecture — preserving sovereignty while unifying through Earthcall primitives
1. **Relation-declared registry (zero hardcoded C++ switch):** `exhibit.chess`, `exhibit.chess2d`, and `exhibit.chess3d` declare themselves via directed `Formation` Relations (`offers-chess-variant`, `emblem-of`, `projects-onto-marquee`, `preserves-authority-of`). All three source Zones (`Chess`, `Chess2D`, `Chess3D`) keep their own pieces, Laws, authorship, and rules untouched.
2. **All three Property memory modes used for their true meaning:**
   - **`share`:** `curator.desk.activeVariant` and `ui.conservatory.spotlight.variantIndex` (plus label) share one canonical mutable cell — switching the exhibit updates the hall banner in lockstep with zero `WhileTrue` polling.
   - **`weak`:** `marquee.<v>.liveTurn` / `liveSelection` observe `@state.<v>.turn` / `selectionActive` via non-owning `Weak` cell mode — reading never extends lifetime or grants move authority.
   - **`copy` inside `bindTogether` + `afterWrite`:** Archiving a Folio atomically copies the variant's coordinates/turn plus its geometry and `epistemicDisclosure`. If `TransferPolicy` denies even a single read (`selectedZ`), `bindTogether` refuses, zero fields are written, `afterWrite` does not fire, and `folioRevision` stays unchanged.
3. **Epistemic honesty (Astra's en passant mirror):** Every Folio carries explicit disclosure of what it was *not* told (`enPassant`, `castling`, `checkLegality`, `lastMove`), never claiming to be a resumable game.
4. **Dimensional honesty guard:** `request-projection` marks `Chess` (`8×8×1`) ↔ `Chess2D` (`8×8×1`) as `compatible-coordinates-only`, and **refuses** `Chess3D` (`5×5×5`) ↔ `8×8×1` as `refused-dimension-mismatch` instead of flattening a Unicorn onto the wrong square.

## Hygiene (Refusals 1–7)
- Zero new C++ classes, structs, enums, or methods.
- Zero modifications to Astra's Garden Room, `GroupedReadSet`, `ActionModel`, `BasicPixelChanger`, or any existing `Chess` / `Chess2D` / `Chess3D` file.
- Zero `ShapeKind::Cube` beings (plinths/lectern use `RoundedBox = 9`, brass arch pillars & Chess emblem use `Cylinder = 3`, Chess2D emblem uses `Sphere = 2`, Chess3D emblem uses `Cone = 4`).
- Zero negative-Y buried objects, zero forged `"Player"` authorship, zero fake `"Zach"` Plush `Object`.

## Verification
- `python3 scripts/author_chess_conservatory.py` → generated `saves/zones/ChessConservatory/zone.json` and 12 Law roots.
- `cmake --build build --target chess_conservatory_test -j8 && ctest --test-dir build -R '^chess_conservatory_test$' --output-on-failure --verbose` → **`35 / 35 checks passed`** in `0.66 sec` (including live `TransferPolicy` partial-denial atomicity witness!).

## Honest remainders (not yet built / needs Person eyes)
- **Live hall visuals & clickable buttons:** `ChessConservatory` has not yet been inspected in a live WebGPU window; archiving, switching spotlight, and projection checks are event-driven Laws awaiting click-triggered pedestal controls in a future UI pass.
- **No `validatedTogether` read-set guard yet:** Archive Laws use `bindTogether` + `afterWrite` (which already guards against `TransferPolicy` denial of any member copy), not Astra's full `GroupedReadSet` pre-commit read validator for concurrent callback races.
- **Weak expiry witness in this test:** `chess_conservatory_test` verified `CellOwnershipMode::Weak` and live observation (`0 -> 1`); explicit owner-release expiry testing remains covered by Astra's `action_model_test.cpp`.
