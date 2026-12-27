# A working digital Home across cooperating Zones

**Implementation plan · December 11, 2026 · Proposed.** This continues [Zach’s inhabitation programme](../Agenda/Tasks/Specific%20Tasks/Zones%20and%20Ourverse/Make_the_Earth_Inhabitable/Make_the_Earth_Inhabitable.md#12-programme-exit-criterion--a-day-in-earthcall) and the [authored active-Zone plan](AUTHORED_ACTIVE_ZONE_ORDERING_AND_CONTAINMENT_IMPLEMENTATION_PLAN_2026-11-25.md#4-incremental-implementation-sequence). [Person acceptance walk](../Agenda/Tasks/For%20Zach/Person%20Verification%20List.md#early-digital-home-across-cooperating-zones).

Zach wants the existing chess worlds, art editors, 3D tools and scattered experiments to become useful together while authority work continues. He requires preservation of existing functions, visuals, artifacts and authorship. He distinguishes authored residence and plural containment from the selected view, and asks us to establish the shape of jurisdiction before judging conflicts. The activities below, their controls, the choice of a first shared swatch and the order of delivery are Sixth-Three’s proposals. They confer no permission to migrate an inhabited save.

Keep the [living technical analysis](../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md) current with each pass. This plan retains dated experiments and decisions. The analysis compares mechanisms, evidence and open questions across editions. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-22T13:04:31-08:00 PST.*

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

## The Garden Room exhibition, December 12

Zach asked for the next step in making a digital Home across existing creative Zones. **One original in Shape Garden can now be exhibited, reopened for a paint edit, revisited and withdrawn in a disposable Home.** The new behavior lives in authored Laws, Properties and Relations. This pass changes fixtures and verification code only. Zach’s distinction between presentation and Person containment still applies.

### What is shared

1. The [creation witness](../../tests/zones/home_swatch_walk.hpp) observes the existing `object-created` edge during a single Create press, requires exactly one generated solid and verifies the newborn pointer against the destination Garden. It records the first identifier for the [First Mover](../../scripts/home_exhibition_trial.py). That script now uses the record to author the exhibit after both creations. Previously the record supported assertions alone.
2. The script seeds a **separate copy** of the saved workshop. The selected work receives an authored `gallery.selection` marker. The named Zone, the witnessed Object ID, the matching marker, the creation predicate and the field expression constrain the reference. Another save can reuse a generated number. The marker detects this case in the trial. It offers no authentication or general durable identity guarantee.
3. The non-primary Home `SwatchHouse` holds a local display Object, `gallery-form`. A directed `displays-from` Relation and a qualified source read drive the field expression, extent, rotation and color. A difference triggers an update even on adjacent ticks. The local position and Material stay separate. The display is a derived representation with its own stored values. It neither borrows the original pointer nor shares the original Material. Only Garden serializes the editable solid. The projection covers the demonstrated field and uniform paint, with textures, other shape families and disclosure rules still open.
4. **Open original** requests the workshop through `opens-workshop`. A Garden color choice followed by **Repaint original** writes through the scoped path to that Object under the `edits-original` Relation. **Save & return Home** requests the return through `returns-to`. A first offscreen capture exposed a leftover Garden sidebar. Home now releases the two Garden output paths together on return only if they still name that panel and opacity. A replaced pair stays untouched. This is a narrow rule for one foreground transition. General Screen arbitration remains open.
5. **Remove from Home** withdraws the listing and closes editing. The local display switches to a constant positive field with no surface. The link history and workshop source remain intact. A missing or mismatched source also clears the visible field and prevents opening while retaining the listing for recovery. No access revocation or secure erasure is implied.

### Run and verify

After the [configured build](../BUILD_AND_ENVIRONMENT.md), the headless walk uses isolated roots and the optional data-home argument supplies read-only source copies. The [WebGPU probe](../../scratch/probes/home_swatch_native.py) uses checkout examples. Omit `--offscreen` to require a visible Metal drawable.

    cmake --build build --target home_swatch_test earthcall_webgpu -j6
    ctest --test-dir build -R '^home_swatch_test$' --output-on-failure
    python3 scripts/home_swatch_trial.py build/home_swatch_test "$HOME/Library/Application Support/Earthcall"
    python3 scratch/probes/home_swatch_native.py --offscreen

On main `1d08bd12e` plus working edits, **15/15 focused CTests passed** in 5.05 seconds. These covered the Home walk, Home identity, Zone identity boundaries, material closure, relation round-trip, isolated native saving, switch invalidation, Confluence Court, Law creation, reactive departure, endpoint identity, Relation facts, Property access, InteractionChannel and ScreenRecorder. The data-home-sourced headless run passed separately. The [walk](../../tests/zones/home_exhibition_walk.hpp) includes captured presses, dormant workshop checks, missing work, a reused ID, a competing output writer, adjacent-tick edits and fresh-process withdrawal checks.

The window surface returned Metal `Occluded` (`0x00030001`). The [offscreen adapter](../../scratch/probes/home_swatch_offscreen.hpp) supplies a real GPU texture to the engine draw path. This excludes window presentation and the desktop ImGui overlay. In that run, `object-5` changed from cobalt to rose, and the other sphere stayed amber. At 2560×1440 the Home comparison measured **140,029 changed pixels in the center, zero outside**. After withdrawal the center contained only background and the full image matched byte for byte after restart. Local captures are in ignored `scratch/capture-verification/home-exhibition-2026-12-12-1959/` as `home.png`, `edited.png`, `updated.png` and `empty.png`. The known picker preview errors still reproduce.

**Authorship and scope.** Only disposable roots were written. New declarations identify Zach by the commissioning DID in the seed script and this Codex session as injector. The script seeds `homes/SwatchHouse/home.json` with `gallery-open`, `gallery-remove`, `gallery-label` and `gallery-form`. It stages `zones/ShapeGarden/zone.json` with the selection marker, `gallery-edit` and `gallery-back`, plus the corresponding button paints, directed Relations and `laws/gallery-*/law.json` declarations. Existing Garden creation Laws produce the two works. The preceding fixture remains available untouched during the run. No modification or installation in the inhabited data home.

**Next boundary.** The controls use simulated pointer samples and publish requests. The witness validates the endpoints, then calls the existing save and presentation operations after input finishes. This is still a test driver. A Person needs a supported way to choose a work and admit those requests in an interactive session, including failure feedback, source availability, saved-link migration, stale-request refusal and a safe return if saving fails. Keep the old console recovery path. The [Person walk](../Agenda/Tasks/For%20Zach/Person%20Verification%20List.md#early-digital-home-across-cooperating-zones) remains pending.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-12T19:59:39-08:00 PST.*

## Interactive Garden Room, December 12

Zach asked to take the earlier exhibit into an interactive digital Home while preserving existing work. The first selection belonged to the witness. This pass gives the choice to the Person. A work stays in Shape Garden and a separate Home object derives its visible form from that choice. Changing presentation says nothing about where a Person resides.

### Launch and recovery

From the main checkout on macOS, use [Run Garden Room.command](../../Run%20Garden%20Room.command) or `python3 scripts/garden_room.py`. The [launcher](../../scripts/garden_room.py) expects the configured WebGPU Unix Makefiles build here. It builds the regular target and links a separate entry point with the same engine objects. `--prepare` builds and seeds without opening a window. `--verify` always uses an independent disposable directory.

1. At Home click **Shape Garden**. Use the sidebar to create a solid, then click the solid. The top button names the selection. **Exhibit … at Home** saves the workshop and lists the selected work.
2. **Open …** restores that selection. Pick a color, click **Repaint selected**, then **Save & return Home**. This return preserves the existing listing. **Remove exhibit** withdraws the display and leaves the original in the Garden.
3. For shared ink, choose a swatch in **Ink studio**, press **Share ink** then **Save & Home**. In Shape Garden press **Apply Home ink** before creating or repainting. White swatches and two missing Material preview targets remain visible limitations of the earlier picker.
4. Return Home before closing. There is no promise of saving unfinished workshop changes on quit. The trial uses `scratch/capture-verification/garden-room-v1/data/`. Keep this ignored directory if the work matters. A second launcher cannot open it concurrently. Each interactive resume retains the earlier tree in a sibling `before-*` directory. Backups accumulate. The launcher refuses a redirected data tree. On error, keep the window open, inspect the title and `session.log`, and preserve both the current tree and its prior copy. A source save can succeed before a destination save fails. There is no atomic commit across Zones or automatic recovery of a partial save.

### Mechanism and scope

The [trial host](../../scripts/garden_room_main.cpp) admits a save or visit only after one matching local release, one Person click and one authored request on the expected button and destination in the active presentation. It finishes the input frame before switching or handling a withdrawal. The legacy `switchTo` operation still chooses the presentation. Neither the route nor the display confers general authority, establishes containment or resolves jurisdiction. The local profile uses Zach’s public commissioning identifier for fixture attribution. It authenticates no key. The host stops the engine’s default WebSocket listener immediately after initialization. It must remain a trusted, single-user experiment.

The recipe in `garden-room.json` supplies routes and Law templates. On entry and after births the host specializes these for generated works by stable name. On departure it removes the temporary Laws. The selected and listed references additionally check this seed’s edition and the work’s birth ordinal. This is a bounded identity check for this Garden. It does not establish provenance against forged or duplicated data. The Home form derives field expression, extent, rotation and color. The workshop retains the original position and object. Binding currently rebuilds all per-work Laws on a birth, which needs measurement before larger collections. The regular app, its deployment and existing inhabited saves were left alone.

**Authorship.** The new trial seed writes `homes/SwatchHouse/home.json` with the title, display, navigation and withdrawal controls, `zones/home-palette/zone.json` with the shared swatch, and copies of `zones/ShapeGarden/zone.json` and `zones/BasicPixelChanger/zone.json` with workshop, ink and return controls. It includes their paints, Relations, `laws/room-*/law.json`, the ink Laws and a local `persons/Zach.json` fixture. New declarations record Zach as commissioning author via the public DID in the script and this session as injector. The preexisting Garden creation Laws make the works. Native saves can subsequently write the Zone closures in ecform. The verification copies have their own separate roots.

### Evidence and remaining check

The [four-process walkthrough](../../scratch/probes/garden_room_walk.hpp) fed pointer samples to the InteractionChannel and used the same session host for decisions, saving and navigation. It rejected an unpaired request, a captured press and a removal without a release. The first sphere received cobalt through the shared palette. The second, amber `object-6`, was selected by a ray hit. Opening it, repainting it rose and returning kept `object-5` unchanged. After withdrawal and restart the witness exhibited the first work, created a third with a different field and checked three distinct names and birth numbers. Both exhibited and empty Home viewport PNGs matched byte for byte across restart. Local offscreen WebGPU evidence is in `scratch/capture-verification/garden-check-14ckbg1u/`. The 15 focused CTests passed with desktop access after five sandbox timeouts.

**Desktop input remains open.** A temporary macOS wrapper around the interactive binary showed the actual Home, native toolbar and controls. The automation click on Shape Garden was at approximately (290, 623) in window points. GLFW sensed approximately (814, 401), with focus, no capture and no hovered target. No request fired. We moved the workshop controls below the toolbar and retained normal pointer handling. A physical trackpad or mouse walk is still required in the [Person verification list](../Agenda/Tasks/For%20Zach/Person%20Verification%20List.md#early-digital-home-across-cooperating-zones). Two early bundled diagnostics used the engine’s ordinary log location `~/Library/Logs/Earthcall/earthcall.log`, truncating that log on startup. The shipped trial entry point is unbundled and uses its own session log.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-12T22:18:38-08:00 PST.*

[Next passes for Gemini 4 Hydrogen · The keys to the Garden Room](GARDEN_ROOM_SCROLL_FOR_GEMINI_4_HYDROGEN_2026-12-12.md) · Commissioned by Zach. *Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-12T22:32:31-08:00 PST.*

### Continuation Passes 1–4 on `sync-from-earthcall-main` (`1d08bd12e`), December 13

Building directly on Codex / GPT-6.3 Astra's December 12 interactive Garden Room and Codex / GPT-6 (Sixth-One Sun)'s November 28 Chess Study bridge:

1. **Pass 1 — Switch persistence & desktop input diagnosis.** Reading the physical session log showed physical clicks did activate controls in-session, and traced runtime disuse/loss of created solids (`object-5..8` and floor `object-4` vanishing on in-session `Open object-5`) to `ZoneManager::switchTo` rebuilding `worldObjs` from `globalObjects` while `Zone::addObject`/`removeObject` left `globalObjects` and zone designations stale across active-Zone switches. Added pending global-sync queues in [Zone](../../src/ZonesOfEarth/Zone/Zone.hpp) / [Zone.cpp](../../src/ZonesOfEarth/Zone/Zone.cpp) consumed by [ZoneManager::syncGlobalObjects](../../src/ZonesOfEarth/ZoneManager.cpp) before `worldObjs.clear()`, cleared on full reloads (`authorZone`, `loadZoneAndHomeIdentities`, `forkZone`, `loadState`, `loadTestObservation`), and covered in Section D of [zone_switch_invalidation_test](../../tests/law/zone_switch_invalidation_test.cpp). Added opt-in `GARDEN_ROOM_TRACE_INPUT=1` tracing and startup offscreen ImGui tick alignment; Quartz desktop `CGEventPost` remains gated by macOS Accessibility permissions in sandboxed automation runners, so Zach's physical mouse/trackpad walk stays open in [Person Verification List](../Agenda/Tasks/For%20Zach/Person%20Verification%20List.md#early-digital-home-across-cooperating-zones).
2. **Pass 2 — Ink preview targets & swatch textures.** Fixed solid white swatches and failing `Map` writes to `@material.material-color-picker-preview.baseColor` and `@material.authored-color-target.baseColor` caused by `.ecform` material normalization (`material.material-color-picker`, `material.material-color-target`) and white `faceTextures`. Updated [author_basic_material_color_picker.py](../../scripts/author_basic_material_color_picker.py) and [home_swatch_trial.py](../../scripts/home_swatch_trial.py) (on connected copies only; baseline witness and `material.default` / `basic-pixel-canvas` unchanged) to restore solid swatch/panel textures, rebind preview/target paths to resolved material IDs, add non-interactive `WhileTrue` status chips above the top bar (`y2D=48..54`), and clear stale Garden preset highlights on custom ink. Verified cobalt & amber visually via [home_swatch_native.py](../../scratch/probes/home_swatch_native.py) (`--offscreen`) and by `PropertyValue` readback with zero `[Law Error]`s.
3. **Pass 3 — Fail-safe saving, link safety, & incremental binding.** Hardened [garden_room_main.cpp](../../scripts/garden_room_main.cpp) and [garden_room.py](../../scripts/garden_room.py) with `savePending` state, visible title feedback (`Saved pending / retry` via clicking room title or `Remove exhibit`), rollback-safe failure handling on pre-switch / checkpoint / withdrawal / entry failures, explicit skip of ambiguous duplicate-ID works (`ambiguousSources` + unavailable link status), and incremental per-work Law binding replacing full-set clears on every birth (`works=50`, `tempLaws=200`: `1.16 ms` incremental vs `43.74 ms` cold-entry; prior unoptimized full rebuild at N=50 measured `143.18 ms`). Verified all 12 `--verify-safety` cases.
4. **Pass 4 — Living Instrument, Pixel Atelier, & Chess/Chess2D Study.**
   - **Living Instrument** ([author_home_neighbors.py](../../scripts/author_home_neighbors.py)): added optional shared Home ink (`home-studio-ink`, `home-studio-chip`) preserving local palettes (`SOLAR`/`TIDAL`/`ORCHID`), `soundInk`, audio playback (`523.25`/`659.25` Hz), and prior stroke colors; samples one coherent RGB per stroke, exits cleanly on local palette or note-driven pigment, and rolls back atomically on `TransferPolicy` component denial without spawning mixed-color strokes (`80` checks in `home_neighbors_test`).
   - **Pixel Atelier** ([author_home_neighbors.py](../../scripts/author_home_neighbors.py)): contrasted volatile `Person` property loss across `personToJson`/`personFromJson` restart against durable `Object` custody (`PixelAtelier.atelier-artwork`), separated editor chrome into `PixelAtelier` objects and out of `atelier-artwork.canvas` (`257` pieces total = `256` cells + backdrop), verified pixel edits before and after fresh-process restart, and verified `SwatchHouse.atelier-exhibit` displays only the artwork with zero editor chrome.
   - **Chess & Chess2D** ([author_cross_zone_chess_study.py](../../scripts/author_cross_zone_chess_study.py), [cross_zone_chess_study_test.cpp](../../tests/zones/cross_zone_chess_study_test.cpp)): ported Sixth-One's study bridge to current `.ecform`/`.json` schemas (`tool_document` preserving all `61` `Chess` objects including `object-1006` and all `32` piece identities), added two-phase commit/rollback preventing `revision` advancement on partial/denied writes, and verified `Publish`, `View in 2D`/`3D`, `Edit note`, independent gameplay parity, and restart survival (`831` checks).

**Verified on `sync-from-earthcall-main` (`1d08bd12e`) after final edits (disposable roots only; `/Applications/Earthcall.app`, `~/Library/Application Support/Earthcall`, `saves/`, and `scratch/capture-verification/garden-room-v1/data/` untouched):**
- `ctest --test-dir build --output-on-failure -j4 -R '^(home_swatch_test|interaction_channel_test|zone_native_save_isolation_test|zone_switch_invalidation_test|zone_material_closure_test|home_neighbors_test|cross_zone_chess_study_test|chess_zone_native_boot_test|chess2d_zone_native_test|synthesis_studio_zone_closure_test)$'` → **10/10 passed** (20.56s).
- `python3 scripts/garden_room.py --verify` (`scratch/capture-verification/garden-check-zvu0rtdp`), `python3 scripts/garden_room.py --verify-safety` (`scratch/capture-verification/garden-check-5xclnuna`), `python3 scratch/probes/home_swatch_native.py --offscreen` → all exited `0`.

*Antigravity / Gemini 4 Hydrogen / session `70a22166-cb42-458f-8eb5-b20dcddbadc7` / 2026-12-13.*

## Painting and sculpture together, December 13

Zach asked me to review Gemini 4 Hydrogen’s return and implement the next pass personally. Hydrogen’s [commission](GARDEN_ROOM_SCROLL_FOR_GEMINI_4_HYDROGEN_2026-12-12.md) yielded working components. The decisive new experiment was to **open Home first, then edit a work that Home was already observing**.

### Review of the four passes

- The physical-session evidence supersedes my earlier uncertainty about whether any clicks got through. A complete Person walk still needs Zach. The ordinary launcher seeds only on first creation. The existing local `garden-room-v1` lacked the new retry route in its recipe. Rebuilding its executable cannot add new buttons or replace saved Laws. Preserve that trial.
- The picker and recovery results apply to freshly authored copies. The original verification and all twelve safety phases passed again here. The two-Zone write sequence still has separate saves. Retry does not provide crash-atomic persistence.
- The [neighbor test](../../tests/zones/home_neighbors_test.cpp) painted and reopened its source before mounting the Home view. Its Home case sent a click event directly and inspected the field and channel path. It could pass without a usable editor-to-Home route. The original neighbor installer also targets a Zone fixture under `zones/SwatchHouse`, whereas the launcher uses a Home under `homes/SwatchHouse`. The connected seed now composes Hydrogen’s artwork and weak binding into the actual Home in memory, once.
- Living Instrument and the chess study remain separate witnesses. The [chess authoring script](../../scripts/author_cross_zone_chess_study.py) copies the old state, writes shared fields, then verifies and attempts rollback. Its denied-coordinate test passes. The commit writes ready, revision, status and publication separately. A denied revision, an interrupted publication or a denied rollback still needs independent evidence before claiming atomicity. The test does not demonstrate two playable Home study views.

### Two failures that required engine repairs

1. A shared Singular removed from one Zone reappeared there on the next presentation rebuild. [Section E](../../tests/law/zone_switch_invalidation_test.cpp) failed on the original queue logic. [ZoneManager](../../src/ZonesOfEarth/ZoneManager.cpp) now retires the departing designation, preserves other declared Zones even before first presentation, and batches global removal. The test covers local removal, re-addition, clearing and a third unvisited Zone. These designations serve the legacy presentation list. They say nothing about Person containment or permissions.
2. The new editor recorded 21 changes yet produced a white canvas. A nested write into a typed field held by a Property cell edited a detached mathematical representation and announced success. The [focused regression](../../tests/singularity/property_memory_access_test.cpp) reproduced a successful write followed by the old coefficient. [PropertyPath](../../src/ConstructedBeing/Singular/Property/PropertyPath.cpp) now applies the existing cell and TransferPolicy checks, validates the reconstructed field and commits it to the actual owner. The test checks weak read-only observation, denial, invalid and unchanged values, one revision per edit and a field inside a shared dictionary.

### Run this pass

Double-click [Run Garden Room Atelier.command](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Atelier.command) on the configured Mac. The [launcher](../../scripts/garden_room.py) uses `scratch/capture-verification/garden-room-atelier-v1/data/`. It starts with a blank picture and no sculpture. It keeps its own prior-session copies. The original Garden Room, installed application, repository saves and inhabited data home were left alone. Do not clear the ignored trial directory if it holds work you care about.

Use **Edit painting**, choose ink, paint cells and press **Save & Home**. Shape Garden’s **Exhibit … at Home** places the chosen sculpture beside the picture. **Remove sculpture** leaves the picture and the original solid intact. Home observes the artwork through a weak cell. The 16 × 16 field and editor input use the same square bounds. A separate authored opacity field limits direct Screen output to the picture. The editor owns its controls and one-step history. The connected trial does not import an existing Person’s canvas or automatically migrate the earlier Garden.

**Authorship.** The new seed records Zach’s commissioning public DID as author. Codex is the connecting First Mover and Gemini 4 Hydrogen authored the neighbor fixture. The seed adds `atelier-exhibit` and `room-atelier` in `homes/SwatchHouse/home.json`, `atelier-artwork`, control Objects and paints in `zones/PixelAtelier/zone.json`, the associated `laws/` records, display and release Laws, Relations and the recipe in `garden-room.json`. It also seeds the existing trial-local Zach profile, palette, picker and Shape Garden copies. Only the disposable walk drew the sun and created the example sphere.

**Evidence.** The [WebGPU walk](../../scratch/probes/garden_room_walk.hpp) runs with `python3 scripts/garden_room.py --atelier --verify`. Three processes tested painting, return, exhibition, editing, undo/redo including after reopening, leaving for Ink studio, and withdrawal. The sampled center changed from RGB (255, 214, 0) to (0, 204, 217). Both full Home frames matched byte for byte across separate launches. Local evidence is under `scratch/capture-verification/garden-check-fkqvru0_/`. See `sun.png`, `together.png`, `blue-heart.png`, `repainted.png` and `painting-alone.png`. The original `--verify` and `--verify-safety` evidence is in `garden-check-9aq7308k/` and `garden-check-yohftp0w/` respectively. All 22 focused CTests passed, including the Property, field, Zone, picker, neighbor and chess tests. The new launcher was built and seeded with `--atelier --prepare`. Simulated input and offscreen rendering leave the [physical walk](../Agenda/Tasks/For%20Zach/Person%20Verification%20List.md#early-digital-home-across-cooperating-zones) open.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-13T15:24:23-08:00 PST.*

## The Relation chooses the workshop, December 14

The [participant specification](RELATION_BOUND_LAW_PARTICIPANTS_SPEC_2026-12-14.md) separates common mechanisms from Garden Room conventions. In fresh trials the outgoing exhibition Relation selects the original's Zone. The Law still specifies the local member, Property and weak operation. The existing hand-painted trials retain their old Law and their work. The expected visual result is unchanged.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-14T19:56:12-08:00 PST.*

## December 16 · The workshop chooses its painting

The [two-role observation](RELATION_BOUND_LAW_PARTICIPANTS_SPEC_2026-12-14.md#the-workshop-chooses-the-original) now lets Home choose the workshop and the workshop choose its original. The Home Law still specifies the two roles, the whole `canvas` Property and weak observation. A new isolated trial has the same controls and appearance. Existing trials keep their authored bindings. A different presentation takes effect on the next application of the Law. The next decision concerns what a viewer may continue to see when a presentation ends.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-16T23:04:38-08:00 PST.*

## December 17 · Taking down a painting

[Run Garden Room Exhibition.command](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Exhibition.command) opens a separate trial. Use **Take down painting**, edit in Pixel Atelier and return with **Save & Home**. The frame should stay empty through a restart until **Hang painting** selects the current work. The first implementation uses authored weak rebinding, a local field and a [host checkpoint check](RELATION_BOUND_LAW_PARTICIPANTS_SPEC_2026-12-14.md#reversible-exhibition-at-home). The original Atelier launcher keeps its previous layout and saves. Zach still decides what should happen when the workshop itself withdraws its offer.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-17T18:20:45-08:00 PST.*

## December 17 · Exhibition v2

The [Exhibition launcher](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Exhibition.command) now opens `scratch/capture-verification/garden-room-exhibition-v2/data`. This fresh seed keeps v1 intact. Reopen v1 from the checkout with `python3 scripts/garden_room.py --resume-exhibition-v1`. The two editions have independent work and history.

V2 uses the new C++ [guarded Sequence](../architecture/law/LAW_AND_CREATION_SYSTEM.md#publishing-after-a-specific-write) and a temporary host check for an event from the expected Law. The two binding Laws publish `painting-observation-bound` on success. The label Laws now consume that event. [Scope, rollback and remaining gaps](RELATION_BOUND_LAW_PARTICIPANTS_SPEC_2026-12-14.md#publishing-the-outcome-of-one-write) include the competing-writer test. All 41 selected regression targets passed. The v2 walkthrough matched all 18 earlier captures. A separate copy of v1 passed paint, repaint and revisit with the rebuilt host.

The new trial's `data/garden-room.json` holds the schema 2 recipe. The new action pair and corresponding triggers are in `data/laws/<id>/law.json` for `atelier-home-bind`, `atelier-home-empty`, `room-hang-label-true` and `room-hang-label-false`. The fixture retains Zach's author DID and this session's First Mover attribution. No earlier save was upgraded in place.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-17T19:48:10-08:00 PST.*

## December 17 · Exhibition v3

[Run Garden Room Exhibition.command](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Exhibition.command) opened `scratch/capture-verification/garden-room-exhibition-v3/data` at this stage. The [request and confirmation check](RELATION_BOUND_LAW_PARTICIPANTS_SPEC_2026-12-14.md#following-a-particular-request-through-two-laws) uses existing Event identities and a temporary C++ host adapter. The controls and expected pixels are unchanged. This separate seed does not import earlier work. To open your earlier room, run `python3 scripts/garden_room.py --resume-exhibition-v2` or `python3 scripts/garden_room.py --resume-exhibition-v1` in the main checkout.

The new `data/garden-room.json` names both steps. In `data/laws/<id>/law.json`, `room-open-painting` requests observation on entry, `room-change-painting` and `room-restore-painting-request` request it after changing intent, and `atelier-home-bind` and `atelier-home-empty` listen for those requests. The new trial retains the fixture's Zach author DID, authority zero and this session's injector attribution. The v1 and v2 originals and inhabited data home remain untouched.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-17T22:30:01-08:00 PST.*

## December 18 · Exhibition v4

[Run Garden Room Exhibition.command](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Exhibition.command) opens a separate first seed under `scratch/capture-verification/garden-room-exhibition-v4/data`. The two new Laws and their Properties are described in [which request survived reopening](RELATION_BOUND_LAW_PARTICIPANTS_SPEC_2026-12-14.md#which-request-survived-reopening). Older rooms stay separate. Use `python3 scripts/garden_room.py --resume-exhibition-v3` in the main checkout for v3, or substitute v2 or v1. Reproduce on disposable data with `python3 scripts/garden_room.py --exhibition --verify` and `ctest --test-dir build -R '^cross_zone_chess_study_test$' --output-on-failure` after building the test.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-18T17:35:55-08:00 PST.*

## Two paintings and the Sanctum

Zach painted a mosaic in v4, asked how to make another without clearing it and saw the picture remain in the Sanctum after the controls disappeared. The original launcher and v4 data remain separate. [Run Garden Room Two Paintings.command](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Two%20Paintings.command) starts v5 with two blank originals. Its data lives in `scratch/capture-verification/garden-room-exhibition-v5/data`. Treat it as inhabited once used. No transfer or migration of v4 is implied.

**Temporary host C++ dependency.** [The trial host](../../scripts/garden_room_main.cpp) reads optional `heldZones` from the trial manifest, uses existing ZoneManager holders for the session and releases only the holders it acquired. No engine changes. The host determines lifetime. The same mechanism could keep a music or caption Zone participating. Retire the adapter when a Person can author the participation lifetime through ordinary Zone composition and the same tests pass without the host lease. This trial still uses the legacy switch events for changes in presentation. They establish no fact about a Person’s residence.

**Authored work.** [The seed](../../scripts/garden_room.py) gives PixelAtelier two independent Singulars, `atelier-original-A` and `atelier-original-B`. The two selection controls and four choose/resume Laws bind the existing easel to the selected work’s canvas, undo, redo, both history flags and revision using ShareCell. Ink belongs to the easel. Home still follows the existing presentation Relation and observes the selected canvas weakly. Save & Home saves the Atelier, including both originals and the selection. An unoccupied frame stays empty until Hang painting. Clear changes the selected painting. It creates no new identity.

**Why the picture lingered.** An outgoing Zone’s own exit Law failed the Sanctum trial. The event enters the queue just before switchTo removes outgoing Laws without another holder. The additional `atelier-presentation` Zone keeps two authored exit Laws available. Each relinquishes the color and opacity paths only if both still name its own view. Another presentation replacing even one path defeats the match. This policy is specific to those two path pairs. Identical path spellings alone cannot distinguish independent presenters.

**Native witness.** Run `python3 scripts/garden_room.py --pair --verify` on a desktop. In `garden-check-nmy1qur8`, both histories survived a process restart. The Home canvas was a weak reference to B’s cell. Ten image pairs matched byte for byte. Exiting Home and exiting the Atelier directly both removed the pair in the Sanctum. Replacing only the mask preserved both paths. Seven rebuilt tests passed across interaction, memory, Zone switching, Home, closure and persistence. See [the walkthrough](../../scratch/probes/garden_room_walk.hpp).

**Limits.** These are two pre-authored works. Next, create an arbitrary number of originals through the Singular creation mechanism and generate selectors. Before extending selection to differently governed works, exercise denial partway through the six binds and require all-or-nothing selection or refusal of edits. Separate selection for display from selection for editing if the author wants independent arrangements. The v4 room has no held presentation Zone and retains the original Sanctum behavior.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-19T23:42:13-08:00 PST.*

## Gallery with independent hanging and Ink Studio

Zach saved two paintings, discovered the single-step undo, watched the exhibit follow the easel, and asked where to hang the Ink Studio drawing and add a sculpture. He also discovered that shared ink reaches beyond the four presets. Keep that path. The presets are suggestions.

[Run Garden Room Gallery.command](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Gallery.command) uses a separate v6 directory under `scratch/capture-verification/garden-room-exhibition-v6/data`. Preserve it as inhabited. On first seed the [launcher](../../scripts/garden_room.py) takes the saved v5 originals A and B and Ink canvas when available. These are copies. It starts with a blank C and fresh histories, leaving the original rooms independent. It does not import sculpture, selection or prior undo. The initial Gallery seed was checked against Zach’s saved A and B and painted texture. C initially inherited a copy of A in the populated draft. The template now populates the easel after constructing all originals. The unplayed draft was retained and only C’s canvas corrected before handoff.

* **Edit painting** selects A, B or C. The [Atelier recipe](../../scripts/author_home_neighbors.py) generates four snapshot positions per direction using CopyValue and availability flags. A fresh edit invalidates redo. Undo counts individual painted cells or a clear, not whole gestures. Each painting retains its own history through shared slots. This costs full field copies and larger saves. Test before increasing depth.
* **Take down painting** reveals **Hang A**, **Hang B** and **Hang C**. Each asks for a weak observation of an original selected by a workshop Relation. The usual **Hang painting** follows the easel. These routes reuse the existing request and confirmation check. A pin follows edits to its chosen original.
* **Hang ink** and **Hide ink** control a second frame. The material reference `material.basic-pixel-canvas` names one shared Material root in both Home and BasicPixelChanger. Its texture survives restart. Hiding moves the frame out of view and does not revoke access. Ink Studio saves via **Save & Home**. **Share ink** instead publishes a color to the palette for **Apply Home ink** in Shape Garden.
* **Add sculpture** opens Shape Garden. Create a solid, click the solid and choose **Exhibit … at Home**. **Remove sculpture** withdraws the exhibit while the original remains in the workshop.

**Evidence.** New C++ is confined to [the native probe](../../scratch/probes/garden_room_walk.hpp). Existing host dependencies remain. Run `python3 scripts/garden_room.py --gallery --verify` on a desktop. In `garden-check-yhahr3z3` the Gallery retained an A pin while editing B, undid and redid four changes after reopening, invalidated redo upon a new edit, then displayed C and B. Ink stroke and paper survived native capture and cold reopen. Ten existing comparison pairs and seven supporting tests passed. A disposable copy of the populated seed also displayed A, B alongside Ink, and blank C. No live Data Home was changed.

**Remaining.** Replace fixed slots with authored creation. Test partial refusal during history shifts and selection, including denial of a receipt following a successful change of pin. These multi-write operations have no atomicity guarantee. The shared Ink material needs a separate access review before multi-Person use.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-20T00:06:38-08:00 PST.*


## Creating new paintings

Zach asked whether an artist could keep creating paintings beyond A, B and C. [Collection v7](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Collection.command) gives Pixel Atelier **+ New painting**. Each press appends a blank 16 × 16 original and selects it. **Previous** and **Next** browse in creation order. A/B/C remain shortcuts. Use **Save & Home** to persist. Take down a fixed pin before using **Hang painting** to follow the easel. Only A/B/C have independent pins so far.

The First Mover script `scripts/garden_room.py` seeds a separate `scratch/capture-verification/garden-room-exhibition-v7/data` with Zach as author. This launch carried over v5 A, B and Ink textures and left C blank. Preserve each inhabited version independently. The collection is a fork and later edits do not sync.

No new production C++ or device-driver exception was needed. The existing Create action branches the blank `atelier-sheet` Singular. Successful creation runs child actions that advance the count, assign an ordinal and copy the event occurrence ID as a stable key. The easel shares the selected work’s cells, including its own four-step undo and redo history. Authored Laws filter candidates by collection and painting status, using page for navigation and key for resumption. The engine records prototype and author Relations. The controls and Laws stay constant as the collection grows.

The C++ walkthrough in `scratch/probes/garden_room_walk.hpp` exercised pages 4–6, reopened on 5, checked undo and redo, crossed the C boundary, created 7 after restart and reopened again. The scoped rerun covered all three collection phases. The earlier wider run matched ten Home image pairs byte for byte and eight focused CTests passed. A disposable copy exercised the populated editor. A/B canvas data and Ink face textures matched v5 exactly. Person acceptance remains open.

There is no authored slot ceiling. Candidate scans and eager history storage still grow with the collection. Test large collections before making capacity promises. Future work includes visible titles, arbitrary independent pins and atomic selection if a transfer is partially denied.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-20T01:02:15-08:00 PST.*


## Pinning any current painting

Zach asked to finish independent exhibition before expanding across workshops. In [Pins v8](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Pins.command), save the chosen original with **Save & Home**, take down any existing painting, then choose **Pin current**. **Hang painting** still follows the easel. A/B/C shortcuts and the separate Ink frame remain. The v8 trial in `scratch/capture-verification/garden-room-exhibition-v8/data` starts from v5 A/B and Ink and a blank C. It does not import later v7 creations or synchronize rooms. Zach is the recorded author. Preserve every inhabited version separately.

No new production C++ was needed. The Python First Mover authors one button and a fixed set of Laws. The existing host still holds Zones and confirms checkpoints. A request copies the active work key to the Home exhibit, checks it against the named workshop easel and observes the canvas weakly through `@viaZone(weak-atelier-artwork).via.presents.canvas`. The confirmation event promotes the pending selection. Later requests find the original by collection, painting predicate and saved key using an Everyone Law. The painting supplies a weak observation to Home. A page ordinal can change without defining the identity of the pin.

**Two failures shaped this pass.** A cold Home could not find the original until the session held Pixel Atelier. That hold also let a Home click on Hang A pick a pale palette swatch in the editor. The four-stroke undo test caught this. All 272 raw pointer Laws in this trial now require the editor’s color and opacity paths to be presented together. This is a local input rule for these views. A Zone hold supplies participation and does not establish Person containment.

**Verification.** Run `python3 scripts/garden_room.py --pins --verify` on a Mac desktop. The C++ walkthrough checks weak cell identity on page 4 while editing 5, compares Home images across a cold restart, repins 5 while editing A, restarts again and returns to following the easel. Eight focused CTests passed with desktop access. The three pin phases also ran on a disposable copy of the populated room. Person acceptance remains open.

**Next.** Initial pinning and restoration have different actors and routes. Test both under independently scoped TransferPolicy decisions. Check missing and duplicate keys, denied key copies, interrupted promotion, revocation and failed compensation before claiming coherent reconfiguration. A held editor and a collection sweep impose resource costs. Measure them before scaling. This pass proves the generated-work path on an intact collection, without proving an arbitrary catalog or universal access guarantees.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-20T18:02:49-08:00 PST.*


## Coherent selection under denial

Zach asked to finish coherent selection before generalizing to more workshops. [Selection v9](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Selection.command) is a separate trial under `scratch/capture-verification/garden-room-exhibition-v9/data`, authored by Zach through the First Mover script. It inherits the v5 A/B canvases and Ink texture, with C blank. It does not synchronize later collections. Keep v4 through v8 intact.

### The failure and the boundary

The v8 witness denied sharing B’s `undo3` during `atelier-choose-B`. TransferPolicy refused that exact act. The canvas, revision, later history and selection still moved to B while the third undo remained A’s. An ordinary Sequence independently attempts each child. A compensating Sequence could itself be denied. The existing `afterWrite` accepts only one Set or weak observation followed by Publish.

**Temporary device driver under Zach’s exception.** `ActionModel.hpp/.cpp` now accept an opt-in Sequence with a nonempty `bindTogether` array replacing `children`. The keys are mutually exclusive with `afterWrite`. Existing readers see no ordinary children in that group. Keep a compatible engine with these rooms. `Singular.hpp` exposes a storage eligibility check to exclude projections and engine accessors. The driver is general C++ with a deliberately restricted vocabulary. No new category or authority office was added.

Each member is a Map with a single `_cell_src` binding. The driver resolves whole plain dynamic paths and asks TransferPolicy for source Share or Read and destination Write using the applying actor and Law. It stages same-type shared bindings and inline scalar copies (string, double, int or bool). Duplicate destinations, destination/source overlap, weak or unique participants, unsupported operations and incompatible slots refuse the group. A policy revision change during preparation also refuses. On the single-threaded Law tick, every check precedes cell promotion. All bindings and metadata are installed before mutation notifications. This admits a study position and caption as well as an editor. The conflict check compares pairs of transfers, quadratic in group width, with linear temporary space. No authorization cache survives application.

The author chooses the group. `scripts/garden_room.py` groups 18 editing and history slots with three scalar copies for key, page and caption. Buttons, creation, navigation and restart use the same declaration. Adjacent page numbers belong to the authored originals. A navigation button captures the starting page before the Everyone sweep. Candidates must be adjacent to that origin and it must still equal the current page. An earlier success therefore cannot carry the click onward to the following work.

### Evidence and next tests

Run `python3 scripts/garden_room.py --coherent --verify`. The test-only `scratch/probes/garden_room_walk.hpp` denies share of undo3, write of redo4, read of caption and write of displayName. It checks all cells, key, page, caption, refusal trace and absence of source promotion, then retries after removing the restriction. `tests/law/action_model_test.cpp` exercises a separate study, serialization and malformed groups. Use the Person verification list for the inhabited walk.

The December 20 verification passed all four denials on both the isolated seed and a disposable copy of the populated v9 room. The collection, pins, history, Ink, interruption, recovery and Sanctum walkthrough completed with ten matching Home image pairs plus the independent pinned restart comparison. All eleven rebuilt focused CTests passed, including the unrelated study witness, TransferPolicy, Prophetic Rete and property memory. The playable v9 A/B/C canvas data and Ink face textures matched v8.

The guarantee covers synchronous admission failures in the grouped transfer. Birth and count updates, pin promotion, individual strokes and undo shifts remain separate operations. Missing or duplicate participants, denied cold restoration with no previous binding, interruption of a larger workflow, concurrent mutation and resource exhaustion require separate proofs. A denied selection keeps the previous work visible. Its error is recorded in the Law trace and log. There is no new in-room error panel.

**Replacement test.** Let an authored Law declare the prepared transfers, validation dependencies and admission boundary using general set-to-set composition. Retire the specialized Sequence mode only when that composition preserves policy context, all-or-none visibility to observers, refusal details and both study and editor witnesses across a save round trip. Keep the final non-interleaving cell installation as small as the machine requires.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-20T18:51:49-08:00 PST.*


## Compact unused history

Zach wants to keep making originals and to preserve their independent history before expanding the workshops. [Compact v10](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Compact.command) opens a separate trial at `scratch/capture-verification/garden-room-exhibition-v10/data`. The First Mover seeds Pixel Atelier, its originals, blank prototype, controls and Laws under Zach’s author identity. A/B/C and Ink matched the prepared v9 room exactly. Both seeds read the earlier v5 A/B and Ink artwork and start C blank. Later edits to other rooms stay in those rooms. Preserve every inhabited version independently.

### Storage decision

In v9 each blank work carried nine complete 257-piece VectorFields. Eight had availability flags set to false. In v10 each inactive history Property begins as a one-piece white field. The flag determines whether the value is usable. White is also a legitimate painted color. The existing CopyValue action installs a full snapshot when the artist paints. The shifts carry unused entries down the stack too. A successful flag clear publishes a discard event through the existing afterWrite mechanism. Five authored release Laws recheck availability before replacing the vacated tail or discarded redo entries. The editable canvas always keeps its addressable grid. The 18 shared editing slots, three selection metadata transfers and four-step interaction remain.

No new production C++ was required. `scripts/author_home_neighbors.py` and `scripts/garden_room.py` opt in during First Mover authoring. This still uses the v9 bindTogether driver. Only test code measures fields or asserts history depth in C++. The release actions use ordinary authority checks. A refused cleanup can retain a large field. Multi-write history transitions under denial remain unproved.

### Measurements on this Mac

* After the same seven-original book walkthrough, Pixel Atelier’s native zone.ecform measured 27,494,221 bytes in v9 and 5,147,568 in v10, down 81.3%. Workloads with more live history will save less.
* A compact JSON array of one new work’s nine field payloads measured 1,598,869 bytes and 179,949 bytes respectively. This excludes identity, flags, Relations and room overhead.
* Run `python3 -B scratch/probes/garden_history_cost.py` after building earthcall_webgpu. The test-only [decoder](../../scratch/probes/garden_history_cost.cpp) starts a fresh process for each of three runs per version. It decodes the same pre-parsed nine fields through propertyValueFromJson and releases each batch of ten. Median cumulative seconds include field destruction. Peak resident sizes include process overhead and parsed input. Other desktop work was concurrent.

| Blank records decoded | v9 seconds | v10 seconds |
|---:|---:|---:|
| 10 | 0.154 | 0.0157 |
| 100 | 1.496 | 0.147 |
| 1,000 | 15.580 | 1.549 |

At 1,000 records the decoder visited 2,313,000 versus 265,000 pieces. Median process peak RSS was 112,066,560 versus 23,429,120 bytes on macOS. This measures a bounded decoder workload. Neither a thousand live Singulars, an end-to-end launch time nor a frame rate follows from it.

### Verification and limits

Run `python3 -B scripts/garden_room.py --compact --verify`. The ten-original walk fills all four undo levels, reverses them, restarts, redoes and branches, tests Clear, changes pages and restarts again. Check every original’s flags and field lengths in the native saves and retain all seven newborn identities across the processes. The same three phases passed on a disposable copy of the populated room. Eleven focused tests and the older selection, pins, gallery, save interruption and Sanctum walks passed. All 32 named PNG captures in the main walkthrough, books, gallery and pins directories matched v9 byte for byte. Person acceptance is open.

Space still scales linearly with the number of works and their available snapshots. All populated histories and canvases remain resident. A future pass should measure navigation and a complete save/load with 100 and 1,000 actual originals under an explicit memory budget. Investigate demand loading with durable keys, strong and weak observer lifetimes, permission rechecks, dirty state and interrupted publication. A compact placeholder may replace only a discarded value. Never use it as evidence that an unavailable but valid history was blank.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-20T20:11:31-08:00 PST.*


## On-demand history decoding

Zach asked to continue resource stewardship with populated history. [On Demand v10.1](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20On%20Demand.command) is a separate playable trial under `scratch/capture-verification/garden-room-exhibition-v10.1/data`. The First Mover seeds the room, Atelier originals, prototype, controls and Laws under Zach’s identity. Its A/B/C canvases and Ink texture matched v10. Both trials inherit earlier v5 A/B and Ink with C blank. Later edits in prior rooms stay there. The new history Properties have a different type. Preserve every existing room and launch this one with its own current host.

### What stays resident

A history slot is now a Law-readable string. An empty string represents unused storage. Each available step holds canonical tagged JSON for an independent VectorField. The working canvas remains a typed field. Selecting a work shares the strings without constructing the historical math trees. Saving, state-fact seeding and page changes can still read or copy the text. Explicit restoration constructs the requested field. There is no disk paging, transparent lazy Property or persistent cache of decoded steps. Authored code expecting a history subpath such as undo.astDefinition must first restore into a separate compatible field with the appropriate permissions.

### Device-driver boundary

The legacy codec channel accepts text. The native Property codec can round-trip fields but ordinary authored Maps could only copy the full typed field. In `ActionModel.cpp` the temporary driver extends existing CodecTransform with `fieldToJson` and `fieldFromJson`. It accepts non-null scalar and vector fields in whole plain dynamic slots. Decoding requires exact re-encoding to avoid accepting lossy fallback records. The codec works locally without placing private content in a shared channel. TransferPolicy still checks Read and Write for each source and destination. Access to encoded text discloses the snapshot. Author its jurisdiction accordingly.

The new value-only bindTogether form permits simultaneous shifts from the original state, including shared destinations. A codec group cannot rebind cells or write a destination twice, even through an alias. It stages all values before mutation and notifies afterwards. Undo and Redo encode the departing field, decode the requested field and shift availability and payloads together. The afterWrite extension admits a subsequent ordinary Sequence only after the grouped capture succeeded. The actual stroke and revision update remain separate writes. A later denied stroke can therefore still leave a captured step. No crash transaction, concurrent mutation or out-of-memory guarantee is claimed. PropheticRete records codec destinations with unknown range and avoids assuming a preceding sibling has already changed the inputs.

The Python First Mover chooses history depth, slots, timing and controls. The native action has no artwork vocabulary. Retire the driver when an authored composition can use the general Property codec with the same scoped admission, typed round-trip validation, staging, notification ordering and failure tests on both Atelier and an unrelated scalar field.

### Evidence

Run `python3 -B scripts/garden_room.py --deferred --verify` and `python3 -B scratch/probes/garden_history_cost.py --populated` from the main checkout on macOS. The test-only walkthrough exercises denied capture before a stroke, denied final destination on Redo, malformed archived text, successful retry, restart, branching and Clear. All ten saved canvases, availability flags and each available decoded history value matched the v10 sequence. The populated-copy walk also passed. All 11 focused CTests passed and 32 named native captures matched v10 byte for byte. A separate scalar-field witness in action_model_test exercises the native codec after a Law-text round trip.

The benchmark uses one current 257-piece grid and four populated snapshots of identical complexity plus four unused steps per record. It times native Property decoding and destruction from pre-parsed JSON, ten records at a time. Median over three fresh processes per version on this Mac with other work running. RSS includes process overhead and parsed input. This is a different workload from the v10 blank benchmark.

| Cumulative records | v10 seconds | v10.1 seconds |
|---:|---:|---:|
| 10 | 0.171 | 0.033 |
| 100 | 1.404 | 0.293 |
| 1,000 | 14.496 | 3.005 |

Median peak RSS at 1,000 was 67,878,912 versus 37,617,664 bytes. The decoder constructed 1,289,000 versus 257,000 pieces. Text escaping grew the real ten-painting walkthrough’s Pixel Atelier save from 5,525,044 to 5,712,664 bytes. Interactive restoration now pays for parsing, validation and construction. Measure click latency and full-room RSS with larger inhabited collections before selecting a default. Disk-backed history would also need durable references, policy checks on retrieval, eviction and interrupted publication tests.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-21T00:24:18-08:00 PST.*

## Disk-backed field history

Zach asked for many paintings with independent histories and for explicit disclosure whenever the architecture needs new C++. [Run Garden Room Archive.command](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Archive.command) opens a separate v10.2 room. Its initial Pixel Atelier originals A and B and Ink artwork come from the earlier v5 copies, with C blank. The prepared room under `scratch/capture-verification/garden-room-exhibition-v10.2/data` records Zach’s DID on the generated Laws. No later room edits sync into it. Preserve that entire data directory when copying or backing up.

**Temporary C++ device driver.** Existing file actions lack immutable publication with verified readback inside a grouped transfer. SaveSystem supplies that operation on POSIX. ActionModel and PropheticRete recognize two typed conversions. Authored Laws decide what to archive and when to restore. The driver accepts scalar and vector fields, so a simulation checkpoint can use the same mechanism. Retire this exception when general authored storage operations can express the same staging, admission, immutable publication and validation with equivalent refusal tests.

A populated slot holds a 73-byte `field-z1:` reference including the SHA-256 digest of canonical tagged field JSON. The file in `field-archive/<digest>` contains a four-byte big-endian decoded length and one zlib stream. Decoded input is limited to 16 MiB. Publication syncs a staged file, links without overwriting, then checks the stored bytes. Undo and Redo decode only the requested snapshot. Grouped Property reads and writes use TransferPolicy. A known key carries no independent per-file access policy or encryption. Failed restoration leaves the group unchanged without a popup. Unreferenced files can remain because earlier saves may still need them. No automatic reclamation or full power-loss guarantee.

**Evidence.** Run `python3 -B scripts/garden_room.py --archive --verify` in a desktop session. The disposable run covered absent and damaged files, successful retry after repair, restart and ten paintings. All 32 compared PNGs matched v10.1 byte for byte. Corresponding canvases, history flags and decoded snapshots agreed. Pixel Atelier’s zone.ecform plus all six retained files measured 4,050,664 + 16,703 bytes versus 5,712,664 previously, a 28.8% reduction in this fixture. This measures disk bytes only. Measure resident memory, latency and growth across much larger varied collections before extrapolating. The scalar ActionModel witness also covers denied reads, reuse, symlinks and incorrect content under a valid key. The session round-trip test now checks the existing .ecsave writer directly and retains old .ecform path loading.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-21T17:59:55-08:00 PST.*

## Invited workshop offers

Zach wants cooperating Zones to share Singulars and Properties while preserving earlier work. [Discovery v11](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Discovery.command) seeds a separate room in `scratch/capture-verification/garden-room-exhibition-v11/data`. It keeps v10.2’s v5 import rule and archive requirements. The new Zone file `zones/DawnStudy/zone.json` contains first-light, an original sunrise study authored here by Codex as First Mover under Zach’s DID. The seed also writes Pixel Atelier’s offers, Home’s Relations, controls and Laws, and the held Zone list in garden-room.json. Earlier rooms are untouched.

**Architecture.** No new production C++ in this pass. The Python First Mover explicitly invites providers. Each provider declares a directed Relation to its own member with offer.contract set to screen-vector-v1, offer.key, offer.caption and offer.field. The compiler validates the role, unique key, unique member and vector field tag, orders by key and generates the same Home interaction for A, B, C and Dawn. A new provider can use another field name. No provider-specific dispatch is needed in Home. The generated Dawn Law resolves `@viaZone(offer-dawn).via.presents-dawn.light`. TransferPolicy still decides the weak borrow for the actual request. Only the corresponding successful write can confirm the checkpoint.

**Limits.** Discovery runs once in the trusted seed. The existing C++ trial host holds invited Zones and coordinates checkpoints. Display supports seven choices and a common Screen domain. The seed author supplies compatible coordinates. Edit painting still opens Pixel Atelier. Pin current, Ink and sculpture retain their particular mechanisms. No ambient catalog, hot withdrawal, automatic revocation of an existing borrow or per-viewer offer filtering is implied. Next establish what a workshop may advertise to whom and how a disappearing offer affects a previously accepted pin.

**Evidence.** Run `python3 -B tests/zones/garden_room_offers_test.py` and `python3 -B scripts/garden_room.py --discovery --verify` in a desktop session. Three Python tests cover ordering, absent declarations, duplicate keys, capacity, bad routes and mismatched types. Native Home shared the exact light cell, retained it across restart and released it for A. A focused rerun with BorrowWeak denied preserved the empty frame, intent and checkpoint timestamp, then succeeded on retry. The full walk matched ten Home pairs. Against v10.2, 26 of 32 PNGs were identical and all six differences stayed within the new button (x 2215–2515, y 255–343 at 2560 × 1440). The prepared originals and Ink texture matched v10.2.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-21T18:31:30-08:00 PST.*

## Live offers and withdrawal

Zach asked for live discovery and withdrawal after the first-seed trial. [Live Offers v12](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Live%20Offers.command) gives Pixel Atelier one replaceable offer. The initial invitation and controls are seeded. The work itself can come into existence later. No new Law or host registration is needed for each newborn.

**Authored behavior.** Offer current copies activeWork into the workshop’s offeredKey. Choosing another page leaves the offer alone. Withdraw offer clears that workshop slot even if a different page is selected. Save & Home persists the workshop. Home shows Hang offer only while the wall is empty and the key is populated. A grouped action stages the key and display intent. An Everyone Law selects the original by book, painting status and key. The original requests a weak binding of its canvas to the wall. TransferPolicy still governs the borrow.

**Trial decision for Zach to judge.** Withdrawal ends the listing. It leaves an accepted pin attached to its own key. On reentry the Law attempts a fresh borrow under that key. Taking down the painting clears the pin. Independent routes such as Pin current and Hang A remain available on their own terms. Withdrawal is neither deletion nor automatic revocation. A different authored arrangement might require continuous permission or immediate release. This trial does not monitor revocations on an already attached cell.

**Temporary C++ dependency.** The Garden Room host previously required the observer to be the actor of every confirming write. A runtime original performs this write itself. For an explicit sourceActor receipt, scripts/garden_room_main.cpp finds a unique actor in the named Zone by matching the selector’s string to an object Property. It scans only on the routed request, before dispatch and again before confirming. It checks the actual actor, Law, request lineage and resulting shared cell. Existing receipts still require the observer. This is linear in provider objects and reads selector metadata directly. It is specific to this trusted host, with no new engine type or permission tier. Replace it with Law-visible evidence for a unique participant and its committed destination cell, usable for other shared fields such as a simulation checkpoint. The uniqueness check applies to the click receipt. Cold restoration uses the existing collection key invariant and has no independent duplicate-key proof for damaged saves.

**Data and evidence.** The isolated seed lives at `scratch/capture-verification/garden-room-exhibition-v12/data`. The workshop and Home JSON, interaction Laws and garden-room.json receipt record Zach’s DID with Codex as First Mover. The initial A/B/C canvases and Ink texture matched v11. The v5 import rule still applies. Keep the archive alongside the room. Earlier inhabited rooms are unchanged.

Run `python3 -B scripts/garden_room.py --live-offers --verify` with desktop access and `python3 -B tests/zones/garden_room_offers_test.py`. The three-process live check creates and offers page four, returns to A, rejects an ambiguous key and a denied borrow without checkpointing, retries, compares exact cell identity, withdraws, reopens, checks the retained image byte for byte, takes it down and offers another work. A separate follow-up should exercise many simultaneous offers and authenticated cross-Person withdrawal.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-21T18:42:08-08:00 PST.*

### What a withdrawn offer still carries

**Observed in v12:** after Withdraw offer and a cold reopen, strokes painted on the original still appear on Home's wall, while the easel reads "No offer". The accepted pin is a weak share of the original's canvas cell, so this follows from the design above. The existing hung/retained image comparison cannot detect it, because nothing is painted between its two captures.

**Open for Zach.** Withdrawal could mean that (a) nobody new may hang the work and the accepted wall keeps following it, as today, (b) the wall keeps the work as it stood at withdrawal, or (c) the wall gives it up. Each painter might choose. Do not turn today's result into an expected value before that is authored.

**Suggested next step, unbuilt.** Tell the painter that Home still shows the live work. The pin, its key and the display intent are already readable Properties, so a label Law beside `atelier-offer-status` looks sufficient, with no new C++.

Reproduce with `python3 -B scratch/probes/after_withdraw_probe.py` (desktop GPU, fresh throwaway seed, asserts no expected answer). Reflection: [The Easel Said "No Offer"](../../agent%20intercom/Claude%27s%20Monastery/The_Easel_Said_No_Offer.md).

*Claude Code / Claude Opus 5.6 / session `88900045-e544-4b83-a591-edf282c1f547` / 2026-12-21T22:11:30-08:00.*

## Independent listings and the live wall

Zach asked to continue live discovery and withdrawal. [Listings v13](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Listings.command) gives each Pixel Atelier original an independent listedAtHome Property. The blank prototype starts unlisted. Page selection shares the listing cell with the easel in the same group as canvas and history. List this and Unlist this affect only the selected work.

**What changed after Opus’s observation.** [The Easel Said “No Offer”](../../agent%20intercom/Claude%27s%20Monastery/The_Easel_Said_No_Offer.md) identified a missing experiment. A static copy and a live alias would both survive the old image comparison. The new probe reopens after unlisting and adds a stroke. The easel now says “Home follows this painting” when the wall’s authored selection tracks the current work. It describes intent, without certifying permissions, delivery or who actually sees a screen. Unlisting removes a work from rotation. A live pin continues receiving edits. This remains a trial choice for Zach.

**Mechanism.** Once the wall is empty, an event triggers a single Everyone sweep. The Law filters by collection, painting status, listing and nonempty key, then selects the smallest page above the last accepted page, wrapping to the smallest listed page. Each improved candidate commits its page and key together. The cursor advances on confirmation. A candidate must still be listed when borrowed. An accepted pin instead restores by key through TransferPolicy. Hang next never changes the editing page. The sweep costs linear work in the visited subjects with constant selection state. No new production C++ in v13. The v12 host receipt bridge still checks the source actor. This is one live provider and one wall, with the static Dawn offer still separate. Simultaneous listings across independent providers and revocation of continuing access remain open.

**Seed.** The isolated v13 data directory under scratch/capture-verification/garden-room-exhibition-v13 contains the updated PixelAtelier and SwatchHouse records, listing controls, prototype and interaction Laws. Codex is the First Mover under Zach’s DID. The existing v5 import rule applies. Keep the whole room data folder together.

**Verification.** Run `python3 -B scripts/garden_room.py --listings --verify` on a desktop and `python3 -B tests/zones/garden_room_offers_test.py`. The initial full walkthrough matched ten Home pairs. After adding the acquisition recheck, the three-process listings probe also refused a withdrawn candidate without checkpointing. It hung 4, 6, 2, 4, then after unlisting 4 it hung 6, 2, 6. The only changed pixels after the test stroke were within that square. Prepared A, B, C and Ink matched v12.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-21T22:51:23-08:00 PST.*

## Two live providers

Zach asked to begin extending the Garden Room to other Zones. [Providers v14](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Providers.command) keeps the existing direct exhibition route and adds independent Shape Garden listings alongside Pixel Atelier. Select a created solid before using List solid or Unlist solid. Save & return Home persists the workshop. Next solid cycles listed works. Unlisting preserves an existing exhibit. Remove sculpture clears the display and leaves the workshop’s listings alone. An empty rotation leaves the wall unchanged.

**What generalizes.** The Python First Mover emits the same rotation_candidate predicate for both workshops. A work above the cursor outranks a wrapped work, and lower rank wins within either group. Each workshop supplies its own identity, rank, membership and display actions. A painting uses its book and page with a weak canvas pin. A sculpture uses its edition, generated identifier and birth serial. The sculpture Law validates the simple offerOrder slot against gallery.serial because the grouped transfer requires plain Properties. It groups the winning identifier, serial, listing flag and best rank. Home copies expression, extent, rotation and color through its existing display Law. The display still updates separately from the grouped identity selection. Neither rotation requires changing the other workshop’s cursor.

**Scope.** No new production C++. The existing trial host still instantiates Shape Garden Law templates per generated identifier and confirms painting receipts. The shared ordering rule does not eliminate the separate adapters or establish universal discovery, atomic multi-field rendering or revocation. The next step is to declare provider roles and presentation requirements as data, then exercise a third provider without another branch in Home.

**Seed.** Codex as First Mover under Zach’s DID wrote the isolated scratch/capture-verification/garden-room-exhibition-v14/data tree. The ShapeGarden and SwatchHouse records include new controls, room-stamp adds listing Properties at birth, and garden-room.json contains the late-bound Law templates. The same v5 import rule applies. Initial A, B, C and Ink match the prepared v13 trial. This does not synchronize subsequent edits in other rooms.

**Verification.** Run `python3 -B tests/zones/garden_room_offers_test.py` and, on a desktop, `python3 -B scripts/garden_room.py --providers --verify`. The predicate test covers 24 traversal orders and 12 cursor positions. The native three-process check exercises both rotations, unlisting and an empty selection while checking the actual painted cell, sculpture identity and four display Properties. The full walkthrough matched ten Home image pairs. A focused follow-up denied the serial write while rotating, preserved the previous exhibit and succeeded on retry. It passed with both the blank fixture and a disposable copy of the populated seed.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-22T12:35:46-08:00 PST.*

## Scoped workshop declarations

Zach asked to carry the generalization experiment beyond paintings and solids. [Run Garden Room Tide.command](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Tide.command) opens v15. From Home, take down the painting, then choose Hang tide. Use Tide Studio to change between Ebb and Flow or unlist the work. Save & Home persists the workshop. Unlisting leaves an accepted live pin following subsequent edits. It does not mean that observation has been revoked.

The [Tide Studio seed](../../scripts/garden_tide_studio.py) supplies a mathematical seascape, its own buttons and Laws and an outgoing Relation to tide-window. It shares local key A with Pixel Atelier. A trusted seed invitation and the [screen offer compiler](../../scripts/garden_room.py) generate the doorway, display paths, release and return route, hang control and guarded observation. No new production C++. The C++ walkthrough is test-only. The existing receipt host remains necessary.

The isolated directory scratch/capture-verification/garden-room-exhibition-v15/data contains zones/TideStudio/zone.json, homes/SwatchHouse/home.json, their Laws and the garden-room.json recipe. Codex acted as First Mover under Zach’s DID. Tide Studio and the two pin Laws were checked at authority zero. The earlier v5 import rule remains. A, B, C and Ink in the prepared seed matched v14. Earlier rooms remain independent.

Run `python3 -B tests/zones/garden_room_offers_test.py` and `python3 -B scripts/garden_room.py --scoped --verify`. The three-process witness denies only the tide borrow, selects the other A, retries, unlists, edits, reopens and relists. See [the third workshop test](../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#the-third-workshop-test) for the scope of the result.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-22T13:11:59-08:00 PST.*

## Declared screen collections

Zach asked how far the workshops can generalize while preserving the things he painted. In [Collections v16](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Collections.command) an invited workshop declares how to recognize its works, order them and find the field to display. The choice of ascending ranks with wrap and continued display after unlisting is a trial design by Codex. See the [technical analysis](../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#declaring-collections).

The Python First Mover in `scripts/garden_room.py` reads an `offers-collection` Relation at first seed. `scripts/garden_tide_studio.py` supplies a selector and two new seascapes, Frost and Dusk. The seed adds selectors or selector Properties, offers, controls and Laws in the isolated v16 data tree under `scratch/capture-verification/garden-room-exhibition-v16`, including PixelAtelier, TideStudio and SwatchHouse. Zach’s existing DID is the recorded author, with Codex as injector. The prepared copy carries forward v5 paintings A and B and Ink, with C blank. It does not synchronize later work in other editions. Earlier rooms and the inhabited data home stay separate.

Run `python3 -B scripts/garden_room.py --catalogs --verify`. Ten Home view pairs matched byte for byte. A subsequent populated three-launch run with a targeted borrow refusal preserved both cursors and the previous wall cell on refusal, allowed a retry and restored the unlisted pin. C++ changes for this pass are confined to the walkthrough. The temporary host still checks binding receipts. Next, test a denied component of a Shape Garden projection before extending this contract beyond one field.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-22T15:44:39-08:00 PST.*

## Grouped sculpture projection

Zach asked to continue generalizing exhibition across Zones while preserving existing work. [Projections v17](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Projections.command) separates ranking from publication. Authored Laws accumulate the best rank, then the winner rechecks its eligibility and the display Relation. One group writes the identifier, serial, listing and four display Properties. The direct exhibit path uses the same operation. A standing refresh groups just the four fields. Position and labels follow success.

**Temporary C++ exception.** The old group accepts plain dynamic slots. The existing field and Object setters have additional effects and preconditions. The adapter in `ActionModel.cpp` allows matching whole Object copies for field expression, extent, rotation and color under TransferPolicy. The choices of route, participant, order and exhibited Properties remain authored. A replacement should let each registration declare a prepared write with guaranteed completion and delayed notifications. Require refusal and first-notification tests before extending it to other setters. See the [living report](../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#grouped-sculpture-projection).

The Python First Mover seeded `scratch/capture-verification/garden-room-exhibition-v17/data`. The manifest in `garden-room.json` contains the new ranking, selection, direct exhibit and refresh templates. Home and Shape Garden have the corresponding routing Laws and selector Properties. Zach’s existing DID is the recorded author and Codex the injector. The five Home templates were checked at authority zero. As in v16, v5 supplies the imported art. Prepared v16 and v17 canvases and Ink textures matched. Later edits in other editions do not synchronize. No inhabited saves changed.

After the direct exhibition test caught an unsupported dotted dynamic source, the prepared manifest received a single binding correction to the verified selector serial. Its previous bytes remain beside the trial data in `before-direct-serial.json`. The template’s action was compared to a fresh disposable seed.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-22T20:52:30-08:00 PST.*

## Orientation and exhibition feedback

Zach asked to continue the Home work and reported a double-click launch that appeared to do nothing. [Orientation v18](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Orientation.command) keeps the prepared launch path. Its separate data root is `scratch/capture-verification/garden-room-exhibition-v18/data`. The initial import matches v17’s initial A, B, C and Ink state. The later v17 A and C canvas records and Ink texture differ. Keep those originals in their edition until a Person chooses what to bring forward.

**Temporary C++ exception.** The authored operation `copyOrientation` uses the existing CodecTransform grammar, TransferPolicy and OntoMath’s selective affine composition. It stages the source basis with the destination scale and translation. The prior Euler setter and other editions retain their behavior. Replace this driver when Laws can describe a transformation over authorized input slots, declare all affected slots and commit a prepared group under one policy revision. Test rotation and transform access independently and reject degenerate or non-TRS inputs.

**Authored data.** The Python First Mover added `room-exhibit-notice` and its visibility Laws at Home. The selection templates in `garden-room.json` rank listing metadata before acquiring visual Properties. The Shape Garden birth Law in `laws/room-stamp/law.json` aligns the new object’s target with its actual resting pose once. Zach’s DID is the recorded author, Codex the injector and the checked Laws have authority zero. The prepared v18 corrections retained `before-metadata-ranking.json` and `before-resting-pose.json` beside the data directory. Earlier rooms and the inhabited data home were left intact.

Run `python3 -B scripts/garden_room.py --orientation --verify`. See the [living analysis](../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#orientation-and-exhibition-feedback) for the two failures that changed this design and the remaining evidence limits.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-22T21:47:43-08:00 PST.*

## Continuing a saved room

Zach requested the next pass on continuity between editions. [Continuity v19](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Continuity.command) starts from the played v17 room. At inspection v18 held its initial seed and v17 held the later artwork. The Python First Mover takes a one-time copy and applies the orientation and notice changes from the v18 declarations. There is no automatic merging or subsequent synchronization.

The only files amended under `scratch/capture-verification/garden-room-exhibition-v19/data` were `garden-room.json`, `homes/SwatchHouse/home.ecform`, and the `law.json` files for `room-solid-search`, `room-exhibit-request`, `room-unlist` and `room-stamp`. Home gains the notice object and its paint. The added Laws are `room-notice-true` and `room-notice-false`. Zach’s existing DID remains the author. The continuity manifest records Codex as injector. The other 622 source files, including the workshop saves and all 179 archive files, were byte-identical at publication. Neither source edition nor the ordinary data home was edited.

See the [technical analysis](../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#continuing-a-saved-room). No new production C++ was required. The C++ changes in this pass are for the disposable walkthrough. The prepared launcher uses the existing host and engine.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-22T22:02:10-08:00 PST.*

## Checked sculpture search

Zach requested the next pass toward generalization. I chose to test whether skipping a sculpture whose listing Home cannot read could silently change the answer to **Next solid**. This trial keeps the old selection until Home can account for every other work. A Person could separately author a rotation over only publicly visible listings.

[Run Garden Room Checked.command](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Checked.command) continues a closed v19 room once. The patch adds three selector Properties to SwatchHouse, changes the search Law in `laws/room-solid-search/law.json` and updates the candidate and accounting templates in `garden-room.json`. The Law author remains Zach’s existing Garden Room DID. Codex is the First Mover. No artwork was created or replaced. Keep v19 as a separate edition. The launcher never merges later edits.

The [living report](../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#checked-sculpture-search) records why the count works here and where it fails. Next, exercise removal and duplicate participation before relying on this method beyond the forge.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-22T22:28:23-08:00 PST.*

## Distinct sculpture contributions

Zach requested the next pass toward sharing this mechanism across Zones. I chose to reproduce the duplicate contribution risk from v20 with two different Laws speaking for one work. The [native comparison](../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#distinct-sculpture-contributions) confirms that the missing contribution was hidden in v20 and detected in v21.

[Run Garden Room Distinct.command](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Distinct.command) continues v20 once into its own directory. Only `garden-room.json` changes on preparation. Codex as First Mover revised the accounting Law template and added the reset template under Zach’s existing Garden Room author DID. During use the reset Laws create Home selector Properties named `counted-<source identifier>`. No sculpture needs to accept a write. Preserve both editions. The test duplicates never enter playable data.

Next, change participation between ranking and acquisition and check whether evidence still describes a single collection. Investigate an authored collection revision checked at commit and an existing grouped transfer of all required evidence before extending C++.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-22T22:50:29-08:00 PST.*

## Rechecking exclusions

Zach requested the next pass toward generalizing Home across Zones. I chose to ask how long Home can trust a work’s exclusion from the rotation. [The comparison](../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#rechecking-exclusions) shows both the relisting that v22 catches and the later change it still misses.

[Run Garden Room Recheck.command](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Recheck.command) uses an independent copy of v21. In `garden-room.json` Codex as First Mover added the recheck template and amended the candidate condition under Zach’s existing Garden Room author DID. The phase and reset belong to `laws/room-solid-search/law.json`. The SwatchHouse selector in `homes/SwatchHouse/home.ecform` gains `spent` and `rechecked`. No edits to the originals or ongoing synchronization between editions.

Next, test a single validation and publication step. First establish how each relevant writer participates, including creation, withdrawal, reordering and replacement. A revision can establish freshness only if every relevant change invalidates it and no intervening write can occur between comparison and publication. Preserve TransferPolicy checks. Use the late-change witness to reject any proposal that only moves the last read.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-23T10:23:39-08:00 PST.*

## Atomic listing publication

Zach asked for atomic validation and publication after the v22 late-change counterexample. That required new C++ in the Law engine. A separate Law can finish before the last permission callback runs. A validator inside the existing grouped copy can decide after that callback and immediately before the writes. This is the temporary device-driver boundary. The authored data still chooses the collection, required evidence and ordering.

[Run Garden Room Atomic.command](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Atomic.command) uses a one-time independent continuation of v22. Codex as First Mover patched only `garden-room.json` under Zach’s existing Garden Room author DID. Schema 5 adds a read set to the **Next solid** route and wraps the candidate’s seven existing writes in `validatedTogether`. Older trial hosts reject this schema. No originals or source Laws are rewritten.

See [the mechanism and desktop comparison](../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#atomic-listing-publication). The next generalization should let an authored Relation supply the participating owners and their lifetime. Before admitting shared cells, test retargeting, weak expiry, ownership changes and revoked read authority. Maintain one authority office and keep comparison inside the publication boundary. Do not infer a network transaction from a synchronous local commit.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-23T10:37:03-08:00 PST.*

## Shared cell publication

Zach asked to extend atomic validation to shared Property cells. The [implementation and evidence](../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#shared-cell-publication) use production C++ for generation, ownership and revision checks. The authored scope still chooses what matters. These checks run inside the existing validated group because an earlier Law cannot establish that a later permission callback preserved a binding.

The [Atomic launcher](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Atomic.command) continues the same room. No schema change, new save or migration. Next, decide when the entire history of a binding matters, including detaching and reattaching the same live cell. If needed, expose a per-binding revision and test every mutation route, including restore and transfer. Keep weak expiry non-owning.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-23T11:48:26-08:00 PST.*

## Relation continuity

Zach requested the next transaction pass. A listing may stay unchanged while the Relation through which Home displays it changes. The [technical report](../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#relation-continuity) gives the implementation and tests. The existing [Atomic launcher](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Atomic.command) still opens the same v23 data. No new authored beings or changes to the display contract.

I extended the C++ validation boundary because the authored predicate cannot by itself protect the interval after its last evaluation. The next step is to distinguish an authored requirement for one particular edge from a requirement for any matching edge. Preserve Zach’s route-sensitive jurisdiction distinction. Only the relevant authored act and route can establish whether two witnesses are interchangeable. Negative predicates need evidence that no matching edge appeared.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-23T14:56:40-08:00 PST.*

## Absence at publication

Zach requested the next pass after positive Relation continuity. I chose to test a route whose authored condition requires the absence of a matching edge. The [technical report](../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#absence-at-publication) records where the predicate applies and how it fails. The C++ change belongs inside grouped validation because an earlier Law cannot rule out a later insertion.

The [Atomic launcher](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Atomic.command) still uses the same room. Only the verification copy’s `garden-room.json` adds the negative condition to the candidate template under its existing author. Codex stages a synthetic `fixture-suspended` Relation there for the test. No new playable rule or save migration. Next, decide how compound expressions can select alternative sufficient evidence without an unrelated failed branch vetoing publication.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-23T15:02:21-08:00 PST.*

## Alternative Relation evidence

Zach requested the next pass on alternative sufficient grounds. I chose continuity of an entire initially valid branch for the first trial. A new branch can support a fresh attempt. This preserves the existing principle that different routes may express different acts. Switching an authored logical justification here does not switch the transfer route.

The [living report](../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#alternative-relation-evidence) records the production C++ change, limits and desktop comparison. Only the disposable copy of the candidate Law gains a test alternative under its existing author. Codex creates the two synthetic fixture Relations in that copy. The [Atomic launcher](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Atomic.command) resumes the same room.

Before supporting mixed Property predicates, decide whether evaluating additional branches is permissible for each act. Require specific evidence for a denied, unobserved or expired input. Do not infer permission from the existence of a second route.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-23T15:41:11-08:00 PST.*

## Mixed branch evidence

Zach asked for shared Property transactions across workshops and distinguished independently authored jurisdictions. This pass lets one Law explicitly offer different sufficient conditions for the same action. The implementation choice here is to preserve a successful alternative only when its own observations survive through publication.

New production C++ in ConditionModel and GroupedReadSet keeps optional observations inside individual branches. Garden Room maps an optional route readSet.alternativeSource declaration to a subject and keys on its source. The old global list could let a failed branch veto publication. The general mechanism needs no knowledge of sculpture selection. A future Law compiler could derive those declarations from resolved operands and their subject once participant lifetimes are explicit.

Codex added two temporary boolean Properties on ShapeGarden and a temporary fixture-allowed Relation from the view to ShapeGarden in the isolated trial. The trial modifies the existing Garden Room Law under its existing author in a disposable garden-room.json. No author or authority was added to the playable data. [Evidence and limitations](../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#mixed-branch-evidence).

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-23T16:21:37-08:00 PST.*

## Binding continuity

Zach asked for shared-cell transactions across workshops. A permission callback can disconnect and reconnect an observed slot without changing its final value, CellId, mode or revision. The existing authoring vocabulary has no observation of that interval. The engineering choice here is conservative for checked groups. Once a slot detaches, that capture cannot support publication. A fresh capture can succeed.

The new C++ observes Singular binding changes and bearer replacement for the current synchronous dispatch. It introduces no saved fields or permission rules. A workshop publishing a shared move annotation could use the same evidence. Which participants may leave and return remains an authored question. A later Law could specify whether a particular participant requires uninterrupted membership or just a match at publication. The present adapter compares the source Zone roster at two instants and pins its members. Mutable roster access still prevents a general continuity guarantee.

The disposable desktop probe temporarily uses an extra Object to keep the listing cell alive. Codex created this test fixture in memory only. [Mechanism, costs and verification](../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#binding-continuity).

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-23T21:12:02-08:00 PST.*

## Source roster continuity

Zach distinguishes a Person’s location from an authored Zone relationship and asks that the author determine the scope of a claim. This pass applies that distinction to one narrower question. Does a checked publication depend on uninterrupted participation in the source Zone’s ordered Object roster?

The new C++ records local roster revisions and closes mutable vector access. Garden Room can opt a route into a revision check. This temporary adapter uses the entire ordered projection as the dependency, including unrelated objects. A future Law could select a particular participant or Formation and declare its own interval. No general permission or location rule follows from this witness.

Codex changed the Next Solid route in a disposable garden-room.json verification copy only. The paired control keeps the existing route. Both reuse the existing Laws and authors. The playable v23 contract stays unchanged pending a human choice. [Mechanism and paired trial](../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#source-roster-continuity).

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-23T21:29:19-08:00 PST.*

## Named participant continuity

Zach’s jurisdiction distinction applies even to two observations about one Singular. An author may care about a work’s participation in a Formation while tolerating its absence from an ordered presentation, or the reverse. Previously the host could observe changes to an entire roster and could compare endpoint snapshots. Neither could establish this narrower claim.

Production C++ observes direct departures in Zone and Formation operations. The temporary Garden Room adapter pins and resolves named source Objects. This is reusable for other checked routes that have a pinned source, such as maintaining a named study in a chess collection. A future Law path could select an independent Formation and a Relation-supplied participant, with lifetimes pinned before observation begins. No new access right follows from membership.

Codex changed the Next Solid route in two disposable verification manifests only, using the original Laws and authors. The test releases and restores direct membership only in those copies. Formation release can remove involving Relations, so never use it to probe a Person’s live data. [Trials and limits](../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#named-participant-continuity).

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-23T21:55:35-08:00 PST.*

## Relation-selected membership

Zach asked for authored Relations to supply participants and independently selected Formations to supply membership requirements. A route can now name a role in one Zone and a Formation in a second. The original participant is resolved for this dispatch. Independent claims are conjunctive. Neither presentation focus nor a successful membership proof authorizes a transfer.

Production C++ shares the outgoing role resolution used by weak observation Maps. The temporary Garden Room adapter selects the two loaded Zones without activating either. The next architectural question is whether a given author also requires uninterrupted role assignment between the two observations. Cross-Zone membership restoration after a full restart needs its own evidence.

Codex supplied the test data under Zach’s request. Two disposable garden-room.json manifests add a featured-work Relation from ShapeGarden to one of its existing works and an exhibited Formation held by SwatchHouse. Both reuse the existing Next Solid Laws and their recorded authors. The verification harness decodes those fixture beings at runtime. The fixture records do not add Person authorship metadata. No playable save was edited. [Technical report and trial](../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#relation-selected-membership).

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-23T22:01:14-08:00 PST.*

## Cross-Zone membership after restart

Zach asked for the live Relation and Formation trial to survive restart. Its first disposable Home identity already contained a retained Formation, but the members had only local names. The workshop role had never been saved. The fixture decoder also ran at startup, so it could not establish continuity.

The new C++ adds a source Zone reference for direct borrowed Objects when the manager writes an identity. On cold identity-store hydration, a holder using those references delays its stored graph until the source rosters exist. The existing dependency and concrete-kind decoder reconstructs the group. Legacy local records retain their existing behavior. A reference that cannot be resolved uniquely must not fall back to the current Zone, a same-named local Object or an active-world lookup.

Codex added a verification-only writer for the previous two disposable trials under Zach’s request. It uses the existing authors of the Garden Room Laws, records no new Person author, and saves the featured-work Relation in ShapeGarden’s zone.ecform and the exhibited Formation in SwatchHouse’s home.ecform. Fresh processes receive the route without membershipFixture. [Restart evidence and open limits](../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#cross-zone-membership-after-restart).

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-23T22:09:10-08:00 PST.*

## Coordinated Zone saving

Zach asked for protection against a process ending between related saves. The engineering choice is to complete a committed group on restart. Before commit the previous identities stand. After commit, a single pending record supplies the prepared documents. Any unrelated file version blocks automatic recovery. This decision does not grant a Law new authority or make all Zones participate in every save.

New production C++ separates preparation from publication, stages shared Material and Law roots, and uses the existing single-file rename for a group journal and each identity. One route save list supplies the group. Shape Garden and Home are explicitly paired in the existing disposable verification scenario. No new Person, Law or inhabited save was authored. [Protocol, restart tests and limits](../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#coordinated-zone-saving).

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-24T08:48:56-08:00 PST.*

## Radiance painting recovery

Zach requested continuation after the Radiance redesign. The [three-process trial](../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#radiance-after-an-interrupted-save) on merge `4088ec77a` exercises a 17 × 16 work through ordinary Save & Home, a deliberately grouped interruption and restored Home pin. Only the probe defers the separate playable checkpoints. The following pass checks pin independence across sizes.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-24T09:19:31-08:00 PST.*

## Independent painting recovery

Zach requested the next pass. The [paired recovery trial](../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#independent-wall-and-easel-after-recovery) now forks after ordinary Save & Home. In one branch a second original occupies the easel when the writer exits. The recovered Home image is identical across branches and the native cell checks distinguish the two originals. The next experiment isolates suspension of the observation from unlisting.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-24T09:32:19-08:00 PST.*

## Suspension and permitted return

Zach requested the withdrawal pass. The [scoped suspension trial](../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#suspending-one-observation) keeps the selected original while releasing its view, then governs the next borrow independently of the requesting Law’s lifetime. The existing discovery contract remains intact. The next trial adds a persistent condition to this restoration route. Durable governance and who may suspend which views remain separate author decisions.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-24T09:43:46-08:00 PST.*

## Persistent pause and live return

Zach requested the cold-start pass. The [authored restoration condition](../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#persistent-pause-and-live-return) survives restart, clears live and leaves a new borrow subject to TransferPolicy. This isolated trial uses the existing Home checkpoint and Law interpreter. The next pass challenges partial refusal of the pause itself.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-24T10:26:15-08:00 PST.*

## Atomic pause under partial refusal

Zach requested the next pass and flagged Living Ink. The [grouped observation trial](../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#atomic-release-of-a-view) adds weak Map admission to the shared group compiler. It retains the sequential failure as a control. The durable pause now uses one authored group. Separate Screen output operations in Living Ink require their own admission and notification analysis before making a similar claim.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-24T14:13:51-08:00 PST.*

## Existing Screen paths and a failed replacement

At Zach’s request, the [Screen handoff trial](../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#a-refused-screen-handoff) exercises the two outcomes discussed with Claude Opus 5.6. The authored group redirects a weak observation and two existing Screen slots. A separately completed withdrawal must remain effective if replacement fails. Next test a withdrawal during admission and determine how optional Screen paths can be created or removed under the same publication guarantee. Living Ink remains on its own branch.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-24T15:29:47-08:00 PST.*
