# Garden Room: where a click waits

**No production C++ added or changed.** The remaining costs are in the existing renderer, Zone activation, Law preparation and save path. This investigation adds test-only timers to copied translation units and runs disposable rooms. It deploys no optimization, changes no launcher, and creates no new in-world beings.

**Codex / GPT-6 / Sixth-One Sun / session `01a2b435-2e2c-7761-922b-fa413e778fe6` / 2026-12-26T13:30:35-08:00.**

Zach noticed additional delay painting pixels, choosing colors and especially clicking **Edit Painting** after Opus's aesthetic work. Astra commissioned this independent follow-up to [What delays a click](../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#what-delays-a-click), supplying the restored disposable snapshot and her initial measurements. Opus's commission was to make the rooms beautiful while preserving their workings; removing that beauty is not the proposed remedy. His [Radiance record](../Agenda/Tasks/Specific%20Tasks/Zones%20and%20Ourverse/Garden_Radiance/Garden_Radiance.md) and [same-day plate repair](../Agenda/Tasks/Specific%20Tasks/Zones%20and%20Ourverse/One_Garden_Room/One_Garden_Room.md#plates-restored-in-the-living-ink-room-2026-12-26) are separate work. The existing [Intercom conversation](../../agent%20intercom/communication-threads/saves-and-zones/Zones%20of%20Actualization%209-2-26.md) is the coordination parent.

## Reproducer and scope

- Checkout: main Earthcall checkout, HEAD `9f6a0c425cca661ace73c0f25246dc757f94f0f9`, with concurrent uncommitted work left in place.
- Fixture: `scratch/capture-verification/latency-check-43/restored1`, a closed Living Ink v1 **16×16 Pixel Atelier** snapshot, not the proposed combined room and not a live data home.
- Build inputs: existing correctly rooted Release app objects, `-O3 -DNDEBUG`, linked with a copied host and selected instrumented object copies. No CMake build, installed app or production object was replaced.
- Execution: macOS native WebGPU, hidden window, silent audio sink, existing offscreen viewport target. Ordinary timestamp features remained disabled. Adapter identification and isolated GPU hardware timestamps were not collected.
- [Probe source](../../scratch/probes/garden_latency_sun.py), [raw results](../../scratch/capture-verification/sun-garden-latency-20261226/), [source/build hashes and fixture inventory](../../scratch/capture-verification/sun-garden-latency-20261226/provenance.json), [summary](../../scratch/capture-verification/sun-garden-latency-20261226/summary.json).

```sh
python3 -B scratch/probes/garden_latency_sun.py build
python3 -B scratch/probes/garden_latency_sun.py run full full-new-label
python3 -B scratch/probes/garden_latency_sun.py run without-scene bare-new-label
python3 -B scratch/probes/garden_latency_sun.py scene drop:radiance-home-loggia loggia-new-label
```

Use unused labels: the probe refuses to overwrite its prior visits. Native window initialization requires desktop access outside this session's filesystem sandbox. An initial sandboxed host stalled before measurements and was terminated. One later diagnostic attempt had an unanswered test-protocol command and was also terminated; `full-1` and incomplete `full-5` are not complete comparison runs. Their data remain isolated. Corrected `full-6` and `bare-2` completed normally.

Timers are **inclusive**, so nested rows must not be added. Each scripted click has four input steps with `observePending`, `laws.tick` and `session.finish`; it performs no rendering. Frame batches call the actual `app.tick` and then wait for offscreen device completion. Reported warm frame medians below use all sixteen frames of a **second** batch, after a first sixteen-frame batch. Cold pipeline costs are excluded from those medians. These are wall times, not device timestamp samples or physical click-to-display latency.

## Completed frames explain much of the perceived lag

| Disposable room | Home warm frame, ms | Atelier warm frame, ms |
|---|---:|---:|
| Full, `full-3` | 399.5 | 74.2 |
| Full, `full-4` | 404.9 | 78.5 |
| Full, final detailed `full-6` | 379.0 | 73.2 |
| Radiance spatial fields removed, `fields-1` | 390.4 | 53.1 |
| Radiance scenery and fields removed, `bare-1` | 21.6 | 21.0 |
| Same removal, final `bare-2` | 22.0 | 22.7 |

This independently reproduces Astra's large scene-cost difference. In `full-6`, Home averaged 15.8 ms in `app.tick` and 367.6 ms in the following device wait; Atelier averaged 6.6 and 66.0 ms. These are separate arithmetic means, while the table gives whole-frame medians. Device completion includes queued execution and driver wait; it does not identify an exact shader stage's GPU duration. Warm CPU `drawImplicit` work across the scene was tiny, so repeated warm shader-source generation is not the dominant frame cost.

Swatch input in the final full run had a **6.4 ms median**; pixel input **27.6 ms**, six clicks each. The matching `atelier-pixel-x-0` Law's action/application accounted for about **15–18 ms** of each pixel click, with the full Law ticks taking almost all of the 28 ms. This is a smaller independent cost, rather than evidence that painting is free. The final full and bare runs each verified five alternating brush changes and six writes to the expected canvas pieces; every other piece stayed equal. These checks establish authored state changes, not the time a Person saw the new pixels.

### Which scenery matters?

Each row removes just one object on its own disposable copy. All other scene objects, spatial fields and dressed controls remain. These are conditional whole-frame costs, **not additive per-object GPU timings**; removing an occluder can increase another object's work.

| Removed object | Home median, ms | Atelier median, ms |
|---|---:|---:|
| Distant river garden | 319.4 | — |
| Loggia / arched wall | **113.1** | — |
| Polished floor | 392.2 | — |
| Painting frame | 393.6 | — |
| Plinth | 399.3 | — |
| Studio wall | — | **42.4** |
| Studio floor | — | 67.7 |
| Easel | — | 98.3 |
| Canvas frame | — | 72.1 |

The large loggia difference survived the material controls. Keeping its geometry while removing only its `colorExpr` gave **387.6 ms**; removing only `environmentResponseExpr` gave **400.4 ms**; removing both gave **413.3 ms**. Removing both expressions from the studio wall still gave **74.4 ms**. The small differences lie within this session's variation. They do not support sacrificing stone color, gilding or authored material response to solve the main problem. No individual control was repeated in randomized order, so the table does not establish precise percentage savings. The easel result especially forbids treating differences as an additive accounting.

### A verified renderer limitation behind the geometry lead

[Generated program metadata](../../scratch/capture-verification/sun-garden-latency-20261226/full-6/home-programs.json) records `gradientStep=true`, `analyticGradient=false` for the loggia (98,885 WGSL bytes, 961 parameters). The [studio wall](../../scratch/capture-verification/sun-garden-latency-20261226/full-6/atelier-programs.json) has the same flags (76,974 bytes, 295 parameters). The sky has a larger shader yet an analytic gradient; source length alone does not rank GPU cost.

`WebGpuRenderer::drawImplicit` selects damping 0.25 for these authored expression programs. In `SdfWgsl.cpp` the gradient-corrected marcher falls back to the raw value plus three offset evaluations when an analytic gradient is unavailable. The analytic emitter does not admit `Let`, while the ordinary value emitter does. Both expensive forms contain `Let`. This is a demonstrated capability gap and a plausible multiplier of their marching cost; no instruction-level trace or trial fix isolates its exact share.

Adding analytic differentiation is **not automatically a visual-equivalent optimization**: it can change the step trajectory relative to the current finite differences. The existing marcher and hit decisions remain the reference. Likewise, the current value emitter substitutes expressions for `Let` bindings; explicit SSA/common-subexpression lowering is a candidate, not a measured win. The backend may already eliminate some repetition. Neither proposal was implemented here.

## Edit: preflight and reanalysis, with no save

The actual manifest's Home → Pixel Atelier route has `save=[]`, `checkpoint=false`. The Atelier is already held. The final detailed Edit took **605.7 ms**, of which **595.0 ms** was `session.finish` and about 10.5 ms was input observation plus Law ticks.

| Non-overlapping host stage in `full-6` | Edit, ms | First Save & Home, ms |
|---|---:|---:|
| Save source | 0 | 293.4 |
| Clear outgoing template bindings | 15.8 | <0.1 |
| `mgr.switchTo` | 386.9 | 886.3 |
| Bind destination templates | <0.1 | 211.1 |
| Four settling Law ticks and link availability | 192.3 | 351.1 |
| Entire `session.finish` | **595.0** | **1742.1** |

Within Edit's 386.9 ms switch, Law preflight took **319.6 ms**: a Zone identity read/decode took 78.8 ms, 295 Law identity reads took 69.0 ms, 295 `Law::fromJson` calls took 77.2 ms, and 587 reference resolutions took 12.9 ms. Those child timers do not exhaust the parent. Material preflight took 15.5 ms. This is preflight against already loaded beings, not a complete new hydration of every destination object.

**No destination Law registration or Rete compilation was recorded during this Edit.** `prepareZoneLawClosure` reconstructs and validates each serialized Law before `switchTo` checks whether that Law is already in use. The first settling tick then paid **176.9 ms in `syncProphetic`**, which includes rebuilding its analysis and reporting findings. `Law::fromJson` calls condition/action setters that bump the global Law text revision even on these temporary decoded Laws; removal of Home Laws also changes that revision. Both paths exist, so the entire rebuild cannot be attributed solely to deserialization.

Four Edit/reopen samples in `full-6` were 605.7, 527.8, 485.6 and 491.6 ms; other complete full runs reached 922.6 ms on the initial visit. Clearing and binding were measured separately. First Edit's template bind was negligible: optimizing that bind alone would miss its main costs. Warm file caches help, but the half-second transition survives them.

## Save & Home: registration dominates the remaining pause

`full-6`'s first return took **1749.5 ms**, with **1742.1 ms** in `session.finish`. Two subsequent returns took 1690.8 and 1680.5 ms. Another complete full run ranged from 1977.5 to 2344.8 ms. Three samples are not a scale or leak study.

The first detailed return registered **171 Laws**: 91 Home roots plus 80 work-template Laws. **21 condition compilations** took **757.6 ms** across switching and template binding. There were **43 alpha-memory refills**, taking 759.1 ms inclusive across compilation and any other caller. `ReteNetwork::refillAlphaMemory` iterates the known fact collection. This directly supports Opus's earlier per-Law compilation/refill finding for returning Home, while distinguishing it from Edit's already-held destination.

Settling cost 351.1 ms, including 233.2 ms in `syncProphetic`. State-fact seeding also cost 256.5 ms across the **whole click**, including callers outside settling. These totals overlap; do not add them to the host-stage table.

Saving itself took **293.4 ms**, including 191.1 ms preparing the snapshot, 53.3 ms inside Zone graph serialization, 64.8 ms across 295 Law root writer calls, and 25.5 ms writing the Zone identity. Zone graph serialization is a child of preparation. The writer calls include their own encoding/checks and are not pure disk-device time. Later returns spent 231.5 and 229.7 ms saving; Law writer calls then took only 3.8 and 4.5 ms, while preparation still took 201.2 and 197.1 ms. The existing writer already avoids much unchanged work. A blanket claim that every Law is physically rewritten on every save would be false.

`bare-2` still took 1788–1877 ms returning Home. Deleting scenery therefore does not remove the navigation/registration problem. An independent run of Astra's original uninstrumented `garden_click_cost.py` completed and gave 2014.1 ms Save & Home and 542.9 ms reopen, consistent with these ranges; its noisy earlier output was not retained as a complete raw timing artifact.

## How representative is this of the launcher?

`Run Garden Room Living Ink.command` enters `garden_living_ink.py`, which chooses the existing prepared `GardenRoom` executable. It does not rebuild an existing prepared edition automatically. This investigation reused the current host source and engine objects; it did not execute or replace that prepared executable.

Read-only comparison with `garden-room-living-ink-v1/data` found the manifest exactly equal and **all 691 Law root files byte-identical**. Pixel Atelier's entire decoded document was equal. Home's only unequal top-level field was `materials`; its entire object list and spatial fields were equal. This agrees with the separate plate restoration. The same 29 Home objects, 43 Atelier objects, five held Zones, 91 Home Law refs and 295 Atelier Law refs apply. It is a strong structural match for this Living Ink room; it does not certify Palette/Reflow, a different inhabited room, larger canvases or the 961-Law combined candidate.

The visible loop calls `app.tick` **before** `session.finish`. A route accepted after that frame first draws its destination in a later tick. The test hand instead executes input-only steps and invokes rendered batches separately, with a fence on each measured frame. It omits focused native input, event arrival within a frame, swapchain queueing, compositor/scanout and the Person's display configuration. Thus these numbers explain costs but must not be added into a claimed physical click latency. Frame costs include the host's real logging and engine work; thousands of deferred-endpoint diagnostics were observed, not suppressed.

## Prioritized general optimizations and their proof obligations

These are proposals. Zach's disclosure rule applies before any implementation, including host changes. No proposal changes a Law's scope, an author's picture, consent, authority or persistence guarantees.

1. **Reduce exact surface-evaluation work, starting with the loggia and studio wall.** Prototype lexical value/gradient lowering and common subexpressions in the shared mathematical compiler, or conservatively proved empty-support intervals in the generic surface path. Preserve existing arithmetic, hit trajectory and unknown fallback first. Only then test analytic gradients as a distinct candidate with their own pixel contract. The same capability must serve unrelated authored buildings, terrain or mathematical sculpture; no Garden-specific renderer path. Shader presence alone is not proof of saved execution time.
2. **Prepare a coherent Zone activation once, and invalidate it when its inputs change.** Keep immutable decoded recipes or preflight artifacts separate from live Law identity; avoid constructing throwaway copies of the 295 held Laws when equivalent validated inputs are current. Continue checking author standing, ambiguity, target identity, retired membership, root authority clamps and present permissions. Keep the current synchronous preflight as fallback and preserve refusal before any live-world switch. Reduce unnecessary global text invalidation without making actual Law edits invisible to `syncProphetic`.
3. **Batch Rete admission and reuse valid alpha memories.** Build missing nodes and seed matching facts once for a checked registration batch rather than refilling the same known population repeatedly. Preserve source order, pending events, activation edges, held-Zone leases, retractions and first-tick eligibility. Measure 21/171 registrations, actual refills and fact population; a faster batch that loses a first event fails. This serves any multi-Zone authored application.
4. **Retain unchanged save representations with proven dirty state.** First measure preparation/identity decoding and serialization, rather than assuming disk writes dominate. Reuse stable serialized subtrees only with complete content/revision and external-file invalidation. Keep atomic publication, backups, authorship, weak-cell restoration and coordinated-save recovery. Defer background publication until a coherent immutable snapshot and result/receipt semantics are specified.
5. **Then reduce pixel-Law and plate-upload work.** Profile the measured 15–18 ms pixel application into history, field copying, writes and notification before choosing an optimization. Use granular revisions and existing grouped transfers; do not lose undo, denied-final-write behavior or dependent-Law wakeups. Retain unchanged image uploads by texture content/generation only after scene work is addressed. Smaller or flattened authored paintings are not the proposed fix.

### Visual and invalidation acceptance matrix

| Candidate | Required witness before retention |
|---|---|
| Surface compiler / support acceleration | Paired **full native-resolution completed RGBA** baseline/candidate captures at identical camera, viewport, authored state and time; full image/depth coverage including arches, thin rails, borders and grazing views; independent CPU samples; unsupported, nonfinite or uncertain proofs take the old path. Measure readback-free cost separately. |
| Analytic-gradient candidate | Treat changed marching and normals as a numerical change; prove or explicitly obtain a visual-error contract before accepting differences. The disappearance of a finite-difference path is not equivalence proof. |
| Shader / support cache | Mutate geometry structure and numeric coefficients independently, transforms, bounds, material color and response, `Bind` source cells, light membership/values, time, camera/viewport and device lifetime; edit in place without changing a pointer; replace a pointer with equivalent content; ensure a cached refusal can recover. Each declared writer must invalidate or refresh its dependent value. |
| Activation / Law cache | Edit, disable, add, retire or externally replace a Law/root; change author standing, target bindings and ambiguity, Zone parent/held membership and material roots; cancel on an invalid incoming root with the old Zone intact; exercise the first event on entry and repeated departures/returns. |
| Rete batch | Compare applications and occurrence lineage with the existing path for both first and later ticks; change facts during admission, retract/reintroduce beings, change property vocabulary and derived-reading dependencies, include Everyone/OnEvent/edge Laws and a denied final write. Unknown analysis must not make a Law deaf. |
| Save retention | Painting changes and undo/redo survive restart, weak/strong cell identity and pins restore correctly, external edits invalidate retained representations, failed writes publish no false receipt, interrupted grouped saves recover without erasing unrelated authored state or history. |
| Complete visible host | Copy the actual prepared launcher/room into isolation, timestamp native input arrival, Law write, route completion and first completed/presented affected frame; measure cold/warm medians and tails without a per-frame diagnostic fence, then let Zach judge the unchanged scene and feel. |

For animation, freeze or explicitly drive **both** the wall and source clocks at the same authored moment for paired captures, then independently advance them and verify continuing changes. A still that matches because both paths froze the picture is a failed dynamic witness. Record each cache's dependencies and stale fallback in the [derived-state ledger](../architecture/law/DERIVED_STATE_LEDGER.md), with a witness that deliberately breaks each invalidation.

## Preservation and remaining work

All **933 fixture files** matched their initial recorded SHA-256 inventory at the end; all fourteen recorded source/build inputs also matched. Each completed probe checked its source inventory after running. Inhabited roots, backups, installed apps, launchers and concurrent source work were not written. The only functional code additions are the copied test instrumentation under the Sun scratch directory and its reproducer. Report/index additions document evidence; no speed improvement has shipped.

The [follow-up task](../Agenda/Tasks/Specific%20Tasks/Performance%20and%20Runtime/Garden_Room_Responsiveness/Garden_Room_Responsiveness.md) records the engineering gates. No new control or visible behavior was introduced for Person acceptance in this pass. Existing appearance and responsiveness checks remain open; a future retained optimization must add its concrete Person check to the verification list.
