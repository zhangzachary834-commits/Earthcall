# Cross-Zone Craft Commons: Sky-Island Sanctuary ↔ Tetra-Craft

**Main-checkout documentation import, 2026-11-30:** This document was brought over from `/Users/zacharyzhang/.codex/worktrees/active-zone-ordering/Earthcall`. Its implementation files and dated execution evidence remain associated with that checkout; this documentation transfer does not import code, scripts, tests, or saves, or certify the current main checkout. Run any historical reproduction commands from the stated source checkout.

**Status, 2026-11-28:** isolated additive authoring slice tested; runtime blocked by the checkout's Formation lifetime defect. No deployment, live save edit, native appearance verdict, or completed sharing/restart claim.

This continues Zach's [Cross-Zone cooperating Laws commission](../Cross_Zone_Cooperating_Laws/Cross_Zone_Cooperating_Laws.md#the-three-commissions). Zach asked for shared Singulars and Properties, real cross-Zone Relations, and cooperating Laws while retaining existing functions, visuals, artifacts, and authorship. Astra proposed the pairing; Sixth-One Sun refined the single recipe source, weak observation, and deliberate prototype generation. Those design extensions serve Zach's commission; they are not preexisting Person-authored scene content.

## Authored contract

The installer adds one `craft-commons-recipe` Lexeme to **Tetra-Craft**. Sky's source file contains a Relation to that Lexeme, rather than a second serialized recipe. The recipe offers the existing `tetra.proto.crystal` and `sky.sanctuary.heart_crystal` through Relations. Each Zone has its own participation Relation.

| Authored state/event | Meaning and consumers |
|---|---|
| Recipe `recipeChoice` | Canonical integer, initially 0; Person or bound Zone aliases may write; four generation Laws read it. |
| Zone `craftCommons.recipeChoice` | Authored binding Laws request `share` from `@Tetra-Craft.craft-commons-recipe.recipeChoice`. Matching JSON cell IDs alone never establish sharing. |
| Recipe `recipeLabel` | Editable source label; Zone `craftCommons.recipeLabel` requests `weak` observation and must refuse writes through that observation. |
| Zone `craftCommons.bound` | Binding Law writes true after its two binding actions; generation Laws require it. This is an authored workflow latch, not an authority proof. |
| `craft-commons-binding-requested` | Explicit event with an exact participating Zone subject; its binding Law establishes the requested aliases. |
| `craft-commons-generation-requested` | Explicit event with the exact destination Zone subject; the matching choice Law requests one prototype Create at `(0, 8, 3)`. |

Six ordinary authored Laws implement this design: `craft-commons-bind-{sky,tetra}` and `craft-commons-generate-{sky,tetra}-{0,1}`. They use existing actions, conditions, and Property binding semantics. No domain class, enum, runtime recipe driver, interface, or per-frame generation loop was added. A plain click is never a generation invocation. A Person-facing invocation surface is still pending; the C++ witness publishes the explicit events through the production EventBus.

The generated Objects would carry `craftCommons.generated` and `craftCommons.recipeIndex`. Their precise runtime kind, material, provenance, destination, and interaction behavior still require the blocked Create witness to execute successfully. The script does not pre-create those artifacts.

## Isolated installation and preservation

Owned files:

- `scripts/author_cross_zone_craft_commons.py`
- `tests/singularity/test_cross_zone_craft_commons.py`
- `tests/zones/cross_zone_craft_commons_test.cpp`
- This task document.

From this checkout, an explicit disposable fixture can be authored with:

```sh
python3 scripts/author_cross_zone_craft_commons.py \
  --root /private/tmp/earthcall-craft-review \
  --fixture-from saves
```

Do not run that example over a previously valuable directory. There is no default destination. The CLI and installer refuse this checkout's `saves/` and the standard installed data home, including descendants. The first-copy helper copies the two existing Zone documents and their existing Law/Material dependencies; Material store directories omit the `material.` identifier prefix. Installation adds six Law roots and patches the two Zone documents; it retains old arrays as prefixes, old Properties and unknown payloads unchanged, and all dependency bytes. It checks for concurrent changes, stages beside each destination, writes backups outside root discovery, and replaces dependencies before Zone files. Each file replacement is atomic; the eight-file installation is not a transaction.

Backups live at `<root-parent>/.<root-name>-craft-commons-backups/<old-sha256>/<relative-path>`. The result prints that directory and the changed paths' identities. Rerunning is byte-idempotent and preserves Person edits to recognized installed Laws. Unrecognized reserved Property names, a recipe identity colliding with an Object or Lexeme, and unrecognized owned Law identities refuse before authoritative writes. Reinstallation after an engine Save Zone remains unverified; a duplicate recipe serialized into Sky is deliberately refused until canonical custody/rebinding is proved.

New recorded commissioning author: `did:earthcall:dmvokvvtp4jwmhhkyzv23xanzyukspdv5aykm7okru3mdidyncga`, read from Zach's existing Confluence Court fixture. New Laws record the injector `Codex / GPT-6.1 Sol / Sixth-One Sun / craft_commons`, parent commissioning session `01a1fc29-5539-7f12-bc32-783dde165cfc`, and their original authoring timestamp. The recipe carries `authoring.person` and `authoring.firstMover` Properties plus an `authored-by` Relation. Existing scene attribution is untouched.

## Executed evidence

Checkout baseline: `b41232934`, `/Users/zacharyzhang/.codex/worktrees/active-zone-ordering/Earthcall`; independent work in that checkout was preserved.

1. `PYTHONDONTWRITEBYTECODE=1 python3 tests/singularity/test_cross_zone_craft_commons.py`: **7/7 pass**, November 28. Covers every original payload/dependency, backup bytes, idempotence and Person Law edits, unknown state, explicit event/Zone/prototype authoring, protected roots, collision refusal without file changes, and single-file recipe/provenance authoring. These are Python preservation/schema checks, not engine loader round-trips.
2. Incremental Release build of `cross_zone_craft_commons_test` under `/private/tmp/earthcall-cross-zone-build`: **passes**, assertions enabled through `-UNDEBUG`. Cache names this checkout. No new core build/configuration was introduced. An empty orphaned lock was recovered only after checking that no compiler/build/test process existed; the exclusive lock was held for the build and released afterward.
3. `ctest --test-dir /private/tmp/earthcall-cross-zone-build -R '^cross_zone_craft_commons_test$' --output-on-failure`: **SEGFAULT**, 1.08 seconds, before sharing assertions. Current log: `/private/tmp/earthcall-craft-runtime-20261128.log`; build log: `/private/tmp/earthcall-craft-rebuild-20261128.log`.
4. LLDB on the rebuilt binary confirms `EXC_BAD_ACCESS`, address `0x18`, in `Formation::findMemberByIdentifierAt`. The caller sequence is `addRelation → retryPendingRelations → Zone::syncFormationMembers → applyFormationRelations → ZoneManager::switchTo → sharing`. Current stack: `/private/tmp/earthcall-craft-lldb-20261128.log`. This matches the prior handoff's crash, rather than assuming the older binary represented the latest test source.
5. Both checkout Zone JSON files and both matching live data-home Zone JSON files still match all **4/4** original hashes recorded in `/private/tmp/earthcall-cross-zone-source-baseline-20261127.json`. This is byte preservation of those four files, not native pixel or whole-data-home certification.

## Located substrate repair and next boundary

The exact historical failure and repair were located in repository history. `MaterialManager::add` replaces a same-identity Material. `ZoneManager::switchTo` loads shared Material roots before rehydrating Formation Relations. This checkout's `Singular::~Singular` has no direct Formation/Relation lifetime cleanup; Formation retains borrowed members. The observed dereference path and source match the known stale embedded-Material endpoint failure.

An existing repair is present on **`origin/sun/883-formation-relation-lifetime`**, ending at `3a7673090` (`Cover Formation lifetime and relation rebinding`). Its scoped implementation series includes `2cb08f094` and adjacent extraction commits; the older complete repair is `55d7dd714` (`fixed the issue and other loading issues`). These are discovery references, not an instruction to cherry-pick either branch wholesale. The branch also differs in persistence code and predates Confluence Court content.

The repair's structural work is Formation borrowed-member lifetime tracking, pointer-only destruction cleanup, invalidation of every RelationManager sharing detached endpoints, and hydration that rebinds retained Relation identity/history. A Material keep-alive in this witness would conceal the defect and is expressly excluded. No core repair or cherry-pick was applied in this lane. Coordinate a scoped reconciliation with Zach before extending this pass into substrate work. Then run `zone_material_closure_test`, `zone_relation_roundtrip_test`, `endpoint_register_test`, the relevant closure test, and this craft witness against the reconciled core.

The current C++ witness compiles, but its downstream assertions are **unexecuted**: actual recipe pointer identity in both Formations; live shared/weak cells; weak write refusal; both cross-Zone Create destinations; absence of automatic artifacts; generated positions; legacy touchstone/mining event reactions; unmount/remount; persist plus actual child-process reload/rebinding; and generation after restart. It intentionally remains a visible failing draft witness until the substrate blocker is resolved. Original event reactions are not native pointer interaction or audible chime proof.

TransferPolicy's inferred first-active jurisdiction remains separate debt. This slice supplies no universal authorization/accounting/authority guarantee, multi-Person permission proof, or implementation of authored active-Zone ordering and bounds-derived containment.

## Person check and coordinating handoff

The commission limits this lane to its script/tests/task document; shared indexes, Person Verification List, and core remain with coordination. Before offering a runnable trial, the coordinator must add this check to `docs/Agenda/Tasks/For Zach/Person Verification List.md` and link this task from the shared index:

- [ ] After the Formation repair and runtime witness pass, launch an explicitly isolated Sky-Island/Tetra fixture; compare original geometry/materials and scene motion, test the touchstone's visible/audible response and Tetra mining/building, then deliberately invoke each recipe into each destination and judge appearance/placement. Confirm the new artifacts stay separate from original content and preserve the expected crystal form and material. Save/restart/rebind and repeat. No trial is currently presented as ready; the installed world has no visible change from this pass.

Future agents: retain the exact source/live preservation boundary, recover no content from a seed over current saves, and treat test assertions after the crash as pending. Preserve Person edits and prior attribution. Do not silently widen this lane into core reconciliation, deployment, or the separate active-ordering migration.

*Codex · GPT-6.1 Sol · Sixth-One Sun · Craft Commons chat `01a223de-0e02-7081-b9a7-87a3876a10cc`; commissioned from `01a1fc29-5539-7f12-bc32-783dde165cfc` · 2026-11-28T12:40:00-08:00, America/Los_Angeles. Historical repair references were first located through memory and then verified against current source and Git history; this execution record describes only this pass.*
