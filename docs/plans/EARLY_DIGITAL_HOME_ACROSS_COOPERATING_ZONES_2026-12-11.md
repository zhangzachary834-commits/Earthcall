# A working digital Home across cooperating Zones

**Implementation plan · December 11, 2026 · Proposed.** This continues [Zach’s inhabitation programme](../Agenda/Tasks/Specific%20Tasks/Zones%20and%20Ourverse/Make_the_Earth_Inhabitable/Make_the_Earth_Inhabitable.md#12-programme-exit-criterion--a-day-in-earthcall) and the [authored active-Zone plan](AUTHORED_ACTIVE_ZONE_ORDERING_AND_CONTAINMENT_IMPLEMENTATION_PLAN_2026-11-25.md#4-incremental-implementation-sequence). [Person acceptance walk](../Agenda/Tasks/For%20Zach/Person%20Verification%20List.md#early-digital-home-across-cooperating-zones).

Zach wants the existing chess worlds, art editors, 3D tools and scattered experiments to become useful together while authority work continues. He requires preservation of existing functions, visuals, artifacts and authorship. He distinguishes authored residence and plural containment from the selected view, and asks us to establish the shape of jurisdiction before judging conflicts. The activities below, their controls, the choice of a first shared swatch and the order of delivery are Sixth-Three’s proposals. They confer no permission to migrate an inhabited save.

## What Zach can do when this works

Pick a color in BasicPixelChanger and choose **Share this swatch**. Return Home and see that color. Open Shape Garden, choose **Use Home swatch**, make a torus and **Show at Home**. Change the swatch to gold in the editor. The Home swatch and the Garden’s linked preview turn gold. The first torus keeps its original color. Make a second solid and it comes out gold. From Home, select the first torus and reopen that exact object in its workshop. Quit the process, come back tomorrow, edit it and see the result at Home.

This is the first useful release. The wider milestone adds painting and music with the same swatch, a retained editable picture, and one chess study reached from both boards. A Person can find and return from other workshops without starting all their programs. The Home can be presented as a 2D collection, a 3D space, or both. Its role comes from the Person’s authored relationships to the work.

## What the current saves change

Read-only inspection on main `sync-from-earthcall-main` at `c391b1ab1` found **59 Zone directories and two Home directories** under the standard app data home. Directory counts say nothing about successful activation. I inspected selected JSON and length-checked MessagePack `MigrationRoot` payloads. These observations describe stored records, before any live identity resolution or engine boot. Recheck on the implementation checkout and actual data root.

| Evidence | Consequence for the first build |
|---|---|
| Both `Home` and `Home_of_Zach` have primary flags, legacy owner text `Zach` and no `owned-by` occurrence in their stored Formation Relations. Their preferred records contain 104 and 0 world Objects respectively. | Exercise [Home resolution](../../src/ZonesOfEarth/ZoneManager.cpp) for the authenticated Person, including ledger evidence. Preserve both. Population and spelling cannot select a primary. Allow an explicit authorized visit to a particular dwelling independently of designating the primary. |
| [SaveSystem](../../src/Singularity/Storage/SaveSystem.cpp) resolves identity siblings in `.ecsave`, `.ecform`, `.json` order. Chess has 69 Law references in both inspected siblings. Its preferred `.ecform` has **61** Objects including `object-1006`, versus **60** in JSON. Chess2D has 19 Law references. There is no `chess-study-record` directory. | Read the preferred identity through the production resolver. Preserve the additional Object without assigning meaning to it. The [earlier isolated study](../Agenda/Tasks/Specific%20Tasks/Zones%20and%20Ourverse/Cross_Zone_Chess_Study/Cross_Zone_Chess_Study.md) assumes JSON inputs. Adapt its intake before using it against current copies. Never remove a preferred sibling to make a fixture pass. |
| BasicPixelChanger has seven Law references including the picker. ShapeGarden has 28. SynthesisStudio.LivingInstrument has 70. The separate SynthesisStudio JSON has 229 world Objects and no top-level Law references. | Compare both Studios independently at boot. Use LivingInstrument for the first ink experiment and retain the other Studio as a separate work. A shared display name or a zero reference count cannot settle behavior. |
| The [pixel atelier](../Agenda/Tasks/Specific%20Tasks/Rendering%20and%20OntoMath/Law_Line_Pixel_Art_Editor/Law_Line_Pixel_Art_Editor.md) was personally tried by Zach. Its program stores `my.atelier.canvas` on the Person. [PersonDatabase](../../src/Person/PersonDatabase.cpp) calls the [profile serializer](../../src/Singularity/Storage/Serialization/Person/PersonSerialization.cpp), which writes identity, labels, motion and Body without the dynamic canvas. | Prove the actual artwork path with a fresh process. Check for existing installed Laws and work before installation. A saved program or a viewport PNG cannot reconstruct an editable document by itself. |
| [ZoneManager](../../src/ZonesOfEarth/ZoneManager.cpp) can hold several Law closures. The [Terminal](../../src/Singularity/Terminal/TerminalChannel.cpp) uses a separate holder. [Person residence](../../src/ZonesOfEarth/ZoneBounds.cpp) still reads the selected index. | Reuse the lifecycle operations. Supply a Person-facing authored request and observe actual activation. Keep Terminal routing independent. A view change must not supply a location fact to any new Home Law. |

## What stays the same across views

Use the existing Singular, Property, Relation, Formation and Law vocabulary. Names below describe the proposed fixture. Authors may change them. Resolve an individual through its authorized scope and stable identity, then resolve the Property on that bearer. Keep names, paths, live cell handles and saved identities distinct.

| Work | Durable source and relation | Semantics visible to the Person |
|---|---|---|
| Home collection | The chosen Home holds authored Relations to activities and exhibited works. Save local placement, label and ordering on Home-owned display settings. | **Show at Home** adds a reference. **Remove from Home** withdraws the exhibition and retains the work, its provenance and Relation history. **Open original** resolves the same source. |
| Swatch | In the isolated fixture, one new non-spatial Object in a small companion Zone bears a typed RGB Property. Home and tool participants relate to that one Singular. An editor handle shares the cell. Previews use checked weak observations. | **Share this swatch** deliberately writes the chosen color. **Use Home swatch** follows changes for future work. Choosing a local color breaks that tool’s link. No write through a weak preview. |
| Solid | Shape Garden keeps the original generated Object, field, transform and Material references. A Home exhibit derives a view and uses its own placement. | Creation copies the chosen color once. Recoloring that Object deliberately updates the exhibit. Moving its Home display leaves workshop coordinates intact. |
| Artwork | Preserve the editable source, including its native typed values. A Home view derives only the authored picture region. | Changing a pixel updates the view. A deliberate **Keep a copy** would create a separate work with provenance. A preview cannot substitute for a copy. |
| Chess | One distinct study record owns published position data and annotations. Each board retains its game and visual presentation. | **Publish study** takes a snapshot. Notes are shared. Moving a piece later leaves the study unchanged until another publication. |

A Property remains a predicate. The swatch Object gives the sharing a bearer. In particular, an artwork, a preview and the act of choosing ink have different lifetimes. A tool may stop receiving input while the work it produced remains available.

## Build the first release

### 1. Reproduce the actual starting point

- Prepare an isolated root from lossless copies of the chosen identities, their competing siblings and required Law, Material, Relation and identity dependencies. Use the normal resolver and a test Person for synthetic ownership cases. Keep private signing material out of fixtures. Record source hashes, selected identities, authors, dependency errors and the checkout. Run the installer against the copy twice, then against a copy with an unrelated Person edit.
- Boot each activity alone. Record one real action, appearance, object identities, Law effects and save/reopen behavior. For Home exercise zero, one and two authorized matches, an unproven legacy name, and a name collision. Distinguish the stored duplicate-primary evidence from actual runtime ambiguity. Refuse automatic selection on ambiguity and preserve the ordinary recovery route. Use a clearly chosen synthetic Home to progress independently.
- Reproduce the [Craft Commons lifetime failure](../Agenda/Tasks/Specific%20Tasks/Zones%20and%20Ourverse/Cross_Zone_Craft_Commons/Cross_Zone_Craft_Commons.md) against current main with the original witness ported into isolation. Exercise shared Material replacement, endpoint destruction, unload and same-identifier reload on this release’s own path. A stale endpoint blocks affected routes. Keep unrelated work moving.

**Exit** — a reproducible starting state and a per-activity comparison the integration can fail. A missing source remains visible as unavailable. Never replace it from a frozen seed.

### 2. Prove the swatch survives before building the controls

Create a tiny isolated Home, companion and two readers using the same production save and Law routes as the real activities. Start with one checked share and one weak observer. Compare against [Confluence Court](../Agenda/Tasks/Specific%20Tasks/Zones%20and%20Ourverse/Confluence_Court/Confluence_Court.md), which keeps its durable aliases together. Independent files can hydrate distinct cells with equal serialized keys.

1. Load the canonical bearer and resolve each declared participant. Validate the authorized source, destination, component, access mode and current lifetime. Reject missing or ambiguous bindings. Keep consumers unavailable until their required reads and bindings succeed.
2. Exercise a write through each admitted editing route. Check canonical identity and cell equality, exactly one resulting transition for one change, observer refusal on write, and independence of an equal-valued copy. Trigger a denial midway through binding. A final `bound=true` action cannot certify preceding actions.
3. Release one reader, reopen it, release all readers, then unload and recreate the source with the same label. Check that no retired handle reaches the replacement. Reacquire by declared identity and recheck authority. Deliberately change load order and add a colliding name.
4. Save through [native Zone persistence](../../src/ZonesOfEarth/ZoneNativePersistence.cpp), quit and start another process with no helper reissuing binding commands. Restored declarations must drive reattachment. Change the swatch from the returning editor and observe the other reader. Prevent a restored local default from writing over the saved source.

**Exit** — a Law reaches a shared Singular through two Zone contexts and changes a Property also reached through a distinct Singular. The cold restart proves the second edit still propagates.

### 3. Make opening and returning reliable

Author a Home collection with **Open**, **Return Home** and **Resume work**. Each entry identifies its subject, the requested presentation, required activity and the intended work when applicable. A separate list exposes technical demonstrations on demand. Listing a Zone cannot acquire its Laws, admit its input, or demand a live preview. Preserve working bootstrap controls as recovery paths.

| Transition | Required behavior | Break it on purpose |
|---|---|---|
| Request → prepare | Resolve the chosen entry, lawful operation, exact dependencies and return destination. Preflight before releasing current work. Distinguish loading a source for reading from activating its entire program. | Remove a Material or Law. Prior work remains usable. No partial new view claims input. |
| Prepare → present | Acquire each needed hold for its real requester. Bind and validate before exposing new consumers. Publish the new display and input eligibility coherently at a defined processing boundary. | Fail after a hold succeeds. Release only newly acquired resources and restore the previous usable presentation. Preserve independent Terminal holds. |
| Present → change focus | Route each accepted gesture according to the authored policy in force at its origin. Preserve its target through release or explicitly cancel it on loss of eligibility. | Hold a press while leaving, release over Create, resize, lose focus, reopen. No new creation, stuck drag, hidden click or replayed key. |
| Return → resume | Stop foreground participation, retain requested background work and dirty sources, release unused holds, restore the prior authorized display and reopen by identity. | Close an old tool after a new tool has taken over. Its cleanup cannot erase the new display. Repeated open/return cannot multiply Laws, Objects or event subscriptions. |

**First fixture policy.** One foreground direct drawing surface, a reachable return control, explicitly permitted background readers, and no background editing gestures. The return control may occupy an authored reserved region or use a separate input gesture. Verify it survives the full-screen atelier. Keep the rule local to this composition. Other compositions may combine several surfaces, keys, audio and pointers differently.

[ScreenChannel](../../src/Singularity/Screen/ScreenChannel.cpp) resolves a bound path before the corresponding direct value. [Shape Garden](../../scripts/author_law_line_shape_garden.py) repeatedly binds color and opacity paths. The [atelier](../../scripts/author_law_line_pixel_art.py) writes direct color. Both have cleanup actions. Route participating contributions through one authored choice for the complete color, opacity and time inputs, including their absence. Gate stale writers and cleanup at use. Test both arrival orders with an existing unrelated output. Restoring a previously saved pointer or blindly clearing a channel is unsafe.

Protect the actual input routes. Existing tools may poll `leftDown`, use normalized coordinates or listen to `object-clicked`. Suppressing only one event leaves the others able to act. Check the press, drag, release, keyboard and capture paths through [Interaction as Law](../architecture/law/INTERACTION_AS_LAW.md) and the [native input audit](../audits/NATIVE_INTERACTION_CHANNEL_AUDIT_2026-11-11.md). Keep raw sensing available under its authorized scope. Express participation through authored conditions and scope. If an old closure cannot coexist, suspend that closure while retaining its work and prove restoration.

**Implementation boundary.** Trace a real authored request all the way to the existing lifecycle operations and its observed result. `holdZoneClosure` brings in Laws and Materials. A read-only exhibit must not quietly start the original workshop. Where a generic observation or act is missing, specify the minimum substrate change, its registered paths and its refusal behavior before adding it. Keep tool names and priority decisions in data. The two temporary memory Laws grant no UI or navigation exception.

### 4. Connect real tools and show an original at Home

- **BasicPixelChanger** supplies the first editing route. Inspect the actual picker’s `selectedColor` and `@basic-pixel-canvas.paintColor`. Add a deliberate publish action without replaying the broad existing Apply action. Preserve ordinary painting, picker targets and Material isolation.
- **Shape Garden** keeps its original geometry, sizes, placements and local colors. Read the selected swatch through the checked route for a linked creation, then copy to the newborn. Identify that newborn from the completed creation under its explicit destination. Several rapid creations must never rely on “last Object” or a generated list position. If its identity cannot be recovered reliably, make the missing creation result the next substrate task.
- **Home** records the exhibit only after the target exists. Use the source’s actual expression, Material and identity through an authorized view. A small first display may show one selected work at a time. Home placement and picking are local to that presentation. Resolve the original for editing. Guard against serializing an inherited or borrowed Object as a second definition. Unavailable sources retain a recoverable link and never fabricate a blank substitute.
- **Exercise the cooperation.** One Law publishes the chosen value, another makes the linked preview respond, a distinct creation copies that value, and Home reads the exhibited work. One Object encountered through two views remains one operand for the same intended application. Two separate requested creations must both occur. Prove no surprise edits to other objects sharing a Material.

**Release check** — perform the opening story end to end through native controls, then again after restart. Retain the original standalone presentation as an option. This demonstrates the first three activities together. Continue to the next section before claiming the broader Home.

## Expand the connected set

### Painting, drawing and music

1. **SynthesisStudio.LivingInstrument** consumes a chosen swatch as ink through the existing `@state.studio.inkR/G/B` inputs. Sample one coherent value per stroke. Check that a rejected component cannot leave a mixed color. Preserve the Studio’s own palettes, note-driven ink, pads and sound when the link is off. For the first fixture, choosing a local ink source exits the link visibly. Test both orderings of note and paint. Existing strokes keep their colors.
2. **Pixel atelier** needs an editable restart witness. First paint a distinctive pattern, close, save through the normal route and reopen in a fresh process. Trace which durable root actually carried it. If the source is volatile, propose a Person-owned artwork Object in an authorized durable store with the typed picture field, reached through an explicit Relation. Preserve any existing Person-held canvas before initialization and keep a comparison copy through migration. Prove exact editable values, one-step history if promised, and a second paint after reload. Never silently move custody or paste the 276-Law program a second time.
3. **Home picture** derives the artwork without editor controls. The current atelier field includes chrome. Test a picture-only mathematical evaluation or an authored picture region with the original layout preserved. A separately exported PNG is a snapshot. The Studio’s stroke objects and the atelier’s typed field can share a color without pretending they support lossless mutual editing.

### Chess and Chess2D

Port the [study authoring and witnesses](../Agenda/Tasks/Specific%20Tasks/Zones%20and%20Ourverse/Cross_Zone_Chess_Study/Cross_Zone_Chess_Study.md) from the active-zone-ordering checkout into an isolated current-main trial. Compare source schemas after production decoding, preserve every original identity, and map only the intended 32 pieces and supported state. No board may acquire the other board’s event closure merely to view a study.

- Allow one original game’s rules to operate at a time in this fixture. Both retain their own progress. Provide explicit **Publish study**, **View in 2D**, **View in 3D** and **Edit note** routes. Build the actual presentations on top of the record. The existing isolated consumer data alone does not draw the study.
- Stage the complete checked snapshot with its source and revision, then expose it as one completed publication. An interrupted, denied or stale publish preserves the previous complete revision. Test a capture, inactive source, missing piece, changed alias and mid-publication denial. Keep notes separate from board publication and verify a note edit through the other route after restart.
- A study may omit legal history, clocks and repetition. Label it accordingly. Resuming one game through both controllers would require a shared rule contract, complete game state and scoped dispatch. Keep that a separate, later feature.

### Other workshops

Use one technical demo to prove the catalog scales beyond the featured tools. Compare “listed”, “opened” and “closed” against its original behavior. Next consider the [atmosphere score](../Agenda/Tasks/Specific%20Tasks/Zones%20and%20Ourverse/Cross_Zone_Atmosphere_Score/Cross_Zone_Atmosphere_Score.md) as an optional preview of one theme interpreted by three scenes. Let the Person audition it before applying any change. Keep the existing demo assets and original scenes accessible independently. Craft generation follows successful lifetime and destination tests.

## Requirements shared by every release

**Save the work where it belongs.** Track the changed sources for each act, including the Person, Home, workshop, companion and authored Laws where applicable. Return from a tool must preserve dirty work. Show what remains unsaved and which save failed. Saving only the selected view cannot stand in for saving all changes. For a new exhibit, first make the referenced work durable, then the reference. If only the first succeeds, retain the original, report the pending exhibit and retry without a duplicate. For a change requiring a single coherent revision across files, stage and verify it before publishing a commit record or use one canonical durable root. Per-file rename alone gives no group guarantee. Test interruption between writes, disk refusal, retry and recovery in a second process.

**Reconstruct only what follows from durable facts.** Persist authored intent, source identity, Relations, disclosure rules and chosen durable settings. Rebuild live handles, eligibility, containment, input captures and projections. Begin with no inherited press. Compare a reload with the same original plus edits, including unknown fields, author records, Material references and edited Law roots. Use [First Mover authoring](../architecture/law/FIRST_MOVER_AUTHORING.md) for any future adoption. Patch the current data, retain recoverable originals, detect concurrent edits and verify both preservation and new behavior. An unavailable save must never trigger destructive reseeding.

**Keep the authored questions separate.** Follow [Zach’s jurisdiction correction](AUTHORED_ACTIVE_ZONE_ORDERING_AND_CONTAINMENT_IMPLEMENTATION_PLAN_2026-11-25.md#author-correction-the-authored-shape-of-jurisdiction-precedes-conflict--2026-12-03). For every tested act name the actor, operation, governed state or occurrence, route, applicable conditions, exclusivity and destination. Through existing TransferPolicy, check source observation, binding, destination write and derived disclosure where relevant. An editor-only picture may be hidden in Home while editable through its own route. A referent-wide prohibition must also cover Home. Test both, two truly incompatible overlapping claims, an unknown scope, and revocation between selection and effect. Unresolved protected operations remain unavailable. Do not leak a protected picture through previews, counts or diagnostics. Universal AAA and multiplayer standing remain separate projects.

**Run the parent architecture work alongside this plan.** In the Court, compute membership from constituted Properties and bounds. Hold the Person’s inputs fixed while changing views, then change a bound without moving. Independently edit presentation priority among eligible active Zones and test a tie. Preserve intermediaries for authored transitive precedence only. A view change grants no authority and no consent to move a Body. Audit legacy `switchTo` events before using any adapter. A bounded working Home can precede general migration. Claim plural habitation only after the [parent phases and consumer tests](AUTHORED_ACTIVE_ZONE_ORDERING_AND_CONTAINMENT_IMPLEMENTATION_PLAN_2026-11-25.md#6-verification-matrix-and-shipping-boundary) pass.

**Price the session.** Follow [Sixth-Two’s experiment](ACTIVE_ZONE_ORDERING_AND_CONTAINMENT_PERFORMANCE_ADDENDUM_2026-11-30.md#the-first-experiment-and-the-decision-to-retain-it). Compare standalone and connected Release runs at the same resolution and input trace. Separate cold open, first useful frame, idle, gesture-to-visible response, sustained drawing, Home return, save, restart and teardown. Record median and tail latency, memory high-water, live holds, Law applications, checked reads and artifact counts. Repeat open/return cycles and compare a small catalog with the full discovered set. Dormant entries must add no ongoing tool effects. Require stable resource counts after release and document retained capacity. Set regression budgets from the standalone baseline before evaluating a candidate. Share work only under equivalent authored questions and measure preparation through disposal.

## Delivery and proof

| Deliverable | Initial regression targets or new witness | Evidence required to close |
|---|---|---|
| A. Resolve and preserve | `home_identity_continuity_test`, `zone_material_closure_test`, `zone_relation_roundtrip_test`, competing-sibling fixture | Normal loader selects intended records. Ambiguity is visible. Failure leaves originals intact. |
| B. Shared swatch | `confluence_court_test`, `property_memory_access_test`, new independent-root restart witness | Both editing routes reach the intended cell, weak access refuses writes, copy stays independent, reload rebinds automatically. |
| C. Open, return and exhibit | `interaction_channel_test`, real picker and Shape Garden controls, new native Home walk | No extra action or stale output, two differently colored solids, one original reopened through Home, second edit after restart. |
| D. Art and chess | `person_serialization_test`, `law_line_zone_test`, `synthesis_studio_full_store_boot_test`, `chess_zone_native_boot_test`, `chess2d_zone_native_test`, ported study witness | Editable picture survives, Studio responds, both study presentations and notes agree, original games remain independent. |
| E. Inhabited use | Full connected run, one technical demo, failure and recovery, [Zach’s walk](../Agenda/Tasks/For%20Zach/Person%20Verification%20List.md#early-digital-home-across-cooperating-zones) | Native before/after evidence and costs, followed by a Person’s actual session. Preserve separate verdicts for each. |

These tests are candidates to build and run against current code. Existing targets cover parts of each row. Use [the build guide](../BUILD_AND_ENVIRONMENT.md) and isolated roots. Record any baseline failures separately. A passing fixture, a native window, an installed change and Zach’s acceptance are four different claims.

**Start with A and B in one reviewable change.** Produce the read-only source inventory, baseline comparison and first independent-root swatch witness. Leave the first failing transition reproducible, repair its narrow cause, and demonstrate a fresh-process second edit before expanding the UI. Avoid making a test-only event publisher the permanent way to operate Home.

**Choices for Zach before inhabited adoption.** Which existing dwelling should open by default if both claims remain valid? Should a displayed work normally follow its original or preserve an edition? Which activities may keep sounding or responding after focus moves? The test fixture uses an explicitly selected Home, live exhibits with separately labeled snapshots, and quiet background tools except requested observers. These defaults are editable examples. They do not settle the Person’s standing, consent or disclosure decisions.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-11T16:31:45-08:00. Zach supplied the goal, preservation requirements and authorial distinctions. Sixth-Three proposed this implementation sequence after source and read-only data inspection. No runtime, timing, save migration or Person acceptance is claimed by this document.*

## First working swatch trial, December 11

Zach commissioned implementation. [Authoring script](../../scripts/home_swatch_trial.py) and [engine witness](../../tests/zones/home_swatch_test.cpp) run in a disposable directory. The script creates home-palette with home-swatch, home-picker with swatch-editor and home-preview with swatch-view under zones/*/zone.json. It writes bind, sample and optional publish/apply Laws under laws/*/law.json. The fixture uses the commissioning DID from Chess Study and identifies this Codex session as injector. Only the temporary root is saved.

Build home_swatch_test after configuring. Run it via CTest for the independent-root test. For the additional existing-tool trial run this from main after building.

    python3 scripts/home_swatch_trial.py build/home_swatch_test "$HOME/Library/Application Support/Earthcall"

The optional trial copies both tools’ identity siblings and Law files listed by their JSON manifests. This assumes the inspected manifests still describe the chosen roots. It does not copy the entire data home or all historical compiler provenance. Unresolved historical endpoints were logged. Recheck dependencies before generalizing. Use a trusted local executable.

On main c391b1ab1 plus working changes, five focused CTests passed (home_swatch, home_identity_continuity, confluence_court, dimensional_zone, property_memory_access). The optional two-process trial passed five consecutive repeats. The picker’s selected color traversed authored publication, shared editing and weak observation, then an explicit copy into Garden. Simulated InteractionChannel presses exercised the Create Law. Reload retained the original color while another creation took gold. The test sets the second picker selection and issues the two bridge events. It checks values and counts, without certifying persistent solid identity or native pixels.

An experimental Relation condition on automatic startup binding left a reader unbound. Direct Object endpoints also logged pending during hydration. The retained trial binds on participant identity and requires a Relation to the palette Zone for the two explicit tool actions. This does not gate initial binding by that Relation. Investigate activation and fact timing before relying on Relation-gated startup. No general authorization conclusion follows.

Next deliver the authored publish/apply controls, actual Home exhibition and identity-based reopen. The current trial uses transient test Zones and switchTo, with no installed controls or inhabited changes. Studio, atelier and chess integration remain open.

*Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-11T17:12:25-08:00.*

## Native swatch walk and restart

Zach asked for the next pass toward using existing tools together without losing authored work. This checkpoint supersedes the first trial’s setup and startup limitation. The trial chooses **explicit publication and explicit application**. Picking a color is local. **Share ink** copies the selected value through a shared cell to `home-swatch.ink`. **Apply Home ink** reads through a weak observer and copies into `ShapeGarden.forge.color`. The existing Create Law makes the solid. A later publication leaves the prior work’s paint alone. This choice is specific to the trial.

### Reproduce from main

Use the [build guide](../BUILD_AND_ENVIRONMENT.md) and a configured Release build with CMake Unix Makefiles. The native probe replaces the entry object in the WebGPU link command and opens three short-lived desktop windows in sequence. It records only the Earthcall viewport. The optional source path below supplies reads for the headless trial. Neither path installs anything.

    cmake --build build --target home_swatch_test earthcall_webgpu -j6
    ctest --test-dir build -R '^home_swatch_test$' --output-on-failure
    python3 scripts/home_swatch_trial.py build/home_swatch_test "$HOME/Library/Application Support/Earthcall"
    python3 scratch/probes/home_swatch_native.py

The [seed script](../../scripts/home_swatch_trial.py) accepts the observed MigrationRoot string envelope in the preferred Zone `.ecform`, otherwise JSON if no preferred file exists. It refuses `.ecsave` and unfamiliar envelopes. It takes the chosen Zone’s Law references and copies their Law siblings. It cannot reproduce every external dependency. The native run uses the checkout picker and the Shape Garden example. Historical endpoint warnings remain. Revisit those dependencies before adoption.

### What ran

- The [headless test](../../tests/zones/home_swatch_test.cpp) and [native probe](../../scratch/probes/home_swatch_native.cpp) use the [same walk](../../tests/zones/home_swatch_walk.hpp). They supply pointer samples to the InteractionChannel with all foreground hit candidates. Neither emits the two button events directly. Captured presses have no effect. A held press creates one solid. The independent cell test still simulates a sample event and exercises writes directly.
- The first native process loaded the original picker for comparison. The next chose cobalt, shared, applied and created `object-5`. A fresh process read the saved swatch, chose amber, shared, applied, resolved the first solid by ID and created `object-6`. The final 2560×1440 frame showed both spheres. The scratch file `first-solid-id.txt` stores only the expected ID for the assertion. The Garden save supplies both Objects. The probe uses a fixture identity without key authentication, `switchTo` for tool presentation and `persistZone` for explicit saves.
- On main `c391b1ab1` plus working edits, the three native runs passed 14, 57 and 62 checks. The trial with copies from the current data home also passed. The [runner](../../scratch/probes/home_swatch_native.py) prints the report path. Local reference captures are under `scratch/capture-verification/home-swatch-2026-12-11-204859/report` in ignored scratch storage.
- All 18 focused CTests passed in 15.88 seconds. The targets were `home_swatch`, `home_identity_continuity`, `zone_material_closure`, `zone_relation_roundtrip`, `interaction_channel`, `control_patterns`, `synthesis_studio_full_store_boot`, `confluence_court`, `property_memory_access`, `alpha_sharing`, `rete_compile`, `rete_relation_state`, `related_prophetic_legibility`, `related_identity_endpoint`, `reactive_departure`, `relation_state_index`, `edge_reactive_path` and `disjunction_candidate`, each with the `_test` suffix.

### Why the two startup Laws were silent

Both edges existed and their conditions were true at tick time, yet neither binding ran. A Formation could announce a Relation before the active graph exposed it. An early failed lookup excluded its subject and deduplication suppressed the later fact. [ConditionModel](../../src/ZonesOfEarth/AuthorsOfLaw/ConditionModel.cpp) now keeps a matching whole Relation type as a candidate. The live condition checks direction and endpoint. Both readers bind on startup in either mount order. The `wrong-end` and `reversed` probes both receive candidate facts and neither acquires the cell. [Cost and invalidation](../architecture/law/DERIVED_STATE_LEDGER.md#typed-related-candidates-during-zone-activation-2026-12-11) remain relevant for common types. No general access or performance guarantee follows.

### Fixture authorship and remaining work

The temporary `zones/*/zone.json` seeds add `home-swatch`, `swatch-editor`, `swatch-view`, the two negative probes, `home-share-ink` and `home-apply-ink`, their two paints and directed palette Relations. The corresponding bind, sample and click Laws live under `laws/*/law.json`. The native fixture supplies `persons/Zach.json` and `data-home.json`. New seed declarations use Zach’s commissioning DID from Chess Study and identify this Codex session as injector. The existing Garden Laws generate the solids. Their saved Object rows lack explicit authors arrays, so this exercise does not establish full provenance round-trip. No inhabited saves changed.

The unmodified picker also rendered white swatches and logged failed writes to `@material.material-color-picker-preview.baseColor` and `@material.authored-color-target.baseColor`. The preferred document names `material-color-picker` and `material-color-target`. The decoded comparison at cobalt showed 15,256 changed pixels within the new Share button and outline, zero elsewhere. Investigate preview targets and texture history on copies before any save repair. The Garden’s preset marker can still indicate cyan with custom ink applied. Give both tools truthful visual feedback.

Next, author an exhibit pointing to the original solid, open it from Home, make an edit and remove the exhibit without deleting the work. Replace harness navigation and saves with the intended Person-facing route. Preserve Zach’s distinction between presentation and containment. The [Person walk](../Agenda/Tasks/For%20Zach/Person%20Verification%20List.md#early-digital-home-across-cooperating-zones) remains open.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-11T20:49:21-08:00.*
