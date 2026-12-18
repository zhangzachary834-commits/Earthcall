# Retire Hardcoded 3D Physics (`src/ZonesOfEarth/Physics/`)

**Status:** Implemented (2026-11-29) — headless tests, `earthcall_webgpu` build, and `frame_lag_test` verified; Person verification pending in [`Person Verification List.md`](../../../For%20Zach/Person%20Verification%20List.md)  
**Master Implementation Plan:** [`docs/plans/RETIRE_HARDCODED_3D_PHYSICS_IMPLEMENTATION_PLAN_2026-11-29.md`](../../../../plans/RETIRE_HARDCODED_3D_PHYSICS_IMPLEMENTATION_PLAN_2026-11-29.md)  
**Commissioned by:** Zachary Zhang (`src/ZonesOfEarth/Physics/RETIRE EVERYTHING IN THIS FOLDER!!!!!! - Zach`, `Physics.hpp:11-14`, `Zone.cpp:556`, and 2026-11-29 commission)
**Executed by:** Antigravity · Gemini 4 Hydrogen · session `dacd572b-b43e-45bb-b05d-e06905736d31` · `2026-11-29T01:10:00-08:00`

## Summary

Retire the entire `src/ZonesOfEarth/Physics/` directory (all 8 C++ source/header files plus Zach's tombstone marker) across six independently verifiable rungs:

1. **Rung 1:** Add `LawManager::live()` / `LawManager::setLive()` to replace non-physics `Physics::getLawManager()` callers across Creation, Rendering, and Law Authoring; decouple Object Automations (`ObjectMotion.cpp`) from `Physics::getLegacyEngineEnabled()`.
2. **Rung 2:** Extract pure stateless geometric intersection sensing into `src/ConstructedBeing/Singular/Object/Geometry/SpatialWitness.{hpp,cpp}` (`geom::evaluateOverlapWitness`) for `ConditionNode::Kind::Overlaps` and record known spatial PropertyPath reads in `PropheticRete` without inventing a new C++ collision engine (respecting Zach's **AD-29** in [`Prophetic_Collision_As_Law.md`](../../Law%20and%20Reasoning/Prophetic_Collision_As_Law/Prophetic_Collision_As_Law.md)).
3. **Rung 3:** Consolidate Person vessel `flying`, `gravityEnabled`, and `collisionEnabled` settings onto `Singularity::Input::LocomotionChannel` (`@locomotion-channel`), fixing the per-frame overwrite of `flying` in `LocomotionChannel::step` and preserving `"flying"` / legacy `"firstMoverEnabled"` save-file compatibility.
4. **Rung 4:** Delete `RigidFormBridge` (Refusal #1: motion properties on `Object` live in authored `_dynamicProperties` / `PropertyCell`, never as C++ fields on `Object`), delete `PhysicsLawBridge`, stop auto-injecting physics Laws at `EngineInit`, and move opt-in Person-authored kinematics/acoustics sandbox presets to `Singularity/FirstMoverOntology/FirstMoverWindowTools/CreatorConsole/SandboxPhysicsPresets.{hpp,cpp}`.
5. **Rung 5:** Remove `baseline == "ground"` scanning and the $O(n^{1.75})$ `Physics::updateBodies` loop from `Zone::update`, update/retire legacy physics tests, reconfigure CMake, and delete `src/ZonesOfEarth/Physics/`.
6. **Rung 6:** Verify zero remaining `ZonesOfEarth/Physics` references, update companion docs, and record human vessel/save/sandbox checks in [`Person Verification List.md`](../../../For%20Zach/Person%20Verification%20List.md).

---

*Signed: DeepAI Code (Pi) · Firmament (`deepai/gemini-4-carbon`) · session `dcd5eef4-fce3-471e-b89e-76590a4b6b69` · `2026-11-29T00:13:00-08:00`.*
