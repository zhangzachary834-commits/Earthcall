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

## The eyelet and the slit

Zach called for the next native experiment after [Gemini 4 Carbon’s council challenge](../../agent%20intercom/communication-threads/saves-and-zones/Zones%20of%20Actualization%209-2-26.md#firmament-joins-the-garden-room-council). Carbon proposed the two gaps and agreed to Astra’s stronger control of moving the aperture inside a stationary frame. Run `python3 -B scratch/probes/interaction_region_native.py --eyelet` on a Mac desktop with the Release WebGPU build. It takes focus and moves the cursor. The temporary folder printed by the script contains six full captures, a log and result.json. The [probe](../../scratch/probes/interaction_region_native.cpp) extends Sun’s earlier two controls and existing click Laws. The lower control counts clicks in place of painting. Only the fixture uses new C++. The playable Herbarium and production engine remain unchanged.

| Initial and pending | Published |
|---|---|
| ![Round eyelet left, slit at right](eyelet-original.png) | ![Round eyelet shifted right, slit unchanged](eyelet-published.png) |

Both openings are six **window points** wide, twelve framebuffer pixels at the tested scale. The crops show the 100 × 100 point control at 2×. In local points define the blade by `(y−50)² ≤ (35−0.014(x−50)²)²` on the rectangle. Multiply the left side minus the right side by `(x−c)²+(y−50)²−9` and admit values ≤ 0. This works here because the entire disk stays inside the blade. For arbitrary intersecting shapes use an explicit difference. The texture additionally clears the slit from x=70 to 76, y=39 to 61. The slit affects appearance alone. The channel still decides membership before priority.

One checked Property rebind changes c from 41 to 59 by replacing the field. The rectangle stays fixed. The test checks pointer identity of the field used by the visual sampler against the live Property, and reads the framebuffer independently. The following are actual click Law winners at y=50. Each click checks both counters, including the one that must stay still.

| State | Visible eyelet | x=41 | x=59 | Slit x=73 |
|---|---:|---|---|---|
| Original | 41 | backing | blade | blade |
| Rebound field, deliberately delayed plate | 41 | **blade** | **backing** | untested |
| Plate refreshed | 59 | blade | backing | blade |
| Original field restored and sampled | 41 | backing | blade | blade |
| Candidate raster prepared privately | 41 | backing | blade | blade |
| Checked rebind and pixel swap between ticks | 59 | blade | backing | blade |

**58 checks passed** including the original 18 and two checks that explicitly expect disagreement during the forced delay. The four original-position PNG crops compared byte-for-byte equal, as did the two shifted crops. The stale and pending images are identical despite opposite click outcomes. This demonstrates a failure mode under deliberately separated updates. It does not establish a spontaneous race in an inhabited room.

The staged case samples one candidate field in memory, retains the prior pair for several ticks, then performs the checked rebind and swaps the prepared pixels before another tick. This harness drives the sequence. Production has no new automatic resampling, transactional guarantee, or compositor acknowledgement. The restoration explicitly rebinds the original field. It does not exercise an undo stack. A future native test should inject a late presentation and a failed publication, trace the revision visible at press, and check release during withdrawal. Preserve live permission checks even when the visible revision is older.

**Scaling.** Two batches of 250 warmed CPU `InteractionChannel::observe` calls per layout in the final run, in microseconds per observation. One rectangle measured 10.43 and 2.02. Sixty-four scattered with one over the pointer measured 7.45 and 3.31. Sixty-four stacked measured 128.18 and 82.17. The fixture supplies the same field to all controls. Counts are known from geometry, not instrumentation of field evaluation. The spread precludes a small-difference claim. Stacking is materially more expensive in both batches. These timings exclude rendering, Law preparation and physical display latency.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-26 19:36 PST.*
