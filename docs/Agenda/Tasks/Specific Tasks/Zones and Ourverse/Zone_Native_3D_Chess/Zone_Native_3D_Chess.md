# Zone-Native 3D Chess (5×5×5 Raumschach)

**Author / First Mover:** Antigravity / Gemini Helium · session `e1346ea7-7d86-4945-8831-01e3e33dd09a` · `2026-12-21`  
**Commissioned by:** Zach (*"MAKE 3D CHESS!!!!!! (like chess with actual 3d rules not just 2d chess happening in 3d space)"*)

## What was authored (zero C++ added)
- Generator: `scripts/author_chess3d.py` (single script, deterministic, atomic writes)
- Zone: `saves/zones/Chess3D/zone.json` — `176` objects, `8` materials, `20` Law roots, `171` `formationRelations`, `2` extra-spatial `lexemes`
- Laws: `saves/laws/law-chess3d-*/law.json` (`20` discrete Zone-scoped roots)
- Native test: `tests/law/chess3d_zone_native_test.cpp` (`ctest -R '^chess3d_zone_native_test$'`)

## True 3D rules (Ferdinand Maack's 5×5×5 Raumschach, 1907)
- **Board:** 5 files (`x = 0..4`, `a..e`) × 5 ranks (`y = 0..4`, `1..5`) × 5 stacked translucent glass levels (`z = 0..4`, `BASE_Y = 0.65 m`, `LEVEL_STEP = 2.00 m`).
- **Rook (role 1):** 6 face-orthogonal rays along X, Y, or Z; path-blocked via first-order `ForAny`.
- **Bishop (role 2):** 12 plane-diagonal rays in XY, XZ, or YZ; path-blocked.
- **Unicorn (role 3):** 8 true 3D space-diagonal rays (`|dx| == |dy| == |dz| > 0`); path-blocked. Highlighted in pearl-gold (White) and royal amethyst (Black).
- **Queen (role 4):** all 26 3D rays (Rook + Bishop + Unicorn); path-blocked.
- **Knight (role 5):** 24 true 3D leaps (`dx² + dy² + dz² == 5`, exact iff for permutations of `{2, 1, 0}`); leaps over blockers.
- **King (role 6):** all 26 adjacent 3D cells (`steps == 1`).
- **Pawn (role 0):** quiet steps along `+Y` or `+Z` (White) / `-Y` or `-Z` (Black) into empty cells; diagonal captures across XY, XZ, or YZ forward planes onto enemies; auto-promotes to Queen at far corner `(y=4, z=4)` / `(y=0, z=0)`.
- **Interaction & win state:** `object-clicked` → `board-clicked` → `piece-moved` → `piece-captured`; selected pieces lift `+0.35 m`, self-deselect uses `justDeselected` guard so a second click cleanly lowers the piece, friendly clicks switch selection, captures park visibly on side gallery racks (`x = ±4.8 m, y >= 0.85 m`), King capture sets `gameOver = true` and `winner`.

## Hygiene (Refusals 1–7)
- **Zero** new C++ classes, structs, enums, or methods.
- **Zero** `ShapeKind::Cube` beings (cells use `RoundedBox = 9`; pieces use `Sphere = 2`, `Cylinder = 3`, `Ovoid = 6`, `Cone = 4`, `Torus = 8`, `Ellipsoid = 5`, `Paraboloid = 7`).
- **Zero** negative-Y buried objects.
- **Zero** forged `"Player"` authorship and **zero** fake `"Zach"` Plush `Object` (First Mover being is `GeminiHelium`, `owner: "Zach"`).
- **Zero** `WhileTrue` per-frame position servo spam.

## Verification
- `python3 scripts/author_chess3d.py` → wrote `saves/zones/Chess3D/zone.json` and 20 Law roots.
- `ctest --test-dir build -R '^chess3d_zone_native_test$' --output-on-failure --verbose` → **`68 / 68 checks passed`** in `0.12 sec` (in an isolated temp `SaveRoot`).

## Honest remainders (not yet implemented / requires Person verification)
- **Live visuals & clickability:** `Chess3D` is not yet verified in a live WebGPU window (translucent glass opacity, lighting, pillar framing, and clicking through upper tiers to hit lower-level cells/pieces). `SaveSystem::seedMissingCheckoutIdentities` seeds new checkout zones into `~/Library/Application Support/Earthcall/` on app boot.
- **Chess rules not yet modeled:** check/checkmate prevention (game ends on King capture instead of forbidding moves into check), en passant, castling, threefold repetition / stalemate detection, and visual swap of promoted pawn's 3D `ShapeKind` (role flips to `4` / Queen in data).
