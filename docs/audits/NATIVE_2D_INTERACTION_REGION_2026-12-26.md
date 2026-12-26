# Authored native 2D interaction regions

**Remaining C++ dependency.** `InteractionChannel.cpp` now reads one optional authored `interaction.region` ScalarField before comparing 2D candidates. This is a disclosed temporary modality adapter, not a new control kind. Replacing it requires an authored pre-arbitration eligibility mechanism with the same local inputs, pass-through and capture witnesses. Test-only C++ authors the disposable demonstration, drives GLFW and reads the native capture; its orange ring is not an engine preset.

**Human origin.** Zach requested control silhouettes and arrangements beyond rectangles. Astra's [Button Garden](../Agenda/Tasks/Specific%20Tasks/Interaction%20and%20Interface/Editable_Palettes/Editable_Palettes.md#the-button-garden), commit `54d87d38d`, identified why an action Law rejecting the selected rectangle cannot recover the control behind its empty corner. Astra relayed Zach's implementation commission to this session. Codex chose the optional Property spelling, local-coordinate contract, refusal readings and tests below. This audit continues that task; it does not replace its browser study.

## Authored contract

On any existing native Shape2D or Text2D Object, add a typed AST `ScalarField` at **`interaction.region`**. This is ordinary authored Property data, including the existing nested dictionary form `interaction: {region: <field>}`. No new Object member, shape enum, codec or permission tier is added. AddProperty, ordinary checked Property writes, cell bindings and typed-field codecs remain the authoring/storage mechanisms.

The field is independent of Material, texture alpha, visual contour and control action. Only candidates inside their existing `getRect2D()` broad bounds reach its evaluation. Keep those bounds large enough for the intended hit region; mathematics does not extend a target beyond them. Decorations need not be click targets.

| Input | Meaning at the current pointer |
|---|---|
| `x`, `y` | Offset from the current rectangle's upper-left corner, in GLFW window points |
| `z` | Zero |
| `u`, `v` | `x/width`, `y/height`; top-left is `(0,0)`, bottom-right `(1,1)` |
| `p` | Local vec3 `(x,y,0)` |
| `width`, `height` | Current rectangle size in window points |

This is the same normalized frame used for the winner's existing `hoveredU/V`, not physical framebuffer pixels. Translation and resizing are read afresh. A rotated leaf can rotate its mathematics within this frame; this change does not introduce a new visual transform system. There is no implicit clock or world-property binding. Use local mathematical pieces; world guards, named function calls, folds, Property Bind nodes and unbound/type-invalid expressions refuse. Ordinary scalar/vector mathematical operations can compose a scalar answer. Undefined domain/evaluation is outside; finite membership values `<= 0` are inside, including zero. Positive values are outside. A nonfinite returned value refuses.

For an annulus, let `r2 = (u-.5)^2 + (v-.5)^2` and author `(r2-.0625)*(r2-.25)`. This includes radii `.25` through `.5` and excludes the hole. The [test fixture](../../tests/support/interaction_region_fixture.hpp) constructs this as ordinary serializable OntoMath data. The same operation can describe an unrelated map district; neither the channel nor the field needs a control category.

**Opt-in and invalid input.** No region means the exact old rectangle behavior. A present wrong type, null field, procedural field, failed/denied read, expired cell, invalid mathematics or nonpositive/nonfinite size excludes that candidate rather than falling back to its rectangle. Removing the authored slot restores legacy behavior. A global denial of region reads excludes opted-in targets while rectangles without that Property remain eligible. Region reads use PropertyPath/TransferPolicy with the pointing Person as actor. The adapter grants no authority and writes no control Property.

**Legible refusal.** Read-only `@interaction-channel.regionRefusedId` and `regionRefusal` identify the last invalid in-bounds candidate examined in that observation. They notify on changes and clear when none is refused. They are not a world-wide validation inventory. Outside bounds, negative-priority candidates, valid excluded points and undefined domains need not produce a refusal. Existing active-drag capture bypasses region revalidation; its diagnostic can therefore be empty while a held target's region has become invalid.

**Arbitration and gestures.** Membership is checked before the existing priority comparison, equal-priority last-entry rule and 3D comparison. None of those comparisons changes. Existing left-drag capture and its priority stay unchanged. A press without drag that loses eligibility before release releases the original target and does not click the newly exposed one. A captured drag continues across movement or region invalidation and releases the original. Keyboard focus and key dispatch retain their existing behavior.

## Executed evidence

The production Release `earthcall_webgpu` built successfully. Seven focused targets built and passed: `interaction_region_test` (**42/42**), `interaction_channel_test`, `interaction_robustness_test`, `shape2d_test`, `channel_paths_test`, `no_black_box_test` and `control_patterns_test`. The new CPU witness checks an independently computed 225-point ring oracle, hole/corner pass-through, boundaries, priority ties, 3D arbitration, translation, resizing, in-place field edits, typed-codec round-trip, invalid input, denied reads, global-denial legacy behavior, nested records, capture/release and keyboard focus. Registration tests were run with desktop access where required.

The [native probe](../../scratch/probes/interaction_region_native.py) links the built production WebGPU Engine objects with a test-only entry point. It creates a fresh temporary store from an emptied checkout LawLine fixture, writes only its disposable `zones/LawLine/zone.json` and `persons/Zach.json`, creates two runtime controls and two click Laws, and records their fixture Person as the Laws' author. No human private key is used. No inhabited room, save, installed application or launcher is changed. The probe stops its own WebSocket server immediately after initialization. The copied fixture can report unresolved vocabulary Relations because its original Laws were deliberately omitted; none of the tested click Laws depends on them.

**18/18 native checks passed.** A genuinely focused, visible Cocoa/Metal window uses live GLFW cursor coordinates. GLFW's `_glfwInputMouseClick` test seam changes its polled button state and invokes the installed Engine callback; actual Engine ticks perform selection, events and the two authored click actions. A rapid click through the hole increments the lower control, a click on the band increments the upper, and an empty corner reaches the lower. Native reflow, active drag, invalidation during capture, release and opt-out are exercised. This is injected native input, not physical-hand acceptance or a headless window.

The Engine recorder saved a fresh **2560 × 1440** viewport. Independent PNG sampling confirmed blue beneath the hole and orange on the band. [Capture](NATIVE_2D_INTERACTION_REGION_2026-12-26.png) · [machine-readable result and source hashes](NATIVE_2D_INTERACTION_REGION_2026-12-26.json). Raw run logs and focused-test output are retained in `scratch/verification/interaction-region-2026-12-26/`; the temporary run root is recorded in the JSON.

![Native ring above the blue control](NATIVE_2D_INTERACTION_REGION_2026-12-26.png)

## Cost and limits

There is no JSON serialization, geometry generation, world sweep, per-pixel Law or retained membership cache on the pointer path. Legacy controls take an authored-slot existence check. Only broad-bound survivors with an opted-in region perform a checked Property read, local type admission and one point evaluation. Avoiding a cache keeps in-place AST edits, cell rebinding and permission changes immediately effective. Work grows with the supplied mathematical expression; this is not a proof of bounded latency for arbitrarily large authored trees.

The final CPU report measured **0.679 µs/observe** for rectangles and **1.714 µs/observe** with the ring, over 10,000 warmed observations of two overlapping controls. Report-only native ABBA samples used the same two controls, pointer and rendered pixels, 2,000 `step()` calls per arm and 30 full Engine frames per arm:

| Arm | Region | Native input µs/step | Engine ms/frame |
|---|---|---:|---:|
| A1 | absent | 1.485 | 15.518 |
| B1 | annulus | 6.300 | 15.389 |
| B2 | annulus | 7.247 | 15.329 |
| A2 | absent | 5.330 | 15.395 |

The drift prevents a clean performance delta. This establishes small observed absolute input costs in this fixture, not a frame-rate gain, GPU cost, or inhabited Garden Room latency result. The production Garden Room host uses this same Engine/InteractionChannel route, but its inhabited controls have not been opted in and its prepared executables must be rebuilt to consume new app objects. No existing room should visibly change merely from this opt-in addition.

Reproduce after the normal app build:

```sh
cmake --build build --target earthcall_webgpu interaction_region_test interaction_channel_test interaction_robustness_test shape2d_test channel_paths_test no_black_box_test control_patterns_test -j8
ctest --test-dir build -R '^(interaction_region_test|interaction_channel_test|interaction_robustness_test|shape2d_test|channel_paths_test|no_black_box_test|control_patterns_test)$' --output-on-failure
python3 scratch/probes/interaction_region_native.py
# Add --hold to keep the disposable window open for a physical hand trial.
```

Run native acquisition with desktop access. The sandboxed probe stalled at macOS service acquisition and was terminated; the first desktop harness failed real focus and capture checks before explicit NSApplication activation was added. Neither run is counted as passing evidence. The final focused native witness needs no system screenshot permission and changes no volume or audio setting.

Remaining work: Person acceptance of a deliberately opted-in control, inhabited-room performance comparison, sustained large-expression admission/cost controls, arbitrary Formation reflow and replacing the temporary eligibility adapter with general authored pre-arbitration behavior. CPU double membership and GPU float visual edges can differ at boundaries; no automatic visual/hit equivalence is claimed. See the [Person check](../Agenda/Tasks/For%20Zach/Person%20Verification%20List.md#native-authored-hit-regions) before calling this accepted for ordinary use.

*Codex / GPT-6 / session `01a2b46a-b608-7d02-8ce3-8ea91a63df7d` / 2026-12-26T15:23:00-08:00 PST. Commissioned by Zach through Astra; implementation and verification by Codex.*
