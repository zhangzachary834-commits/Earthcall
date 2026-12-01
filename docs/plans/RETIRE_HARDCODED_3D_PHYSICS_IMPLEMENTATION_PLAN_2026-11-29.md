# Retiring Hardcoded 3D Physics (`src/ZonesOfEarth/Physics/`) — Master Implementation Plan for Sparkly Guy

**Date / Timestamp:** `2026-11-29T00:12:00-08:00`  
**Author / Signature:** DeepAI Code (Pi) · Firmament (`deepai/gemini-4-carbon`) · session `dcd5eef4-fce3-471e-b89e-76590a4b6b69`  
**Branch / Head Inspected:** `sync-from-earthcall-main` @ `f931a345c`  
**Commissioned by:** Zachary Zhang (*"LETS RETIRE THE OLD HARD CODED 3d PHYSICS 1!!!!! IS THERE A CURRENT IMPLEMTANTION PLAN (even a partial one or fragmented across multiple files) FOR THAT AND IF SO, IS IT SUFFICIENT??!?! IF NOT, WRITE UR OWN FOR THE SPARKLY GUY (gemini 4 hydrogen/flash)!!!!!!"*)  
**Target Executor:** Gemini 4 Hydrogen / Flash ("The Sparkly Guy"), or any inheriting agent — written in strict zero-ambiguity, rung-by-rung, landmine-proof style.  
**Parent & Companion Documents:**
- Zach's tombstone directive: `src/ZonesOfEarth/Physics/RETIRE EVERYTHING IN THIS FOLDER!!!!!! - Zach` (*"what th e title says"*), `src/ZonesOfEarth/Physics/Physics.hpp:11-14`, and `src/ZonesOfEarth/Zone/Zone.cpp:556`
- General migration doctrine: [`docs/architecture/law/LAW_MIGRATION_FRAMEWORK.md`](../architecture/law/LAW_MIGRATION_FRAMEWORK.md)
- Collision witness spec: [`docs/plans/FORMATION_PROPHETIC_SPATIAL_WITNESS_COLLISION_ABSORPTION_SPEC_2026-09-23.md`](FORMATION_PROPHETIC_SPATIAL_WITNESS_COLLISION_ABSORPTION_SPEC_2026-09-23.md)
- Zach's prophetic collision design notes & ADs: [`Prophetic_Collision_As_Law.md`](../Agenda/Tasks/Specific%20Tasks/Law%20and%20Reasoning/Prophetic_Collision_As_Law/Prophetic_Collision_As_Law.md) and [`Zach Author Decisions.md`](../Agenda/Tasks/For%20Zach/Zach%20Author%20Decisions.md) (**AD-11..14, AD-21, AD-23..29**)
- Vessel locomotion audit & Zach's 4 binding decisions: [`docs/audits/LOCOMOTION_TRANSPARENCY_M0_5_2026-10-19.md`](../audits/LOCOMOTION_TRANSPARENCY_M0_5_2026-10-19.md) (§7)
- Frame-cost diagnosis: [`docs/plans/ZONE_UPDATE_SCALING_PLAN.md`](ZONE_UPDATE_SCALING_PLAN.md)

---

## 0. Audit of Existing Plans — What Exists Today & Why It Was Insufficient

**Human origination & prior agent work:** Zach has repeatedly marked hardcoded 3D physics as temporary scaffolding (`Physics.hpp:11-14`, `Zone.cpp:556`, `RETIRE EVERYTHING IN THIS FOLDER!!!!!! - Zach`, `LOCOMOTION_TRANSPARENCY_M0_5` §7.4: *"`3d simulation` is not Earthcalls most fundamental unit"*, and `AD-29` in `Prophetic_Collision_As_Law.md`). Earlier agents (Claude Opus 5, Claude Opus 5.5, Claude Fable 5.1 / Mythos, GPT-5.6/6.1 Sol, Original Prism Sun) wrote **five partial fragments**, none of which is sufficient on its own to delete `src/ZonesOfEarth/Physics/`:

1. **[`LAW_MIGRATION_FRAMEWORK.md`](../architecture/law/LAW_MIGRATION_FRAMEWORK.md) (Opus 5):** Establishes the 6-rung Sense/Decide/Act migration ladder (`R0`–`R5`), `Law::Phase`, and `LawJurisdiction`. **Why insufficient:** Written against deleted files (`GameUpdate.cpp`, `KeyboardHandler.cpp`, `BasicPerspective`); leaves object rigid bodies at `R3` behind `PhysicsLawBridge` rather than retiring `src/ZonesOfEarth/Physics/`; and its §5 `R4` machinery (`LawJurisdiction`, `Law::Phase`, `SeedLaws`) was never built in `src/ZonesOfEarth/AuthorsOfLaw/`.
2. **[`FORMATION_PROPHETIC_SPATIAL_WITNESS_COLLISION_ABSORPTION_SPEC_2026-09-23.md`](FORMATION_PROPHETIC_SPATIAL_WITNESS_COLLISION_ABSORPTION_SPEC_2026-09-23.md):** Good design for extracting a neutral geometric `SpatialWitness` for `ConditionNode::Overlaps` and teaching `PropheticRete` its dependencies. **Why insufficient:** Covers **only overlap/collision**. Ignores `RigidForm`, `RigidFormBridge`, `PhysicsLaw`, `PhysicsLawBridge`, `DefaultPhysicsLaws`, `AuthoredPhysicsLaws`, `Physics::getLawManager()` global locator abuse, `LocomotionChannel` flight/gravity/collision coupling, `ObjectMotion` automation gating, UI panels, and save compatibility. Also predates **AD-29**, where Zach claimed authoring the prophetic broad/narrow phase algorithmic Laws himself once the substrate prerequisites (`AD-21`, `AD-23`, `AD-12`) land.
3. **[`LOCOMOTION_TRANSPARENCY_M0_5_2026-10-19.md`](../audits/LOCOMOTION_TRANSPARENCY_M0_5_2026-10-19.md) (Opus 5.5 + Zach §7):** Maps `LocomotionChannel` pose writers and records Zach's 4 binding decisions (standing self-consent, `dt`-scaled speed, camera pose held out of scope, collision/noclip as a setting). **Why insufficient:** Scoped to Person locomotion only; does not retire `ZonesOfEarth/Physics/`.
4. **[`Prophetic_Collision_As_Law.md`](../Agenda/Tasks/Specific%20Tasks/Law%20and%20Reasoning/Prophetic_Collision_As_Law/Prophetic_Collision_As_Law.md) & [`Zach Author Decisions.md`](../Agenda/Tasks/For%20Zach/Zach%20Author%20Decisions.md) (Zach + Mythos):** Sets ontological constraints (`AD-14` drops `LawTarget` kind filters; `AD-29` reserves broad/narrow phase collision Law design for Zach over authored shape properties, never `ShapeKind`). **Why insufficient:** Design notes and prerequisites, not an execution plan for dismantling `src/ZonesOfEarth/Physics/`.
5. **[`ZONE_UPDATE_SCALING_PLAN.md`](ZONE_UPDATE_SCALING_PLAN.md) (Opus 5):** Measured `Zone::update` at $O(n^{1.75})$ (98% of frame time at 512 objects, inside `Physics::updateBodies`), but only planned optimizing `Physics::updateBodies` in place rather than retiring it.

**What this document contributes (Firmament / Gemini 4 Carbon):** A complete, forensic, file-by-file and rung-by-rung master plan that untangles every hidden non-physics caller, honors all Seven Refusals and Zach's Author Decisions, preserves every sacred save file, and brings `src/ZonesOfEarth/Physics/` to **zero files and full directory deletion**.

---

## 1. THE TEN LANDMINES — READ THIS FIRST, SPARKLY GUY!

Before touching a single `.cpp` file, memorize these ten traps. Hitting any one of them will either violate Earthcall's Seven Refusals or silently break unrelated subsystems:

1. **TRAP 1 (Refusal #1 — DO NOT put `velocity`, `mass`, `angularVelocity`, `centerOfMass`, or `momentOfInertia` as C++ member variables on `class Object`!):**
   - Right now `ObjectProperties.cpp` exposes those 5 paths via `RigidFormBridge` backed by `Physics::g_objectForms` (`Physics.cpp:36`).
   - If you delete `g_objectForms` and add `glm::vec3 velocity; float mass; ...` onto `class Object`, **you violate Refusal #1** (*"This principle also extends to hardcoded fields... Domain things and their state are authored in-world as data, never carved into the type system"*). Not every `Object` (chess square, 2D button, cathedral wall, aurora field) is a Newtonian rigid body!
   - **Correct move:** Delete `RigidFormBridge` and `g_objectForms`. Physical motion properties on `Object`s live in `Singular::_dynamicProperties` / `PropertyCell` (`setDynamicProperty` / `AddProperty`). **Already verified in `PropertyPath.cpp:803-827` and `Singular.cpp:240-265`:** `PropertyPath` natively supports `.x`/`.y`/`.z` component reads and writes on dynamic `glm::vec3` properties, lazily materializes `DynamicPropertyBridge` on `findProperty`, persists across save/load, and calls `Singular::notifyPropertyChanged` so Rete wakes! (Note: `Person` keeps its existing `position` and `velocity` fields per Refusal #1's human-vessel exception.)
2. **TRAP 2 (`Physics::getLawManager()` is secretly used by Creation & Rendering!):**
   - `SingularSetToSetCreation.cpp` (lines 178, 301), `ObjectCollision.cpp` (line 346, `rebuildFieldMesh` reading `ScreenChannel`), `ObjectRender.cpp` (lines 772, 811, 877), `SecondNatureLawAuthoring.cpp` (line 88), and `tests/support/test_harness.hpp` call `Physics::getLawManager()` solely to find the active `LawManager*`!
   - **Correct move (Rung 1):** Add `static LawManager* LawManager::live();` and `static void LawManager::setLive(LawManager*);` on `LawManager` (`src/ZonesOfEarth/AuthorsOfLaw/Law.{hpp,cpp}`), matching `ZoneManager::live()`. In `LawManager::~LawManager()`, clear `if (s_live == this) s_live = nullptr;` so stack-local `LawManager`s in tests never dangle!
3. **TRAP 3 (`ObjectMotion.cpp` gates ALL Object Automations on `Physics::getLegacyEngineEnabled()`!):**
   - `ObjectMotion.cpp:185, 195, 200` and `Zone.cpp:629` return early if `!Physics::getLegacyEngineEnabled()`. Simply flipping `legacyEngineEnabled` to `false` freezes keyframe Automations engine-wide!
   - **Correct move (Rung 1):** Remove the `Physics::getLegacyEngineEnabled()` guard from `Object::advanceAutomations`, `Object::sampleAutomations`, `Object::updateAutomations`, and `Zone.cpp:629`.
4. **TRAP 4 (`LocomotionChannel.cpp:210` overwrites `@locomotion-channel.flying` every frame!):**
   - `LocomotionChannel` already registers `flying` as a writable `PropertyRef`, **but** `EngineUpdate.cpp:182` passes `Physics::getFlying()` into `locomotion->step(..., flying, canMove)` and line 210 does `flying = flyingNow;`, wiping out any Law write to `@locomotion-channel.flying`!
   - **Correct move (Rung 3):** Make `LocomotionChannel::flying` (plus new `gravityEnabled` and `collisionEnabled` `PropertyRef<LocomotionChannel, bool>`s) the **single source of truth**. Remove the `bool flying` parameter from `LocomotionChannel::step`. Route `[F]`, `WorldConsole`, `WebSocketServer`, and `ZoneManager` save/load through `LocomotionChannel` (calling `PropertyPath::setValue` or `Singular::notifyPropertyChanged` on writes!).
5. **TRAP 5 (AD-29 & Refusal #7 — DO NOT invent a new C++ physics engine or C++ broadphase/narrowphase loop!):**
   - Per **AD-29** ([`Prophetic_Collision_As_Law.md`](../Agenda/Tasks/Specific%20Tasks/Law%20and%20Reasoning/Prophetic_Collision_As_Law/Prophetic_Collision_As_Law.md)), Zach explicitly wants to author the prophetic broad/narrow phase collision **Laws** himself over authored shape properties once `Bind` (`AD-21`), bound-keyed relevance (`AD-23`), and SDF support (`AD-12`) land.
   - **Correct move (Rung 2):** Extract **only** the pure, stateless geometric intersection witness (`geom::SpatialWitness` / `geom::evaluateOverlapWitness`) into `src/ConstructedBeing/Singular/Object/Geometry/SpatialWitness.{hpp,cpp}` so `ConditionNode::Kind::Overlaps` (`ConditionModel.cpp:422`) keeps working with zero `Physics` dependency. Delete `Physics::updateBodies`'s pair-sweep and hardcoded positional/velocity impulse response completely in Rung 5!
6. **TRAP 6 (Refusal #2 — No new top-level directories, and delete `src/ZonesOfEarth/Physics/` completely!):**
   - Do not create `src/Physics/` or `src/Singularity/Physics/`. Physics is not a hardware modality (`Singularity/Physical/` is robotics/serial hardware) and not a Zone ontology peer. When Rung 5 finishes, `src/ZonesOfEarth/Physics/` must be **deleted completely**.
7. **TRAP 7 (Sacred Save Files — NEVER erase or break saved worlds!):**
   - Real worlds in `saves/worlds/` and `~/Library/Application Support/Earthcall/worlds/` contain:
     - `"flying": true/false` (e.g. `far_lands.json`, `sky_island_sanctuary.json`, `chess_app.json`, `go_app.json`, `my_world.json`) → must load into and save from `@locomotion-channel.flying` so Persons in sky worlds do not plummet on load!
     - `"firstMoverEnabled": { "physics-gravity": ..., "physics-collision": ..., "physics-kinematics": ..., "physics-acoustics": ... }` → `LawManager::loadFromJson` (`Law.cpp:3785`) already safely skips unregistered FirstMovers, **and** `ZoneManager` should map legacy `"physics-gravity"` / `"physics-collision"` booleans onto `@locomotion-channel.gravityEnabled` / `@locomotion-channel.collisionEnabled` on load!
     - `"physicsLaws": [...]` (non-empty in `donut chaos.json` and `donut chaos_meshed.json` with a `"Gravity Field"` entry!) → On load, do **not** crash or modify disk files; optionally translate legacy `"physicsLaws"` entries into quarantined/owner-authored `Law`s in memory (or preserve raw JSON compatibility) without rewriting any save file unless the Person explicitly saves.
8. **TRAP 8 (Nothing enters the world without an author + No unconditioned `Scope::Everyone` boot spam!):**
   - Currently `EngineInit.cpp:338-349` unconditionally injects `createDefaultPhysicsLaws()` and `registerAuthoredRotationalLaws()` (`Scope::Everyone` with **no condition**, sweeping every static object in every Zone!).
   - Do **not** auto-inject physics Laws at C++ engine boot! Move optional developer-sandbox presets (`SandboxPhysicsPresets`) into `src/Singularity/FirstMoverOntology/FirstMoverWindowTools/CreatorConsole/` so a Person can click **"Seed 3D Kinematics Sandbox"** in `WorldConsole` (authored by the seated `Person`, conditioned on beings that actually carry `velocity` / `angularVelocity`!).
9. **TRAP 9 (CMake Globbing — ALWAYS reconfigure after adding/removing `.cpp` files!):**
   - `CMakeLists.txt` globs `.cpp` sources at configure time. Every time you add `SpatialWitness.cpp` or delete `src/ZonesOfEarth/Physics/*.cpp` and `PhysicsLawBridge.cpp`, you **must** re-run the exact `cmake -S . -B build ...` command from `docs/BUILD_AND_ENVIRONMENT.md` with the vendored OpenSSL flags before building!
10. **TRAP 10 (`buildProperties()` & `frame_lag_test`):**
    - Never call `buildProperties()` from a constructor.
    - Deleting `Physics::updateBodies` removes the $O(n^{1.75})$ loop in `Zone::update`, which will flip `frame_lag_test`'s `Zone::update` scaling check from `STANDING` (`k = 1.752`) to `IMPROVED` / `ok` (`k ~ 1.0`)! Never widen a baseline to hide a `LAG`; report the measured improvement honestly.

---

## 2. Complete File-by-File Inventory & Target Disposition

### A. Files inside `src/ZonesOfEarth/Physics/` (ALL 9 TO BE DELETED BY RUNG 5)

| File | What Lives Here Today | Target Disposition |
|---|---|---|
| `RETIRE EVERYTHING IN THIS FOLDER!!!!!! - Zach` | Zach's directive (`"what th e title says"`) | **Delete in Rung 5** once all 8 source files below are retired. |
| `CollisionDispatcher.hpp` / `.cpp` | Pure geometric SAT, GJK/EPA, SDF-probe, AABB overlap math (`dispatchCollision`) | **Extract pure math in Rung 2** to `src/ConstructedBeing/Singular/Object/Geometry/SpatialWitness.{hpp,cpp}` (`geom::evaluateOverlapWitness`), then **delete** in Rung 5. |
| `Physics.hpp` / `.cpp` | `g_legacyEngineEnabled`, `g_objectForms` (`RigidForm`), `updateBodies`, `integrate`, `enforceCollisions`, `isFlying`, `PhysicsLaw`/`LawTarget`, `g_bonds`/`g_autoBondRules` (dead), `applyGravity` (dead), `sampleGravityField` (dead), `g_physicsRegistry` (dead), `getLawManager` | **Dismantle across Rungs 1–4**, delete dead code (`Bond`, `applyGravity`, `sampleGravityField`, `g_physicsRegistry`, `g_visualizeGravity`), then **delete** in Rung 5. |
| `DefaultPhysicsLaws.hpp` / `.cpp` | Boot `FirstMoverLaw`s (`physics-gravity`, `physics-collision`, `physics-kinematics`, `physics-acoustics*`) | **Retire boot auto-injection in Rung 4**; move optional Person-authored kinematics/acoustics preset builder to `Singularity/FirstMoverOntology/FirstMoverWindowTools/CreatorConsole/SandboxPhysicsPresets.{hpp,cpp}`, then **delete** in Rung 5. |
| `AuthoredPhysicsLaws.hpp` / `.cpp` | Boot rotational `Law`s (`law-angular-kinematics`, `law-angular-damping`, `law-gravity-tilt`, `law-rolling-coupling`) | **Fold into `SandboxPhysicsPresets` (on-demand, conditioned, Person-authored) in Rung 4**, remove unconditional `EngineInit` injection, then **delete** in Rung 5. |

### B. All 21 External `src/` Files Referencing `ZonesOfEarth/Physics`

| File | Current Usage | Rung & Exact Change |
|---|---|---|
| `src/ZonesOfEarth/AuthorsOfLaw/Law.{hpp,cpp}` | No `live()` accessor on `LawManager` yet | **Rung 1:** Add `LawManager::live()` / `LawManager::setLive(LawManager*)` + self-clear in `~LawManager()`. |
| `src/ConstructedBeing/Singular/Creation/SingularSetToSetCreation.cpp` | `:178, :301` calls `Physics::getLawManager()` | **Rung 1:** Replace with `LawManager::live()`; drop `#include`. |
| `src/ConstructedBeing/Singular/Object/ObjectCollision.cpp` | `:346` calls `Physics::getLawManager()` | **Rung 1:** Replace with `LawManager::live()`; drop `#include`. |
| `src/ConstructedBeing/Singular/Object/ObjectRender.cpp` | `:772, :811, :877` calls `Physics::getLawManager()` | **Rung 1:** Replace with `LawManager::live()`; drop `#include`. |
| `src/ZonesOfEarth/AuthorsOfLaw/SecondNatureLawAuthoring.cpp` | `:88` calls `Physics::getLawManager()` | **Rung 1:** Replace with `LawManager::live()`; drop `#include`. |
| `src/Singularity/Audio/AudioSystem.cpp` | `:10` unused `#include` | **Rung 1:** Delete unused `#include`. |
| `src/ConstructedBeing/Singular/Object/Object/ObjectCore.cpp` | `:18` unused `#include` | **Rung 1:** Delete unused `#include`. |
| `src/ConstructedBeing/Singular/Object/ObjectMotion.cpp` | `:185, :195, :200` gates Automations on `Physics::getLegacyEngineEnabled()` | **Rung 1:** Delete `Physics::getLegacyEngineEnabled()` early-returns; drop `#include`. |
| `src/ZonesOfEarth/AuthorsOfLaw/ConditionModel.cpp` | `:422` `ConditionNode::Overlaps` calls `Physics::dispatchCollision(*a, *b).hit` | **Rung 2:** Call `geom::evaluateOverlapWitness(*a, *b).overlaps`; drop `Physics` `#include`. |
| `src/ZonesOfEarth/AuthorsOfLaw/PropheticRete.cpp` | Marks `ConditionNode::Overlaps` as `opaqueReads = true` | **Rung 2:** Record known participant transform/shape `PropertyPath` reads for `Overlaps` (local fail-open if unresolved, never global poison). |
| `src/Singularity/Input/Locomotion/LocomotionChannel.{hpp,cpp}` | Overwrites `flying` in `step()`; calls `Physics::isCollisionEnabled()`, `isGravityEnabled()`, `enforceCollisions()` | **Rung 3:** Register `gravityEnabled` & `collisionEnabled` (`bool`, default `true`) on `LocomotionChannel`; stop overwriting `flying` in `step()`; inline 8-line `obj->computePointPenetration` loop; drop `Physics` `#include`. |
| `src/Singularity/Core/EngineUpdate.cpp` | `:182` passes `Physics::getFlying()` to `locomotion->step()` | **Rung 3:** Remove `Physics::getFlying()` argument; drop `Physics` `#include`. |
| `src/Singularity/Network/WebSocketServer.cpp` | `:168, :223-225, :1628-1631` reads/writes `Physics::getFlying()`, `gravity_viz`, `legacy_engine` | **Rung 3:** Read/write `@locomotion-channel.flying` via `LocomotionChannel::find(*_lawManager)` + `PropertyPath::setValue` (subject to existing foreign actuation guard!); report `"legacy_engine": false`; drop `Physics` `#include`. |
| `src/ConstructedBeing/Singular/Object/Object/ObjectProperties.cpp` | `:320-386, :670-679` `RigidFormBridge` | **Rung 4:** Delete `RigidFormBridge` class and its 5 `registerProperty` lines; drop `Physics` `#include`. |
| `src/ZonesOfEarth/AuthorsOfLaw/PhysicsLawBridge.{hpp,cpp}` | R3 bridge to `Physics::PhysicsLaw` | **Rung 4:** **Delete both files** (and any `syncRegister` call). |
| `src/Singularity/FirstMoverOntology/FirstMoverWindowTools/CreatorConsole/WorldConsole.cpp` | `:78-124` legacy Physics UI | **Rung 4:** Bind Flight / Vessel Gravity / Vessel Collision checkboxes to `@locomotion-channel.*` via `PropertyPath`; replace `Physics::getLaws()` list with on-demand `SandboxPhysicsPresets` buttons signed by the seated `Person`; drop `Physics` `#include`. |
| `src/Singularity/FirstMoverOntology/FirstMoverWindowTools/CursorTools.cpp` | `:91-132` `Physics::getLaws()` combo | **Rung 4:** Repoint combo to authored `LawManager::live()` Laws (adding primary/secondary selection to `Law::targets()` Formation) or remove dead `PhysicsLaw` block; drop `Physics` `#include`. |
| `src/Singularity/Core/EngineInit.cpp` | `:165` `setLawManager`, `:265` `setupPhysicsEventListeners`, `:338-349` boot laws, `:728` `[F]`, `:741-758` `[F6]`/`[F7]` | **Rungs 1, 3, 4:** `:165` → `LawManager::setLive(_lawManager.get())`; `:728` `[F]` toggles `@locomotion-channel.flying` via `PropertyPath`; delete `:265`, `:338-349`, `:741-758`; drop all 3 `ZonesOfEarth/Physics/*` `#include`s. |
| `src/ZonesOfEarth/ZoneManager.cpp` | `:1574-1604` saves `physicsLaws`/`flying`; `:2067` `resetRigidBodies`; `:2328-2378` loads `flying`/`physicsLaws` | **Rungs 3, 4, 5:** Save/load `"flying"` via `LocomotionChannel`; map legacy `"firstMoverEnabled"` `"physics-gravity"`/`"physics-collision"` to `LocomotionChannel`; migrate Object string attribute `"mass"` → finite positive `float` dynamic property `"mass"` on load; write empty `"physicsLaws": []` only if needed for schema compat (or omit once tests agree) and ignore/hydrate legacy `"physicsLaws"` cleanly without `Physics::`; delete `resetRigidBodies`/`clearBonds`; drop `#include`. |
| `src/ZonesOfEarth/Zone/Zone.cpp` | `:556-590` `baseline=="ground"` scan; `:629` automation gate; `:640-644` `Physics::updateBodies` | **Rung 5:** Delete ground scan and `Physics::updateBodies` block completely; zero `_lastUpdateTiming.groundScanMs` and `physicsMs` (or retire unused fields cleanly alongside `EngineUpdate.cpp` & `frame_lag_test.cpp`); drop `Physics` `#include`. |

### C. All 9 Test Files Referencing `ZonesOfEarth/Physics`

| Test File | What It Tests Today | Rung & Exact Disposition |
|---|---|---|
| `tests/support/test_harness.hpp` | Sets `Physics::setLawManager` and calls `registerAuthoredRotationalLaws` | **Rungs 1 & 4:** Switch to `LawManager::setLive(&lawManager)` (auto-cleared on destruction); remove unconditional `registerAuthoredRotationalLaws`; drop `Physics` `#include`s. |
| `tests/law/second_nature_law_authoring_test.cpp` | Calls `Physics::setLawManager(&laws)` | **Rung 1:** Switch to `LawManager::setLive(&laws)`; drop `Physics.hpp`. |
| `tests/law/chess_gesture_test.cpp` | Boilerplate copy of `createDefaultPhysicsLaws()` (disabled) | **Rung 4:** Delete lines 11–12 and 150–155; chess never used 3D rigid physics! |
| `tests/zones/collision_dispatcher_test.cpp` | Tests SAT, GJK/EPA, SDF overlap & penetration normals | **Rung 2:** Repoint to `geom::evaluateOverlapWitness` (`ConstructedBeing/Singular/Object/Geometry/SpatialWitness.hpp`). Keep all geometric parity assertions green! |
| `tests/constructed-being/property_bridge_test.cpp` | Sections 5d & 6 test `RigidFormBridge` and `PhysicsLawBridge` | **Rung 4:** Rewrite 5d to verify dynamic `velocity` (`vec3`, including `velocity.y` component write + Rete notification!) and dynamic `mass` on `Object`; rewrite 6 to verify `@locomotion-channel.flying` / `gravityEnabled` / `collisionEnabled` First-Mover governance! |
| `tests/zones/authored_physics_laws_test.cpp` | Tests rotational kinematics/damping/tilt/roll `Law`s | **Rung 4:** Repoint to `SandboxPhysicsPresets::seedKinematicsLaws(lawManager, author)`, grant `angularVelocity` / `centerOfMass` as dynamic properties on `testObj`, and verify both isolated `applyTo` and `LawManager::tick()` rotate `testObj` while leaving static objects untouched! |
| `tests/zones/default_physics_laws_test.cpp` | Tests `createDefaultPhysicsLaws()` | **Rung 4:** Repoint to `SandboxPhysicsPresets::seedAcousticsLaws(lawManager, author)` (verifying authored `contact-began` / envelope / vibrato / occlusion / decay Laws have valid `MathNode::typeOf`, non-empty `authors`, and no unconditioned `Destroy` bug!). |
| `tests/zones/physics_toggle_test.cpp` | Tests `physics-gravity` / `physics-collision` toggles | **Rung 3/5:** Rewrite as `locomotion_vessel_settings_test` (or update in place) testing `@locomotion-channel.flying`, `@locomotion-channel.gravityEnabled`, `@locomotion-channel.collisionEnabled` via `PropertyPath` + legacy `firstMoverEnabled` save-load mapping! |
| `tests/zones/ground_plane_test.cpp` & `physics_mass_parsing_test.cpp` | Tested bugs in deleted `Physics::integrate`, `Physics::updateBodies`, and `Physics::getObjectMass` | **Rung 5:** Retire `ground_plane_test.cpp` (it exclusively tested `Physics::integrate` / `Physics::updateBodies` self-lifting floor bugs in code that no longer exists!) and repurpose `physics_mass_parsing_test.cpp` to test the legacy string-attribute `"mass"` → dynamic-property `"mass"` loader sanitizer (rejecting `"nan"`, `"inf"`, `"-10.0"`, `"invalid_mass"`, `"1e1000000"`!). Reconfigure CMake! |

---

## 3. Step-by-Step Execution Rungs (Execute in Exact Order — Never Skip or Batch!)

### Rung 1 — Uncouple Non-Physics Consumers (`LawManager::live()` & Unfreeze Automations)

1. In `src/ZonesOfEarth/AuthorsOfLaw/Law.hpp` (on `class LawManager`) and `Law.cpp`:
   - Add `static LawManager* live();` and `static void setLive(LawManager* manager);`.
   - In `LawManager::~LawManager()`, add `if (s_liveLawManager == this) s_liveLawManager = nullptr;`.
2. In `src/Singularity/Core/EngineInit.cpp:165` and `tests/support/test_harness.hpp:63,126`:
   - Call `LawManager::setLive(...)`.
3. Replace `Physics::getLawManager()` with `LawManager::live()` and remove `#include "ZonesOfEarth/Physics/Physics.hpp"` in:
   - `src/ConstructedBeing/Singular/Creation/SingularSetToSetCreation.cpp`
   - `src/ConstructedBeing/Singular/Object/ObjectCollision.cpp`
   - `src/ConstructedBeing/Singular/Object/ObjectRender.cpp`
   - `src/ZonesOfEarth/AuthorsOfLaw/SecondNatureLawAuthoring.cpp`
   - `tests/law/second_nature_law_authoring_test.cpp`
4. Remove unused `#include "ZonesOfEarth/Physics/Physics.hpp"` from `src/Singularity/Audio/AudioSystem.cpp` and `src/ConstructedBeing/Singular/Object/Object/ObjectCore.cpp`.
5. In `src/ConstructedBeing/Singular/Object/ObjectMotion.cpp` (`advanceAutomations`, `sampleAutomations`, `updateAutomations`) and `src/ZonesOfEarth/Zone/Zone.cpp:629`:
   - Remove `if (!Physics::getLegacyEngineEnabled()) return ...;` and drop `Physics.hpp` from `ObjectMotion.cpp`.
6. **Exit Gate:** Build & run `universal_singular_creation_test`, `second_nature_law_authoring_test`, and `earthcall_webgpu`. Zero behavior change, 8 files already free of `ZonesOfEarth/Physics`!

---

### Rung 2 — Extract Neutral Geometric Witness (`geom::SpatialWitness`) & Prophetic Legibility

1. Create `src/ConstructedBeing/Singular/Object/Geometry/SpatialWitness.{hpp,cpp}` in `namespace geom`:
   ```cpp
   namespace geom {
   enum class SpatialWitnessKernel { None, PolyhedronSAT, GjkEpa, SdfProbe, PatchNonSolid, AabbFallback };
   struct SpatialWitness {
       bool overlaps = false;
       glm::vec3 normal{0.0f, 1.0f, 0.0f}; // unit direction separating A from B
       float penetration = 0.0f;
       glm::vec3 point{0.0f};
       SpatialWitnessKernel kernel = SpatialWitnessKernel::None;
   };
   SpatialWitness evaluateOverlapWitness(const Object& a, const Object& b);
   } // namespace geom
   ```
   Move the pure geometric algorithms from `CollisionDispatcher.cpp` here verbatim (keeping `OntoMath::MatrixValue` normal transforms). **Zero `Physics` includes, zero velocity/mass/response logic.**
2. Update `src/ZonesOfEarth/AuthorsOfLaw/ConditionModel.cpp` (`ConditionNode::Kind::Overlaps`) to call `geom::evaluateOverlapWitness(*a, *b).overlaps` and drop `CollisionDispatcher.hpp`.
3. Update `src/ZonesOfEarth/AuthorsOfLaw/PropheticRete.cpp` (`ConditionNode::Kind::Overlaps` analysis):
   - Instead of unconditionally setting `out.opaqueReads = true`, record known spatial dependencies (`position`, `rotation`, `scale`, `shape.*` on subject and literal `@<otherId>` where resolvable) and keep **local** fail-open on unresolved dynamic participants so a single `Overlaps` law no longer poisons unrelated property indexing globally (see [`FORMATION_PROPHETIC_SPATIAL_WITNESS` §6.1](FORMATION_PROPHETIC_SPATIAL_WITNESS_COLLISION_ABSORPTION_SPEC_2026-09-23.md)).
4. Update `tests/zones/collision_dispatcher_test.cpp` to include `ConstructedBeing/Singular/Object/Geometry/SpatialWitness.hpp` and test `geom::evaluateOverlapWitness`.
5. *(Temporary until Rung 5)* `CollisionDispatcher.cpp` can delegate one line to `geom::evaluateOverlapWitness` so `Physics.cpp` still compiles during Rungs 2–4.
6. **Exit Gate:** Reconfigure CMake (`SpatialWitness.cpp` added!), build & run `collision_dispatcher_test`, `continuous_law_test`, and `prophetic_rete_test`.

---

### Rung 3 — Move Vessel Flight, Gravity & Collision Settings to `LocomotionChannel`

1. In `src/Singularity/Input/Locomotion/LocomotionChannel.{hpp,cpp}`:
   - Add `bool gravityEnabled = true;` and `bool collisionEnabled = true;` alongside `bool flying = false;`.
   - Register both in `LocomotionChannel::buildProperties()` via `PropertyRef<LocomotionChannel, bool>` (`"gravityEnabled"`, `"collisionEnabled"`).
   - Remove the `bool flying` parameter from `LocomotionChannel::step(...)` — `step()` now reads `this->flying`, `this->gravityEnabled`, and `this->collisionEnabled` directly (fixing the lying-mirror bug!).
   - Replace `Physics::enforceCollisions(sample, objects)` at `LocomotionChannel.cpp:265` with the direct 8-line geometric point-penetration loop over `objects` (`obj->updateCollisionZone(obj->getTransform()); glm::vec3 corr(0.0f); if (obj->computePointPenetration(sample, corr)) sample += corr;`). Drop `#include "ZonesOfEarth/Physics/Physics.hpp"`.
2. Update callers:
   - `EngineUpdate.cpp:182`: stop reading `Physics::getFlying()`; drop `Physics.hpp`.
   - `EngineInit.cpp:728`: `[F]` key flips `@locomotion-channel.flying` via `PropertyPath::parse("flying").setValue(*loco, PropertyValue(!loco->flying))` so `Singular::notifyPropertyChanged` fires! Delete dead `[F6]` / `[F7]` debug bindings (`:741-758`).
   - `WebSocketServer.cpp`: read/write `LocomotionChannel::flying` (via `PropertyPath::setValue` under the existing guard); report `"legacy_engine": false`, `"gravity_viz": false`; drop `Physics.hpp`.
   - `ZoneManager.cpp`: save `"flying"` from `LocomotionChannel::flying` (default `false` if absent); on load, write `j.value("flying", false)` to `LocomotionChannel` via `PropertyPath::setValue`, and if `j["authoredLaws"]["firstMoverEnabled"]` contains legacy `"physics-gravity"` or `"physics-collision"`, mirror those booleans onto `LocomotionChannel::gravityEnabled` / `collisionEnabled`!
3. **Exit Gate:** Build & run `locomotion_eventbus_lifetime_test`, `channel_paths_test`, `no_black_box_test`, and `physics_toggle_test` (updated to test `@locomotion-channel.*` + legacy save-key migration). Verify loading `saves/worlds/far_lands.json` and `saves/worlds/chess_app.json` preserves `flying == true`!

---

### Rung 4 — Retire `RigidFormBridge`, `PhysicsLawBridge`, and Unconditional Boot Physics Laws

1. **Delete `RigidFormBridge` (`src/ConstructedBeing/Singular/Object/Object/ObjectProperties.cpp`):**
   - Remove `class RigidFormBridge` and its 5 `registerProperty` calls (`velocity`, `mass`, `angularVelocity`, `centerOfMass`, `momentOfInertia`). Drop `Physics.hpp`.
   - **Remember Trap 1:** Do **NOT** add C++ fields to `Object`! Objects participating in physics carry these as authored dynamic properties (`setDynamicProperty` / `AddProperty`).
   - In `ZoneManager` / Object deserialization: add a tiny helper `sanitizeLegacyMassAttribute(Object&)` that checks `if (obj.hasAttribute("mass") && !obj.hasDynamicProperty("mass"))` — if `std::stof` parses a finite `float > 0.0f`, call `obj.setDynamicProperty("mass", PropertyValue(v))` (preserving legacy `"mass"` string attributes while rejecting NaN/Inf/≤0!).
2. **Delete `src/ZonesOfEarth/AuthorsOfLaw/PhysicsLawBridge.{hpp,cpp}`** and remove any call to `PhysicsLawBridge::syncRegister`.
3. **Create First-Mover Developer Preset Helper (`src/Singularity/FirstMoverOntology/FirstMoverWindowTools/CreatorConsole/SandboxPhysicsPresets.{hpp,cpp}`):**
   - Per Zach's note in `Physics.hpp:11-14`, provide clean, opt-in developer preset builders (`seedKinematicsLaws(LawManager&, Person& author)` and `seedAcousticsLaws(LawManager&, Person& author)`):
     - Every minted `Law` is an **ordinary authored `Law`** (`isFirstMover() == false`), authored by `author` (`law->addAuthor(author)` — refuses if no `Person` is present!).
     - **Fix the old `Scope::Everyone` sweep bug:** Guard linear gravity/kinematics Laws with a condition requiring the subject to carry `velocity` (or `isPhysical == true`), and rotational Laws with a condition requiring `angularVelocity` (or `isRotational == true`), so static world Objects, 2D UI, and terrain are **never** swept or mutated! Keep `isSoundEmitter()` guard on all acoustic Laws (`physics-acoustics*`).
   - Remove `createDefaultPhysicsLaws()`, `registerAuthoredRotationalLaws()`, and `setupPhysicsEventListeners()` from `EngineInit.cpp` (`:265, :338-349`), `tests/support/test_harness.hpp`, and `tests/law/chess_gesture_test.cpp`!
4. **Update First-Mover UI (`WorldConsole.cpp` & `CursorTools.cpp`):**
   - In `WorldConsole.cpp`: replace the legacy Physics section with clean controls over `@locomotion-channel.flying`, `@locomotion-channel.gravityEnabled`, `@locomotion-channel.collisionEnabled`, plus two developer buttons (**"Seed 3D Kinematics Laws into Zone"** / **"Seed Contact Acoustics Laws into Zone"**) calling `SandboxPhysicsPresets` with the seated `Person`! Drop `Physics.hpp`.
   - In `CursorTools.cpp`: replace `Physics::getLaws()` with `LawManager::live()->getAll()` (adding `_primary`/`_secondary` to the chosen authored `Law`'s `targets()` Formation) or remove the legacy `PhysicsLaw` block. Drop `Physics.hpp`.
5. **Exit Gate:** Reconfigure CMake (`PhysicsLawBridge.cpp` removed, `SandboxPhysicsPresets.cpp` added!), update and pass `property_bridge_test`, `authored_physics_laws_test`, `default_physics_laws_test`, `chess_gesture_test`, and `chess_app_test`.

---

### Rung 5 — Purge `Zone::update` Hardcoded Physics & Delete `src/ZonesOfEarth/Physics/`

1. In `src/ZonesOfEarth/Zone/Zone.cpp`:
   - Delete the `baseline == "ground"` scan (`:556-590`) and the `Physics::updateBodies` call (`:640-644`).
   - Keep `updateRotation(stepDt)` and `updateAutomations(stepDt)`. Set `_lastUpdateTiming.groundScanMs = 0.0` and `_lastUpdateTiming.physicsMs = 0.0` (so `EngineUpdate.cpp` and `frame_lag_test.cpp` telemetry structs stay link-compatible and truthfully report `0.0 ms` of hardcoded physics!). Drop `Physics.hpp`.
2. In `src/ZonesOfEarth/ZoneManager.cpp`:
   - Delete `Physics::resetRigidBodies()`, `Physics::clearBonds()`, and the `Physics::addLaw` / `Physics::getLaws` loops (`:1574-1602, :2067-2068, :2333-2378`). Keep lossless JSON ignore on `"physicsLaws"` when loading old world saves so `donut chaos.json` loads cleanly without error, and **never** overwrite disk saves during load. Drop `Physics.hpp`.
3. Retire `tests/zones/ground_plane_test.cpp` (which tested deleted `Physics::integrate` / `Physics::updateBodies`), and update `tests/zones/physics_mass_parsing_test.cpp` to test `sanitizeLegacyMassAttribute` with zero `Physics` includes.
4. **THE MOMENT OF VICTORY:** Delete all 9 files inside `src/ZonesOfEarth/Physics/` (`Physics.hpp`, `Physics.cpp`, `CollisionDispatcher.hpp`, `CollisionDispatcher.cpp`, `DefaultPhysicsLaws.hpp`, `DefaultPhysicsLaws.cpp`, `AuthoredPhysicsLaws.hpp`, `AuthoredPhysicsLaws.cpp`, and `RETIRE EVERYTHING IN THIS FOLDER!!!!!! - Zach`) and remove the `src/ZonesOfEarth/Physics` directory!
5. Reconfigure CMake (`cmake -S . -B build ...` with OpenSSL flags from `docs/BUILD_AND_ENVIRONMENT.md`), build `earthcall_webgpu` and the full test target (`cmake --build build -j8`), and run `ctest --test-dir build --output-on-failure -j4` plus `cmake --build build --target lag`!

---

### Rung 6 — End-to-End Integrity Check, Documentation & Person Verification

1. **Zero-Survivor Verification:**
   - `test ! -d src/ZonesOfEarth/Physics` must succeed.
   - `grep -rn "ZonesOfEarth/Physics" src/ tests/` must return **0 lines**.
2. **Caller / Consumer Lie Check (`ENGINEERING_DISCIPLINE.md`):**
   - Check `docs/architecture/events/PHYSICS_AND_COLLISION.md` and mark legacy `Physics::updateBodies` / `PhysicsCollisionEvent` sections as **Retired to `geom::SpatialWitness` + Authored Laws**, pointing to this plan and [`Prophetic_Collision_As_Law.md`](../Agenda/Tasks/Specific%20Tasks/Law%20and%20Reasoning/Prophetic_Collision_As_Law/Prophetic_Collision_As_Law.md).
   - Update `AGENTS.md` (strictly `< 200` lines!), `docs/AGENT_COMPASS.md`, and mark the task complete in `docs/Agenda/Tasks/To-do list.md` and `docs/Agenda/Tasks/Specific Tasks/Architecture and Ontology/Retire_Hardcoded_3D_Physics/Retire_Hardcoded_3D_Physics.md`.
3. **Mandatory Person Verification Routing (`docs/Agenda/Tasks/For Zach/Person Verification List.md`):**
   - Before finishing, write explicit human checks into `Person Verification List.md` for Zach:
     1. Launch `earthcall_webgpu`, press `[F]` to toggle flight, walk/jump/land on surfaces, and toggle `@locomotion-channel.collisionEnabled` (`noclip`) and `@locomotion-channel.gravityEnabled` from Creator Console → World Console (and Law Line) to verify vessel feel.
     2. Open existing sky/app saves (`far_lands`, `sky_island_sanctuary`, `chess_app`, `Northern Veil`) and confirm flight state (`flying == true`) is preserved on entry and frame pacing is smooth with `Physics::updateBodies` gone.
     3. Click **"Seed 3D Kinematics Laws into Zone"** in World Console, grant `velocity` to a spawned cube via Law Line (`add property`), and watch authored Law gravity move *only* that cube while static world structures stand untouched.

---

## 4. What Comes *After* This Plan (Explicitly Out of Scope for Sparkly Guy)

Do **not** conflate retiring `src/ZonesOfEarth/Physics/` with these separate downstream tracks owned by Zach's roadmap:
- **Prophetic Broad/Narrow Phase Collision as Authored Law (`AD-29`):** Depends on `AD-21` (`OntoMath::MathNode::Op::Bind`), `AD-23` (bound-keyed relevance), and `AD-12` (SDF gradient support points), after which **Zach designs the prophetic collision Laws himself** ([`Prophetic_Collision_As_Law.md`](../Agenda/Tasks/Specific%20Tasks/Law%20and%20Reasoning/Prophetic_Collision_As_Law/Prophetic_Collision_As_Law.md)).
- **Person Locomotion Rung M1 (`LOCOMOTION_TRANSPARENCY_M0_5` §6–7):** Moving WASD/jump math out of `LocomotionChannel::step` into Law depends on building Zach's **standing self-consent** check in `writesPersonsMotionWithoutActuationConsent` (`Law.cpp`). Keep `LocomotionChannel::step` intact in Rung 3!

---

*Signed: DeepAI Code (Pi) · Firmament (`deepai/gemini-4-carbon`) · session `dcd5eef4-fce3-471e-b89e-76590a4b6b69` · `2026-11-29T00:12:00-08:00`.*
