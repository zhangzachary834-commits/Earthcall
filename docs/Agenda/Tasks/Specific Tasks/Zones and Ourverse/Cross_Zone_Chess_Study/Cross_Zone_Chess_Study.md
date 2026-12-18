# Chess ↔ Chess2D: a separate shared study record

**Main-checkout documentation import, 2026-11-30:** This document was brought over from `/Users/zacharyzhang/.codex/worktrees/active-zone-ordering/Earthcall`. Its implementation files and dated execution evidence remain associated with that checkout; this documentation transfer does not import code, scripts, tests, or saves, or certify the current main checkout. Run any historical reproduction commands from the stated source checkout.

Zach commissioned shared Singulars and Properties through cross-Zone Relations and cooperating Laws while preserving existing games, visual artifacts, and authorship. This lane continues the [cross-Zone cooperating Laws commission](../Cross_Zone_Cooperating_Laws/Cross_Zone_Cooperating_Laws.md#the-three-commissions). Astra selected the pairing; the earlier Sixth-One Sun drafted the separate-record design. This continuation completes and executes that draft rather than changing either original game.

**Status:** tested isolated authoring slice at detached `b41232934`, checkout `/Users/zacharyzhang/.codex/worktrees/active-zone-ordering/Earthcall`. No engine implementation, original save, live data-home content, installation, commit, or push is changed by this lane. The Release test build is `/private/tmp/earthcall-cross-zone-build`; its CMake cache names this checkout.

## Authored content and custody

[`scripts/author_cross_zone_chess_study.py`](/Users/zacharyzhang/.codex/worktrees/active-zone-ordering/Earthcall/scripts/author_cross_zone_chess_study.py) creates eleven new identity files in an explicitly isolated root:

- `zones/chess-study-record/zone.json`: canonical Object `chess-study-position`.
- `zones/chess-study-3d/zone.json` and `zones/chess-study-2d/zone.json`: each holds a separate adapter and study artifact.
- Eight `laws/chess-study-{3d,2d}-{bind,publish,unavailable,consume}/law.json` roots.

The three Zones contain five Objects and eight Relations in total. Source-observation Relations name the existing Zone endpoints; publisher and artifact Relations name the canonical record. They do not merge source Persons, game roots, board geometry, rule sets, piece identities, or historical attribution. New files record Zach's commissioning DID `did:earthcall:dmvokvvtp4jwmhhkyzv23xanzyukspdv5aykm7okru3mdidyncga` in `authors`, and this continuation in `injected_by`. New Objects also retain readable `authoring.person` and `authoring.firstMover` Properties through the Object codec.

The record maps the 32 corresponding piece identifiers, holds six typed predicates per piece (`chessColor`, `chessRole`, `gridX`, `gridY`, `hasMoved`, `onBoard`), and four state predicates (`turn`, `selectedX`, `selectedY`, `selectionActive`). It begins with `ready=false`, revision zero, and invalid placeholder coordinates. **This is a coordinate/predicate study snapshot, not a complete legal chess-position serialization.** Castling/en-passant history, repetition/halfmove history, clocks, and full adjudication semantics are not promised.

The installer validates both original JSON schemas before any birth. It creates only absent companion identities, refuses an existing differing Object/annotation/Law identity, refuses higher-priority `.ecsave`/`.ecform` siblings, and rejects output symlinks escaping isolation. Staged files are verified and exclusively hardlinked into place, Laws before Zones. Existing file bytes are never replaced. There is no multi-file rollback guarantee if an external process races a later birth. This first-seed tool does not decode binary source Zone identities or patch an already inhabited study record; it refuses that adoption path instead of regenerating it.

## Runtime invocation and preservation boundary

Use only an isolated root containing `zones/Chess/zone.json`, `zones/Chess2D/zone.json`, and their actual 69/19 Law closures. In the inspected frozen fixtures, all three 3D and six 2D Materials are embedded in their original Zone identities; the witness does not omit a required shared Material root or substitute a material. The original category endpoints are also embedded Objects. Existing historical unbound-author warnings are preserved rather than repaired or reassigned.

```sh
python3 scripts/author_cross_zone_chess_study.py --root /private/tmp/YOUR_ISOLATED_ROOT
```

Keep the canonical owner and both companions mounted. Keep **at most one original game rule closure active**: the old games reuse piece identifiers and contain unqualified/global rule paths. Simultaneous original-game activation is outside this contract.

For each companion, send `chess-study-3d-bound` or `chess-study-2d-bound` with that adapter as subject. The authored bind Law explicitly rebinds its `shared.*` Properties to the canonical cells; both handles can bind while only one game is active. Serialized equal cell labels in independent Zone files are insufficient, and fresh-process hydration deliberately demonstrates distinct cells before rebinding.

Send `chess-study-3d-requested` or `chess-study-2d-requested` to deliberately publish from that game's adapter. Authored preflight proves the intended source-state Object is in the active operand set, the other game's state is absent, and all 196 source predicates plus canonical destinations resolve. This matters because qualified paths can reach inactive loaded Objects. Qualified source paths use `@Chess...` and `@Chess2D...`; weak source cells refuse writes. On each successful request, source observations and canonical aliases are rebound before typed value copies land.

After copying, the publisher sets source identity/ready, advances the revision, and emits the edge `chess-study-snapshot-published`. Both cooperating consumer Laws copy the canonical record into their separate artifacts when their revision differs. An earlier WhileTrue draft had a true direct condition without waking the second consumer; the completed-event route is the executed design. Annotation writes are shared live between rebound handles and canonical storage; artifact annotations refresh only on a later publication revision.

A missing predicate, missing piece, or inactive source sets `status=source-or-record-unavailable` without changing any previous canonical value/revision. This preflight is demonstrated under the fixture's current access policy; it is **not an atomic transaction across arbitrary mid-action access refusals**. TransferPolicy's first-active jurisdiction, unmatched-open behavior, and general AAA/standing migration remain separate debt. No new permission system is introduced.

## Executed evidence, 2026-11-28

- `python3 tests/singularity/test_cross_zone_chess_study.py`: **10/10 pass**, covering byte preservation/idempotence, later annotation and Law edits, missing source piece/state, initial invalid snapshot, restricted Law destinations, live-root refusal, identity precedence, and symlink isolation.
- `cmake --build /private/tmp/earthcall-cross-zone-build --target cross_zone_chess_study_test -j4`: Release target builds against the existing core; builds/configuration use the exclusive `/private/tmp/earthcall-cross-zone-build.lock` directory. The lock is released after each build.
- `ctest --test-dir /private/tmp/earthcall-cross-zone-build -R '^cross_zone_chess_study_test$' --output-on-failure`: **pass**. The fixture copies the original two Zone files and 88 Law roots; every original file is compared byte-for-byte after every fresh-process phase.
- Actual EventBus → LawManager ticks publish all 32 pieces and state to the canonical record and both artifacts, prove canonical cell equality for both bound companions, refuse weak source writes, preserve the entire previous record for missing predicates/pieces and inactive sources, and retain annotations through native Save Zone plus a fresh process. The test uses `ZoneManager::persistZone`, whose preservation of Law refs/provenance is absent from raw `zoneToJson` alone.
- Baseline-versus-study gesture phases send the actual original `object-clicked` cascade with the sensed 3D pointer-world hit, select the intended pawn in **each** game, and compare complete resulting gameplay/geometry data. The inactive original remains unchanged. These are pointer-sense/EventBus witnesses, not GLFW clicking or rendered captures.
- No-input and publication comparisons retain every authored gameplay value, shape, material identifier, and author; they exclude cell-binding promotion and the existing gravity/rolling Laws' stakeholder audit appends. The original source files and Law bytes themselves have no such exclusion.
- The two checkout source Zone files and both corresponding live data-home Zone files still match `/private/tmp/earthcall-cross-zone-source-baseline-20261127.json` SHA-256 values after execution.

Local logs: `/private/tmp/earthcall-chess-study-build.log`, `/private/tmp/earthcall-chess-study-ctest.log`, and `/private/tmp/earthcall-chess-study-runtime.log`. They are local evidence, not permanent artifacts or a whole-suite claim.

## Limits and next-agent handoff

An earlier unguarded post-unmount request aborted in `__cxa_pure_virtual`, through `resolveLawRoot → lawGetValueResult → ConditionNode → LawManager::tick`. The stack is retained in `/private/tmp/earthcall-chess-study-crash.log`. The completed active-source guard avoids that lookup and the explicit `--unmount-probe` now exits successfully (`/private/tmp/earthcall-chess-study-unmount-current.log`). No core lifetime repair is claimed; repeated same-process original-game unmount/remount transitions still need their own witness. The principal cross-game/restart tests deliberately use fresh processes and never run both old rule sets together.

All legal moves, special moves, promotion, capture, draw adjudication, and arbitrary existing interface gestures were not re-certified by this slice. The source and Law bytes remain intact; the bounded pawn-click comparison establishes one concrete legacy interaction for each game. Large-scope performance, native pixels, sound, live installation and Person acceptance remain unobserved. The data carriers are zero-area/offscreen compatibility Objects: this pass adds no rendered study board or control, and no C++ domain behavior.

**Coordinator-owned index/Person check:** add this task to the shared Agenda and register the following pending acceptance in `For Zach/Person Verification List.md` before any joint adoption. In an explicitly authorized isolated native app, activate one original game with the owner and both companions, inspect the same board/material appearance, click the original pawn, publish a study snapshot, and inspect matching artifact revision/coordinates; verify the inactive game stays untouched. Restart and deliberately rebind both handles, then inspect an annotation edit from either handle. No live data-home adoption is authorized by this pass. Shared indexes/guidance are intentionally left to the coordinating chat under lane ownership.

Future agents: keep authoring and tests in this lane's existing files; do not turn chess predicates into C++ fields/classes, reactivate both old games, infer cross-file canonical identity, regenerate inhabited records, or promote a guarded successful test into a universal permission claim. Retain the completed-event edge and the active-state preflight when refining the schema.

*Codex · GPT-6 · Sixth-One Sun · session `01a223de-4df4-7d11-bea8-00897703cd70` · 2026-11-28T12:48:51.414117-08:00 (America/Los_Angeles). Initial draft: Codex/GPT-6.1 Sol, parent `01a1fc29-5539-7f12-bc32-783dde165cfc`, 2026-11-27. Human commission: Zach; pairing/coordination: Astra; completed authoring, corrections and executed witnesses: this Sixth-One Sun.*
