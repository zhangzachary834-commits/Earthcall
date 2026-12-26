# Authored active-Zone ordering and bounds-derived containment — implementation plan

**Main-checkout documentation import, 2026-11-30:** This document was brought over from `/Users/zacharyzhang/.codex/worktrees/active-zone-ordering/Earthcall`. Its implementation files and dated execution evidence remain associated with that checkout; this documentation transfer does not import code, scripts, tests, or saves, or certify the current main checkout. Run any historical reproduction commands from the stated source checkout.

**Status:** [Court characterization and generic graph substrate implemented](../audits/AUTHORED_ZONE_ORDERING_PHASE0_AND_GRAPH_SUBSTRATE_2026-12-01.md); the containment, authored policy and permission-context runtime migration remains proposed.
**Commissioned by:** Zachary Zhang, following his correction that priority structures must be authorable over active Zones, and that Person containment follows constituted Properties and bounds rather than Zone switching.
**Recorded by:** Codex · GPT-6 · session `01a1fc29-5539-7f12-bc32-783dde165cfc` · 2026-11-25T23:02:27-08:00.
**Source baseline:** default-based checkout at `b41232934`, with the Nov. 25 architectural correction already in the working tree. Source inspection and document checks only in this pass.

This continues [Zach's containment and ordering correction](ZONES_AS_MATHEMATICAL_BOUNDS_PLAN_2026-09-23.md#author-correction-on-containment-and-active-ordering-2026-11-25) and the [ActiveZones integration plan](ACTIVE_ZONES_AND_CROSS_ZONE_INTEGRATION_PLAN_2026-11-09.md). It supersedes their primary-Zone assumptions wherever they define location, precedence, or implicit destination. It preserves the already useful multi-Zone working set and Property-cell machinery. The motivating counterexample is the [Court permission audit](../audits/CONFLUENCE_COURT_SIXTH_ONE_AUDIT_2026-11-23.md#review-of-the-audits-architectural-assurance): presentation selection changes the inferred target Zone of an unchanged Property read.

Zach supplies the ontology, the permission to retain derived containment in C++ fields, and the requirement that ordering be authored. This plan proposes the representation, migration sequence, and verification gates. Proposed vocabulary and particular priority examples below are not additional human decisions or existing APIs.

## 1. The completion contract

A Person can satisfy several Zones' bounds at once. Selecting a view, mounting a capability, reordering storage, or saving a Zone does not change that fact. Changing a relevant Person Property or a Zone's bounds can change it. Active Zones may include Zones that do not contain the Person. Authored structures determine precedence for the operation at hand; machine enumeration order supplies no authority.

| Concern | Source of truth | Must not stand in for it |
|---|---|---|
| Containment | Zone-constituted Property readings, valid coordinate interpretation where needed, and bounds | Selected viewport, store, joined-Zone list, active-vector head |
| Activity | Explicit activation requests and authored activation Laws, with retained dependency holds | A claim that the Person is inside every active Zone |
| Precedence | Applicable authored ordering among active Zones, subject to existing authority | Pointer order, load order, deepest bound, identifier sorting |
| Act jurisdiction | Proven applicable contexts for this actor, Law, bearer, path, and operation | First Zone whose view includes the bearer |
| Custody | Explicit storage destination and canonical live identity | Bounds membership or rendering reach |
| Presentation | Authored presentation intent and available channel data | Person location, authorization, or a universal write destination |

Do not add a Zone-kind enum, a domain-specific priority class, a new permission office, or an `@active-zones` Singular. `ActiveZones` remains a machine working set. Existing Singulars, Laws, Relations, Formations, and Properties carry authored meaning. Zach's temporary C++ exception for the first two memory Laws does **not** authorize hardcoding Zone policy.

## 2. Verified migration seams

Paths below are relative to the repository root; symbols, not old line numbers, identify the work.

| Current source | Observed coupling | Required change |
|---|---|---|
| `src/ZonesOfEarth/ZoneBounds.cpp`: `residenceOf`, `coordinatesIn`, `locate` | Person residence is `_zones[_currentIndex]`; it chooses the coordinate root; failed coordinate evaluation falls back to a residence chain | Separate coordinate interpretation from storage and presentation; return explicit unresolved results instead of invented membership |
| Same file: `installZoneReadings` | `zoneId` selects the last located Zone; `zonePath` joins an overlapping set as if it were one path | Add plural readings; isolate legacy projections and migrate their consumers |
| `src/ZonesOfEarth/ZoneManager.cpp`: `switchTo`, `syncActiveZonesOperands` | Selection swaps Law closure, rebuilds an inherited object view, emits entry/exit, and becomes the first active operand | Separate lifecycle operations and publish containment edges from bounds changes |
| `src/ZonesOfEarth/AuthorsOfLaw/ActiveZones.{hpp,cpp}` | `primaryZone()` returns vector front; `addRelation` can use it as destination | Order-independent enumeration; explicit or authored destination resolution |
| `src/Singularity/TransferPolicy.{hpp,cpp}` | `AccessContext` holds one origin/target Zone; `resolveZoneForBeing` returns first active membership | Preserve plural candidates and resolve through authored context, without dropping existing guards |
| `src/Person/Person.hpp` | `_joinedZones` records voluntary joins | Keep that meaning separate from derived bounds containment |
| `src/Singularity/Core/EngineRender.cpp`, `EngineUpdate.cpp` | Rendering, update, removal, and relation application still use `mgr.active()` | Give each consumer the appropriate presentation, execution, or custody set |
| `src/Singularity/Network/WebSocketServer.cpp`, `Foreign/API/EarthcallAPI.cpp`, `FirstMoverOntology/FirstMoverWindowTools/CreatorConsole/ZonesConsole.cpp` | Single selected-index assumptions in external/UI surfaces | Expose separate facts and make mutation destinations explicit |

This is a starting map, not an exhaustive caller inventory. Phase 0 must search all source, tests, authored Law fixtures, and codecs for `switchTo`, `active()`, `currentIndex`, `primaryZone`, and the three legacy world readings.

## 3. Representation and evaluation

### Author correction: the authored shape of jurisdiction precedes conflict — 2026-12-03

Zach moves the question upstream: first establish **the shape of jurisdiction the Person intends to author**. A declaration may govern a path, a set of paths, an access route, a presentation/configuration, or the state defined through them. Identifying one effective target does not erase these authored distinctions. The supported representation must preserve their expressibility rather than decide in C++ that every permission is route-independent.

Zach's first example is an intentional distinction: “you cannot view ___ through ___, but viewing it through other ways is fine.” Court-denied and Copper-allowed can fulfill that authored constitution. Different access decisions for the same underlying referent do not by themselves establish either a conflict or a bypass. The existing Court witness establishes presentation-sensitive inference; it does not establish which scope its author intended. Whether the implementation faithfully expresses an authored route condition is a further verification question.

His second example concerns incompatible definitions: one path/configuration defines a state, and another defines a mutually exclusive state of that same governed thing under overlapping applicability. His third concerns exclusivity: one path/set exclusively defines a state, while a different path/set makes an incompatible exclusive claim. Those are conflicts where the claims actually overlap and cannot hold together. Distinct states, disjoint conditions or different occurrences must not be conflated. These last scope checks elaborate Zach's examples; no new hardcoded jurisdiction category or conflict-resolution policy is admitted here.

The implementation sequence is therefore: preserve each authored declaration and its scope/conditions, establish its governed state or act and the relevant path/referent equivalences, determine whether applicable claims are jointly satisfiable, and only then invoke the existing authority/covenant/conflict machinery where a contradiction exists. Missing scope information is unresolved applicability, not proof of conflict. Compatible contributions remain compatible even if no ordering distinguishes them. Unsupported cases remain explicitly unresolved rather than being declared compatible by an incomplete analysis; this correction installs no general-purpose satisfiability solver.

Verification must include both an explicitly route-sensitive read (different permitted outcomes are intended) and an explicitly referent-wide restriction (a different route cannot evade its declared scope). State/effect and exclusivity witnesses must identify the same governed thing and overlapping context before claiming contradiction. This supersedes blanket “all aliases/focus changes must have the same permission result” readings of the earlier plan and the December 1 checkpoint's proposed compatibility question. It preserves the independence of bounds-derived Person containment from presentation selection.

*Human origin: Zach's correction in this chat. Recorded by Codex / GPT-6 / session `01a2343a-a903-7b91-9fee-700d248442dd` / 2026-12-03T14:56:22-08:00. Authoring/verification contract correction; no production policy or inhabited save changed.*

### Authorial tenet: coordinates, residence, and containment — 2026-11-30

Zach distinguishes the objective mathematical coordinate-space of the physical 2D Screen or represented 3D world from the semantic claim that an avatar representation resides at a coordinate or is inside something. Coordinate arithmetic and the admitted substrate's coordinate operations supply invariant mathematical structure. The attribution of those coordinates to a represented being as its location, and the categories through which that location counts as residence or containment, require constitution. A computer does not acquire those human meanings merely by storing numbers or drawing pixels.

There are three distinct obligations:

1. **Coordinate substrate:** specify the mathematical domain, frame, and supported operations. Within that specified domain the mathematics is objective; a represented 3D frame does not itself establish a person's physical-world location.
2. **Constituted residence:** identify what makes these coordinates the location of this representation, and what “resides at” means. Zach admits either authoring that category in-world or explicitly coding it as a constitutional invariant category. A preexisting `position` field, rendering transform, or storage-residence shortcut does not by itself establish that constitutional admission.
3. **Derived containment:** evaluate whether the constituted location/other relevant Properties satisfy the containing thing's authored constitution and bounds. The evaluation can be objective while its definitions and inputs are authored and contingent. Which anchor or extent represents the avatar, which Properties constitute the Zone, and what relation counts as “inside” must be identified rather than silently supplied by the engine.

For example, a point-in-bounds calculation can have a determinate answer. Whether its point denotes an avatar's feet, its center, or some other authored reference, and whether that point suffices to count the avatar as inside a room, are additional semantic commitments. This example elaborates Zach's distinction; it does not choose one rule for Earthcall.

**Implementation consequence:** Phase 1 must declare the semantic constitution of each residence/containment reading as well as its coordinate binding. Where a category is admitted as a constitutional invariant, document that admission and its scope; where authored, preserve its identity, provenance, and dependencies. Zach has allowed both routes, without selecting a new invariant category in this correction. His earlier permission for hardcoded fields retaining derived containment authorizes storage of the result, not an implicit hardcoded definition of residence. These are separate permissions.

Add a witness in which the same coordinates and unchanged rendered geometry participate in two explicitly different authored containment predicates, yielding their respective determinate answers. Changing such a predicate invalidates its derived reading without necessarily moving the representation. Undefined semantic constitution remains unresolved; it must not be filled in by viewport selection, custody, or an existing field name.

*Human origin: Zach's philosophical correction in this chat. Recorded and applied to the implementation plan by Codex · GPT-6.2 Astra · session `01a1fc29-5539-7f12-bc32-783dde165cfc` · 2026-11-30T13:48:09-08:00. Documentation only; no new constitutional category or runtime behavior is installed.*

### 3.1 Constituted Properties and coordinates

The evaluator asks each candidate Zone which Properties constitute its dimensions and whether their interpreted values satisfy its bounds. It must support non-spatial Properties; `position.x/y/z` is one authored binding, not the definition of a Zone. Candidate discovery cannot be restricted to active Zones: that would make activity determine containment again.

Coordinate provenance describes how a Property value is interpreted, not where a Person is contained. For translated spatial bounds, propose an authored binding between a Property tuple and its coordinate frame using existing Relations/Properties. A Person may carry multiple such bindings for different domains. Do not introduce a mandatory single `person.zoneId` or reuse storage residence as a universal frame. The exact bearer, vocabulary, and admission of these bindings are a Phase 1 design gate; direct scalar bounds need no invented spatial frame.

For each Zone return a proved inside/outside result or an explicit unresolved evaluation with its cause. Missing axes, denied reads, nonnumeric or nonfinite values, invalid transforms, unloaded required definitions, and cyclic `within` chains must not fall back to the selected Zone or count as proved outside. Preserve existing supported bounds mathematics; do not silently introduce epsilon bands, hysteresis, rotations, or units conversions. Establish their contract before adding them.

Completeness is relative to the known candidate definitions. Report incomplete discovery when necessary; never advertise a loaded subset as containment in every possible persisted Zone. Evaluate independent roots when their authored bindings are available. No implicit transform exists between unrelated domains. Preserve the existing ancestor-bound conjunction for authored `within` containment; a bad parent chain yields an explicit unresolved result.

### 3.2 Retained containment and events

Use Zach's admitted hardcoded derived-state fields on the existing Person vessel for the last evaluated membership and evaluation status/revision. Exact Property names and collection encoding are proposed in Phase 1 using existing PropertyValue conventions. Register them as Law-readable and genuinely read-only; no constructor call to `buildProperties`. Do not persist the derived set as authoritative state. Persist its authored inputs and recompute after hydration.

Keep the evaluator usable for other Singulars without adding separate containment models. Store durable identifiers or lifetime-safe references in retained results; unloaded/replaced Zones must not leave dangling pointers. The published result and its revision must describe one coherent input snapshot.

Compute edge differences between resolved membership snapshots. Enter/exit means a proved bounds transition for a named subject and Zone. A change from inside to unresolved reports uncertainty rather than asserting an exit. Initial hydration establishes a baseline; bootstrap publication, if desired, must be named separately from physical entry. Presentation focus, mounting, or repeated unchanged ticks produce no containment edge.

### 3.3 Authored ordering over active Zones

**Proposed authoring form:** an existing Formation identifies participating Zones; directed Relations between those Zones express precedence within an authored operation scope. The scope identifies the relevant operation/path or purpose, using existing authored vocabulary. An existing Law selects or derives the applicable structure. Authorship and authority govern edits through the existing mechanisms. This is a proposal to validate against Formation/Relation codecs and Law actions before freezing exact Property paths or Relation Lexeme identities.

At an operation boundary, restrict the applicable structure to active, eligible Zone endpoints, then derive its partial order. Preserve incomparable candidates. A topological traversal may compute the order; an incidental traversal order must never select a winner among incomparable candidates. Cycles, dangling references, conflicting applicable structures, and insufficient scope produce a diagnostic, not an ID-based winner. Validate incrementally where possible; bounded traversal and generation-keyed reuse are substrate mechanisms, while priorities and scope remain authored.

Do not impose one universal total order on rendering, creation, execution, and Property access. Nor does ordering alone grant an operation: TransferPolicy tiers, Law authority, Person consent, and jurisdiction still apply. Whether two aliases or qualified routes denote equivalent acts for authorization follows the authored scope. A referent-wide restriction survives alternate routes; an explicitly route-sensitive permission may distinguish them. Determine compatible versus contradictory claims before asking an order to resolve a conflict.

The [Second Person framework §3](../architecture/ourverse/SECOND_PERSON_FRAMEWORK.md#3-axis-three-horizontal-law-conflict) already specifies jurisdiction, authored covenant, then loud mutual refusal for unresolved equal-authority conflicting writes. Preserve that contract; this plan does not invent a global deny-wins policy for every access operation. Incomparable operations may proceed together when their effects are proved independent. A consumer requiring a unique winner or destination must surface unresolved ambiguity before mutation.

### 3.4 Permission context and bootstrap dependency

Extend the existing AccessContext/TransferPolicy route to carry applicable origin/target candidates and the evidence used to resolve them. An explicitly supplied Zone is a claim to validate, not permission to omit other applicable constraints. Matching existing `originZoneId`/`targetZoneId` rules against plural context and composing their decisions requires a documented compatibility contract in Phase 4. Preserve existing serialized rules; do not reinterpret an ID as custody or as all geometric containment without specifying and testing that migration.

Break the potential cycle: containment reads Properties; Property access may consult jurisdiction; jurisdiction may consult containment. Likewise, ordering inputs cannot recursively authorize their own read or edit. Phase 1 must define the internal evaluation context and bootstrap reads within TransferPolicy, with bounded recursion and transparent unresolved results. Do not bypass all policy with raw getters or silently reuse stale permissions. Existing Kernel protections and the two memory-policy First Movers remain enforced.

## 4. Incremental implementation sequence

The [early digital Home plan](EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md) supplies a working set of existing activities for these phases. Its first release tests one shared swatch and an exhibit across a fresh restart. The full migration still requires the Court, permission and consumer checks below. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-11T16:31:45-08:00.*

Each phase has a reviewable result and an exit gate. Use the [Law migration ladder](../architecture/law/LAW_MIGRATION_FRAMEWORK.md#2-the-migration-ladder): legibility, decision events, authorable inputs, authored displacement, then deletion of superseded C++ decisions. These phases organize the work; they do not waive those rungs.

### Phase 0 — Preserve the counterexample and classify consumers

- Preserve the audited Court denial/presentation-reorder observation as a durable characterization; establish intended scope before classifying it as a bypass, then add separate route-sensitive and referent-wide contract witnesses for Phase 4.
- Inventory every legacy selection consumer and classify it using §1. Include remote endpoints, save selection, tests, Law text, renderer, picking, audio, physics, and creation.
- Record baseline focused test results from this checkout. Use isolated data roots and preserve the Court's existing shared-cell/provenance checks.
- **Exit:** reproducible presentation-sensitive context inference, with authored scope still to establish; caller inventory with migration owner/phase; existing failures distinguished from new regressions. No claim that the new contract is implemented.

### Phase 1 — Freeze the authoring contract and expose inputs

- Specify concrete Property paths, existing bearer/Formations/Relation vocabulary, lifetime behavior, serialization shape, and authority checks for coordinate bindings, activity requests, and ordering structures.
- Specify how authored declarations preserve path/configuration scope, state-definition and exclusivity commitments; establish their applicability and compatibility before routing any conflict to resolution, following Zach's December 3 correction.
- Register the relevant existing hidden/derived state and establish decision-observation events before displacing policy. Keep `ActiveZones` itself non-Singular.
- Resolve the evaluation/permission dependency in §3.4 and expose unresolved outcomes. Author an isolated Court fixture with explicit coordinate bindings and a scoped ordering example; do not mutate inhabited saves.
- **Exit:** readable authored fixture plus schema/codec and admission tests; no new domain class/enum or second permission system. Any remaining human semantic choice is named specifically rather than guessed.

### Phase 2 — Make plural containment independent of selection

- Refactor `ZoneBounds` around explicit constituted-Property evaluation. Remove the Person `_currentIndex` dependency from the new route; keep custody queries separate.
- Introduce registered derived membership/status on Person and plural Law readings. Recompute on relevant input changes and before authoritative consumers can use stale state.
- Keep legacy `zoneId`/`zonePath` only as documented compatibility projections while their callers migrate. They must not feed jurisdiction, consent, or new location logic. Ambiguous plural membership must not silently become a unique Zone.
- Publish subject-bearing containment edges from coherent evaluations, adapting old event consumers explicitly rather than changing their subject meaning in place without migration.
- **Exit:** overlap, non-spatial bounds, invalid data, separate coordinate domains, lifetime, and mutation witnesses pass; focus and mounting permutations leave membership unchanged.

### Phase 3 — Activate and order through authored data

- Separate resource closure acquisition/release from focus changes. Deduplicate shared Laws and retain them while any authorized holder needs them. Acquire and validate complete new Law/Material/Relation dependencies before publishing an activity change; failed preparation preserves the prior valid state.
- Bind the Phase 1 authored structures to activity and scoped ordering. Hold/mount can supply explicit activity reasons without implying containment. Any rule connecting containment to activation must itself be authored.
- Build derived precedence from current active operands and authored structure revisions. Distinguish set membership revisions from order/structure changes so all dependent caches notice without accidental precedence.
- **Exit:** author/edit/reload two distinct valid orderings and observe their scoped effects; insertion order does not decide them. Cycles, removal, missing endpoints, and shared closure lifetimes have refusal/retention witnesses.

### Phase 4 — Close the permission-context hole

- Replace first-match `resolveZoneForBeing` in the production access route. Retain all applicable candidates until the authored scope/order resolves the operation; remove view-bag membership as implied authority.
- Define and test compatibility for existing scoped policy records and contexts using Zach's December 3 scope correction. Preserve intentionally route-sensitive outcomes; prove that reordered views, qualified aliases, and forged explicit context cannot evade a restriction whose authored scope still applies.
- Include source and destination checks for Copy, FollowPath's Read, and Read/Write/Share/BorrowWeak/TransferUnique/Derive. Keep Kernel/body guards intact. AddProperty/RemoveProperty mediation and actor/accounting gaps remain explicitly tracked; this phase alone does not establish universal memory AAA.
- Register a readable decision diagnostic containing operation, participating Zones, governing Laws/order evidence, and refusal reason, subject to existing read authority. Distinguish it from a durable security audit log.
- **Exit:** the Court fixtures distinguish intentional route restriction from referent-wide restriction and incompatible/exclusive state claims; irrelevant enumeration changes cannot alter authored meaning, and unresolved applicability cannot become an unmatched-open allow or a proved conflict.

### Phase 5 — Migrate execution, presentation, creation, and storage callers

- Engine update gathers the authored execution set; rendering/picking/audio gather the appropriate presentation reach. Deduplicate canonical Singulars. Shared objects/physics bodies must not tick, collide, fire Laws, render, or receive a click twice merely because multiple Zones expose them.
- Creation and Relation registration receive an explicit destination or an authored resolution; remove `primaryZone()` fallback. Save operations name custody destinations and preserve the Court's ancestor-view filtering and provenance.
- Migrate Network/API/console surfaces to distinguish contained Zones, active Zones, presentation focus, and save destination. Foreign mutations continue through ForeignActuationGuard. Preserve ordinary viewport navigation without falsely publishing Person entry/exit.
- Replace `switchTo` with narrowly named lifecycle operations. Retain a deprecated adapter only for inventoried legacy callers and document exactly what it does. No compatibility adapter may restore implicit location or permission precedence.
- **Exit:** production Engine, API, and pointer flows exercise the new routes; caller inventory has no unclassified primary-selection dependency; removal/reload causes no double update or dangling reference.

### Phase 6 — Restart continuity, measured scale, and retirement

- Round-trip authored bindings, activity intent where durable, and scoped ordering; rebuild containment, effective activity, precedence, and lookup caches. Loading authority remains clamped to 0. Missing/malformed policy cannot silently restore machine-order selection.
- For existing saves, prepare a versioned patch-only migration with preview, retained original, no-erasure verification, and atomic replacement. Preserve Object/Material/Relation identities and authorship. Require the actual save owner's authorization before applying it to inhabited data.
- Independently loaded Zone-file canonical identity/shared-cell custody remains a separate persistence task. This migration must not claim to solve it. Keep the Court's one-cohort topology control and independent-load negative control.
- Measure candidate evaluation, unchanged-state reuse, ordering rebuild, and update deduplication across growing Zone populations. Keep the exact evaluator as oracle. Only add an index that cannot exclude a potentially containing Zone; invalidation failures must be caught before performance claims.
- Delete superseded decision bodies after their authored replacements and consumers pass. Publish a new dated audit, update the derived-state ledger and guidance, and complete Person verification separately from automated results.
- **Exit:** clean restart plus native workflow witnesses, measured cost report, and no remaining authority/location use of `switchTo`, selected index, or vector-front precedence. Any retained presentation adapter is named and bounded.

## 5. Derived-state and consistency contract

The [performance addendum](ACTIVE_ZONE_ORDERING_AND_CONTAINMENT_PERFORMANCE_ADDENDUM_2026-11-30.md) develops the Court experiment, dependency and disclosure witnesses, and a linear traversal for finding maximal eligible Zones through inactive intermediaries when the authored order is transitive. Its economic gates are proposed. — Codex · GPT-6.2 Astra · session `01a22f3b-ee8c-7a80-ba9f-fb61170a9a6e` · 2026-11-30 17:38 PST.

Add these rows to the [Derived-State Ledger](../architecture/law/DERIVED_STATE_LEDGER.md) when their implementation lands; this table is a required design, not a claim that caches exist.

| Derived result | Inputs and invalidation | Required consistency witness |
|---|---|---|
| Person containment/status | Every constituting Property, alias binding/value generation, dimension paths, bounds, frame binding/placement/parent chain, read-authority changes, candidate discovery and Zone lifetime | Mutate each input through its production route; next dependent read sees the new result or explicit unresolved status |
| Effective active operands | Authored activation intent, holds, dependency closure, referenced Zone/Law lifetime | Release one holder while another retains the same resource; preparation failure leaves prior coherent state |
| Scoped precedence | Authored graph membership/edges/scope/authority, active set, relevant actor/operation context | Reorder storage without change; edit an edge and observe change; cycle refuses without arbitrary winner |
| Access decision/context | Bearer/alias identity, actor/Law, path/op, applicable jurisdiction, policy and precedence revisions | Same-tick policy revocation or bounds edit cannot leave a cached allow usable |
| Enumeration and path lookup | Active/canonical membership, names, Relation generations, destruction/reload | Ambiguity refuses; one live pointer remains one operand; stale qualified roots do not survive replacement |

Publish only complete snapshots. Dependency-triggered recomputation must have a defined phase relative to Law evaluation; a mutation invalidates dependent decisions before the next affected access, including within the same tick. Initially use the exact evaluator where dependency completeness is unproven. If recomputation cannot settle within existing bounded evaluation limits, report unresolved rather than carrying an old authorized answer forward. Permission caches may be omitted until their complete dependency contract is demonstrated.

## 6. Verification matrix and shipping boundary

| Witness | Required result |
|---|---|
| Person in Court overlap, then copper-only, then neither child | Correct plural membership and exactly the resolved transition edges |
| Non-spatial bound on a registered scalar Property | Membership follows that Property with no 3D movement |
| Focus, mount order, load order, and active enumeration permutations | Containment stays unchanged; permission changes only where the altered route/configuration is an authored input |
| Authored scoped precedence reversed, disabled, restored | Relevant operation follows authored change; membership stays unchanged |
| Incomparable contenders and cyclic ordering | No accidental winner; independent effects proceed only when proven independent; ambiguous writes refuse transparently |
| Same cell through parent/child qualified paths and shared/weak aliases | Explicit route-sensitive and referent-wide scopes each retain their intended meaning; weak writes remain refused |
| Different route permissions, incompatible state definitions, and competing exclusive definitions | Route difference alone is not conflict; overlapping incompatible claims on the same governed state/act are identified before resolution |
| Property/bounds/axis/frame edit, authority revocation, Zone unload in one tick | No stale membership or permission; no dangling endpoint or duplicate edge |
| Denied/missing coordinate read, malformed bound, unrelated root, incomplete discovery | Explicit unresolved status; no residence-chain fallback |
| Shared Law/object across two active Zones | One intended execution/update/interaction per canonical operand; dependency holds remain correct |
| Save/restart and failed hydration | Authored meaning preserved; derived state rebuilt; previous valid state retained or explicit refusal |

Extend existing `dimensional_zone_test`, `confluence_court_test`, and `property_memory_access_test`; add focused tests for genuinely new contracts as needed. Include downstream `zone_manager_test`, `world_switch_test`, `zone_manager_error_path_test`, `zone_load_error_path_test`, `zone_native_save_isolation_test`, `zone_material_closure_test`, and `zone_relation_roundtrip_test` after inspecting their actual expectations. Search for additional affected creation, referent-map, Rete, and consent witnesses during Phase 0. Reconfigure after adding sources, build named targets, and use the build guide's dependency flags. Do not turn an environment acquisition refusal into a passing GPU result.

The second verification path is the real booted Engine with isolated Court data, actual pointer input, production access checks, native rendering, and restart. A unit test that manually assembles the desired active set does not establish boot wiring. Record source commit, fixture root, commands, failures, and native artifacts. Person acceptance is separate and listed in [Person Verification](../Agenda/Tasks/For%20Zach/Person%20Verification%20List.md#authored-active-zone-ordering-and-containment).

## 7. Decisions to settle without blocking independent work

| Decision | Proposed direction | Dependent gate |
|---|---|---|
| Residence/containment constitution and coordinate-binding authority | Identify authored categories or explicitly admitted constitutional invariants, then bind Properties per tuple/domain; no mandatory one-Zone Person field | Phase 1 schema, before new spatial containment is authoritative |
| Which Zones are active for a given purpose | Authored activation intent plus dependency holds; containment is an available input | Phase 3 fixture and production activation policy |
| Which contexts govern an access and how legacy scoped rules map | Plural evidence plus authored scoped ordering, retaining existing tiers and protections | Phase 4 production cutover |
| Concrete priority/covenant examples | Author a small Court-scoped example, not universal precedence | Phase 1 fixture; human choice needed for inhabited policy |
| Incompleteness/bootstrap behavior in the user experience | Expose unresolved state and named causes; no fabricated location or default authorization | Before native rollout |

Implement settled mechanisms and adversarial witnesses while these are specified. Ask Zach only for a genuinely unresolved authorial choice, with a concrete proposed fixture/contract to review. Do not treat elapsed time or silence as assent. In particular, “first active wins,” “custody always wins,” and “deepest Zone wins” are not permissible shortcuts.

The first implementation pass should deliver Phase 0 and a concrete Phase 1 contract. The first complete runtime slice then carries explicit Court bindings through plural containment, authored active ordering, and the production permission regression. Finish that slice before calling the architecture migrated; the remaining consumer and restart gates still govern full retirement.
