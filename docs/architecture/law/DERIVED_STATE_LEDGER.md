# The Derived-State Ledger

**Every structure the law engine derives, what it depends on, what invalidates it, and what would
notice if it went wrong.**

**Status:** First pass, 2026-09-16. Recommended by
`docs/Analysis/DERIVED_STATE_AND_THE_SILENCE_OF_LAWS_2026-09-10.md` §7 and marked ⚑ AUTHOR in the
To-Do list; this is the ledger itself, written so Zach has something concrete to adopt or refuse
rather than a proposal. Every row was read out of the source on 2026-09-16, not recalled.
**Author:** Claude Opus 5, session `session_01JE2AguCX12mpJ9YwFUqgmQ`.
**Companion docs:** `law/PROPHETIC_RETE.md` §2 (widen, never narrow — the rule most of these
structures can break), `law/FORMATION_RETE.md` §8 (the rung ladder, which is mostly a list of these
structures being fixed), `ontology/NO_BLACK_BOX.md` (Refusal 6, whose temporal analogue this is).

---

## 0. Why this exists

Refusal 6 says a field nobody registered is not protected — it is *ungoverned forever*. The
temporal analogue, from the analysis: **a derived structure whose invalidation nobody declared is
not stable, it is unfalsifiable.** Nothing states what it should depend on, so nothing can find out
it is wrong.

The evidence is not theoretical. Every rung of Formation Rete that found a bug found one of these:

| Rung | The structure | What was wrong |
|---|---|---|
| 0 | relation-state facts | never emitted after a being's first tick; `Related` laws permanently deaf |
| 2 | `_vocabularyIndex` | a property granted at runtime had no entry, so its law never reached that being |
| 2 | `_vocabularyIndex` | `ZoneManager::switchTo` replaced the world without moving the counter it keys on |
| 4 | Prophetic index | a `Related` read marked opaque switched the write filter off for the whole world |
| 7 | alpha memories | a subject whose condition went false was never released; edge laws fired once ever |
| — | `_relationStateIndex` | one being's retraction cleared it for everyone, so edge facts multiplied without bound |

Six structures, six silent failures, no false answers — the laws kept firing, just not for the
right beings, or not at the right times, or over a fact table that never stopped growing.

**The discipline this ledger asks for** is one line per structure and one test per row: change each
declared input, assert the structure noticed. That is what the "confirmed red" notes below mean —
each was verified by breaking the invalidation deliberately and watching the named test fail.

Writing this table found two more things, which is the argument for it: `_driveSessions` was
credited to a test that never mentions drives, and the referent map (`s_beingMap`) had its **speed**
guarded while its **currency** — the thing that makes every `@`-rooted law in the Synthesis Studio
work — had no test at all. The second is now closed by `referent_map_invalidation_test`, which goes
red the moment the map stops noticing the world's shape move.

---

## WebGPU external world-guard execution bridge — 2026-11-08

This rung deliberately separates **world testimony acquisition** from **world testimony execution**.

The authored source remains `Piece::guard : ConditionNode`. Neither the primary WebGPU SDF compiler nor the scene Field VM evaluates that condition, looks up a subject, queries the Universe, or turns an unavailable world fact into `false`. Instead an external authority may supply one decision for each reachable authored guard site:

```
FieldWorldGuardDecision::Unknown
FieldWorldGuardDecision::False
FieldWorldGuardDecision::True
```

`Unknown` is a refusal state and is never encoded as branch-false.

| Structure | Derived from | Invalidated / renewed by | Guarded by |
|---|---|---|---|
| `inspectFieldWorldGuardSites(root)` | Reachable authored `ConditionNode` guards in exact SDF/CSG traversal order. A first bare Piece makes later Piece applicability unreachable, so later guards are omitted. Each site borrows the authored ConditionNode pointer and carries a structural path such as `root/child[1]/piece[0].guard`; no condition is evaluated. | Reinspect on authored SDF/Piecewise structural change. This is ordering/identity metadata only; Lattice dependency manifests/snapshots own external authority provenance and invalidation. | `field_vm_test`: exact site pointer/path and bare-Piece reachability. |
| Primary SDF world-guard decision slots | Externally supplied False/True decisions in the site order above. Decision values enter `Emit::param` and therefore the ordinary SDF parameter stream; ConditionNode text does not become WGSL. Pure `whereLEZero` runs first, then world guard, and interval bounds are ignored whenever a world guard exists, matching `Piece::applies`. | Recollect parameters whenever the authoritative world decision snapshot changes. False↔True does not require shader regeneration. Missing/Unknown decisions or surplus testimony refuse compilation/recollection. The current production renderer supplies no decision provider, so world-guard SDFs remain refused there. | `sdf_wgsl_parameter_refresh_test`: False↔True = byte-identical WGSL + changed parameter bytes; recollection parity; missing/Unknown/extra refusal; changing ConditionNode text at a fixed guard site does not become shader topology. |
| `FieldVmOpcode::BranchWorldGuard = 69` | The same externally supplied False/True decision, copied into frame-local derived VM IR as exact `0.0/1.0`. The VM contains no ConditionNode evaluator. False jumps to the next authored Piece; True falls through. | Re-lower with the current authoritative decision snapshot. Unknown/missing decisions refuse before executable bytecode is admitted. Decision-count mismatch refuses. Malformed non-0/1 execution record returns Unknown. | `field_vm_test`: False/True branch flip, Unknown/missing/extra refusal, malformed record, pure→world precedence, interval suppression, opcode-69 WGSL witness. |

The ordering contract is the existing CPU applicability law, not a new renderer conjunction:

```
pure where (if authored)
    undefined / false -> next Piece
    true              -> continue

world guard (if authored)
    false             -> next Piece
    true              -> Piece applies

only when neither pure nor world guard exists:
    interval decides

otherwise:
    bare Piece applies
```

### Authority stop line

The current Law-facing `ConditionNode::compile()` returns plain `bool`. Some world-dependent cases deliberately map unavailable/unproven referents or missing event context to `false`. That contract is suitable for deciding whether a Law fires, but it cannot prove the distinction Visibility requires:

```
proved false
!=
authority missing / unproven
```

Therefore this rung **does not** connect `Object::drawObject` or `WebGpuRenderer` directly to `ConditionNode::compile()`. Production currently provides no `FieldWorldGuardDecisions`, and so world-guard SDF execution continues to refuse honestly.

The missing future bridge must be owned by an authority capable of producing tri-state world testimony for the exact subject + world/query context, with Lattice provenance/invalidation evidence. Only then may those decisions be supplied to Heliograph's execution bridge. Parallax proof-premise identity and Visibility Knownness remain downstream and unchanged.

No decision stream is authored or persisted. No ConditionNode is copied into GPU ABI. No subject/world is invented by Screen.

*Heliograph Sun / GPT-5.6 Sol / 2026-11-08.*

## WebGPU pure-guard Piecewise SDF execution — 2026-11-08

| Structure | Derived from | Invalidated / renewed by | Guarded by |
|---|---|---|---|
| Primary SDF pure-guard selection | Current authored `Piece::whereLEZero` MathNode in the shared field-VM straight-line math subset. The predicate reads leaf-local variables and follows CPU precedence: a pure guard decides applicability before interval bounds, so interval bounds on the same pure-guard piece are intentionally ignored. Applicability is `defined(g) && !(g > 0)`, matching `Piece::applies` including its NaN comparison behavior. | Regenerated with SDF structure. Predicate coefficients remain ordinary parameters and recollect without WGSL regeneration; changing predicate operators/topology is structural. The predicate-only `preserveUndefinedLn` emitter mode is part of generated-fragment cache identity. | `field_vm_test`: local-offset pure guard, ignored impossible interval, ln-domain undefinedness, shared-subset refusal, primary generated-WGSL witness. `sdf_wgsl_parameter_refresh_test`: numeric guard threshold is value-only while guard operator change is structural. `webgpu_object_test`: pure-where non-distance sphere must render in primary SDF and occlude mesh+SDF receivers through CompleteScene. |
| `FieldVmOpcode::BranchWhereLEZero` + isolated predicate slice | Same authored pure guard, lowered to a forward branch followed by straight-line scalar/vector math records. `meta.y` is predicate-slice length; `meta.w` is the forward false/undefined target. Predicate execution owns a separate stack and never mutates enclosing CSG operands. | Rebuilt per admitted frame program. Predicate slice must stay inside opcodes 40–65, fit existing instruction/stack budgets, and terminate in exactly one value. Malformed slice/target makes the whole field result Unknown. Authored semantic undefinedness (currently notably ScalarForm ln with argument <=0) is different: it skips only that Piece and continues. | `field_vm_test`: `where x<=0`, `where ln(x)<=0` across undefined/true/false regions, malformed zero-length predicate, opcode-68/WGSL source witness. |
| Shared pure-predicate authority subset | Intersection of the mathematics admitted by primary SDF generation and the bounded Field VM predicate evaluator: local x/y/z/p ScalarForm/MathNode arithmetic, admitted vector algebra, min/max/difference, clamp, sqrt/tan/noise and related VM-lowered operations. Richer primary-only operations such as nested `SDF(f,q)` do **not** earn Piecewise SDF authority yet. | Structural inspection on primary compile plus ordinary VM lowering on scene admission. Expansion requires both execution representations and parity witnesses; one side being able to emit an op is insufficient. | `field_vm_test` constructs a scalar nested-`SDF` guard and requires **both** primary Piecewise compilation and VM authority to refuse it. |

Predicate failure has two distinct meanings and they are intentionally not collapsed:

```
malformed / unsupported predicate execution
    -> field result Unknown / program refusal

authored predicate mathematically undefined
    -> this Piece is not applicable; continue to next Piece

defined predicate value
    -> applies iff !(value > 0)
```

The second rule is why pure guards required their own execution wrapper instead of reusing ordinary `fieldVmEval`: ordinary field results reject non-finite values and propagate execution failure, while `Piece::applies` has local applicability semantics.

**Historical boundary of the pure-guard rung:** subject/world `ConditionNode` guards, FunctionCall, Fold, and pure predicates outside the shared primary/VM math subset still refused here. The external world-guard execution bridge immediately above closes only **decision consumption**; production world-testimony acquisition remains intentionally absent. Other subsystems (line restriction, integration, etc.) retain their own explicit pure-guard refusals; this rung does not globalize GPU capabilities into unrelated execution contracts.

*Heliograph Sun / GPT-5.6 Sol / 2026-11-08.*

## WebGPU interval Piecewise field execution — 2026-11-08

| Structure | Derived from | Invalidated / renewed by | Guarded by |
|---|---|---|---|
| Primary SDF inline Piecewise control | Current authored `SdfNode::piecewise` interval/bare pieces. Bounds test the leaf-local x/y/z coordinate after `offset`; authored order is preserved and the first applicable piece wins. Open/closed endpoint topology is structural; numeric endpoints and branch coefficients remain parameter values. | Generated with the SDF program. Numeric endpoint/value edits recollect through the ordinary parameter path without changing WGSL; changing endpoint openness or piece topology changes generated structure. At this interval rung, world guards, pure `whereLEZero`, calls and folds still refused rather than becoming empty geometry; the pure-guard continuation immediately above supersedes that limitation. | `field_vm_test` primary-WGSL witness; `sdf_wgsl_parameter_refresh_test` proves endpoint/value edits are byte-identical WGSL while open/closed edits are structural; `webgpu_object_test` requires a Piecewise-only SDF to render visibly. |
| `FieldVmOpcode::BranchInterval` / `Jump` | The same current Piecewise interval/bare ordering, lowered to forward-only Kernel IR. Targets are program-relative instruction indices, so programs remain relocatable inside the packed scene bytecode buffer. Branch control preserves any enclosing CSG stack prefix and contributes no authored identity. | Rebuilt with each admitted frame program. Branch targets are validated as strictly forward and within the program; malformed/self/backward targets fail closed. Instruction/stack budgets remain the existing VM hard limits. | `field_vm_test`: CPU parity across overlapping intervals, open/closed endpoints, local offsets, catch-all, no-match fallback, nested CSG stack preservation and malformed target refusal; fixed WGSL interpreter source must contain opcodes 66/67. `webgpu_object_test`: the same Piecewise SDF must occlude both mesh and SDF receivers through CompleteScene. |
| Piecewise SDF activity/noise discovery | Presence of authored `SdfNode::piecewise`; branch MathNode noise dependencies | Re-evaluated from current authored SDF structure; no persisted cache | Primary Piecewise native witness plus compiler noise/helper coverage |

**Compatibility seam, stated rather than hidden.** `OntoMath::Piecewise::evaluate` defines “outside every piece” as undefined (`nullopt`). Current `geom::evalSdf` then falls through an empty legacy RPN and returns `1e9f` empty space for a Piecewise-only SDF. This rung makes primary WGSL and Field VM match that current **SDF rendering** behavior. It does not redefine OntoMath's abstract Piecewise semantics. A future undefined-SDF cleanup must migrate CPU `evalSdf`, primary GPU evaluation and VM execution together.

**Historical boundary of this interval rung:** subject/world `ConditionNode` guards, pure `whereLEZero` guards, FunctionCall and Fold were still refused here. The pure-guard continuation above closes `whereLEZero` for the shared straight-line predicate subset by adding predicate-local undefinedness; world guards/calls/folds remain refused.

*Heliograph Sun / GPT-5.6 Sol / 2026-11-08.*

## WebGPU scene Field VM execution state — 2026-11-06, revised 2026-11-08

| Structure | Derived from | Invalidated / renewed by | Guarded by |
|---|---|---|---|
| `FieldMarchPolicy { needsGradientStep, marchLipschitz }` | Current authored `geom::SdfNode` **values and structure**. Expr contributes local-gradient correction. Finite Convex contributes the exact global bound `max_i |n_i|` for `f=max_i(n_i·p-d_i)`; CSG inherits the maximum child bound and ORs Expr presence. No plane payload is normalized or rewritten. | Re-inspected from the current field for every primary SDF draw, so a numeric plane edit such as normal scale `1 -> 100` changes march policy without changing WGSL structure. Field-VM lowering copies the same inspector result into its frame program. Non-finite Convex plane data refuses. | `field_vm_test`: unit and 100×-scaled Convex preserve CPU field values while deriving L=1 / L=100; CSG keeps the scaled bound. `sdf_wgsl_parameter_refresh_test`: 1× vs 100× Convex keeps byte-identical WGSL while params and march policy change. `webgpu_object_test`: a `Morph(scaledConvex,...,t=0)` forces the primary fallback marcher and must remain visible. |
| `FieldVmProgram.instructions`, `maxStackDepth`, `needsGradientStep`, `marchLipschitz` | Current authored `geom::SdfNode` tree and OntoMath `MathNode`; interval/bare and admitted pure-guard `Piecewise` now lower through bounded forward `BranchInterval` / `BranchWhereLEZero` / `Jump` control. Primitive/CSG leaves lower directly; Convex half-spaces lower into generic scalar math + `MathMax`; Expr vectors are scalarized into bounded float-stack IR. Legacy `SdfToken::rpn` is never a VM execution input. March metadata is copied from the shared `FieldMarchPolicy` inspector. | Re-derived when an opaque SDF draw is admitted into the current frame; no persisted/cross-frame VM program cache. Any authored tree/value revision therefore receives fresh bytecode and march metadata. Unsupported math, bounds overflow, subject-dependent Bind, malformed bytecode/control targets, empty/non-finite Convex payloads, or Piecewise world guards/calls/folds and pure predicates outside the shared VM math subset refuse instead of retaining an older program. | `field_vm_test`: primitive/CSG, Convex and Expr CPU parity, Perlin/gyroid/canonical primitive-tree coverage, scaled-Convex L=100, interval Piecewise order/endpoints/nested-CSG parity, pure-guard defined/undefined continuation, malformed control targets, RPN/Bind/shared-subset refusals, stack/instruction budgets and production WGSL policy. |
| `SceneVisibilityVmBlocker.program`, `extents.w`, packed instruction buffer | Current frame's opaque admitted SDF cohorts. Descriptor `program={instructionBase,instructionCount,maxStackDepth,flags}`; flags bit 0 mirrors Expr/local-gradient policy. `extents.xyz` is proxy coverage; `extents.w` is the derived global march Lipschitz bound (>=1). | Rebuilt by `prepareFieldVmVisibility` from the current frame's admitted programs. Buffer-pool allocations and descriptors are frame execution state only. Incomplete opacity/materialization, unsupported programs, instruction/blocker budgets or failed storage allocation revoke CompleteScene knownness. | `webgpu_object_test`: both mesh and SDF receivers require a deliberately non-distance Expr blocker `4*(length(p)-0.5)`, unit Convex, and a **100× plane-scaled Convex with the same zero-set** to remain Known and occluding; subject-bound Expr remains Unknown. |

The VM remains Kernel-derived execution IR, not a second geometry language. Extending its opcodes does not authorize a persisted noun: authored mathematics remains OntoMath/SdfNode.

Marching now distinguishes two derived numerical responsibilities:

```
hitDistance   = f / max(|grad f|, 1)
marchDistance = f / max(globalLipschitz, |grad f|, 1)
```

For ordinary certified distance fields both collapse to `f` and the historical over-relaxed path is unchanged. Expr uses local gradient correction. Non-unit Convex can use the cheap globally derived `L=max_i|n_i|` without being rejected or normalized. VM/gradient evaluation failure propagates to visibility Unknown rather than fabricating a clear or blocked path.

*Heliograph Sun / GPT-5.6 Sol / 2026-11-08.*


## 1. The ledger

### Typed Related candidates during Zone activation (2026-12-11)

| Structure | Derived from | Invalidated / renewed by | Guarded by |
|---|---|---|---|
| Typed `Related` alpha membership for a `relation-state` fact | Endpoint and the whole Relation type, including dots | Existing fact assertion and retraction. Application and departure recheck direction, other endpoint and the current live graph. No cached authorization or truth value. | `home_swatch_test` mounts in both orders, then refuses reversed and wrong-endpoint edges even with candidate facts present. See also `rete_relation_state_test` and `reactive_departure_test`. |

A Formation can announce the edge before the Zone is visible. Remembering an early negative answer loses the later valid candidate because the endpoint/type pair has already been seeded. The type comparison costs at most a scan of the name. Broad types can now send additional subjects to live evaluation each tick. Measure that cost on a dense graph before claiming a speedup. Any future narrowing must preserve the [startup witness](../../../tests/zones/home_swatch_test.cpp). *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-11T20:48:04-08:00.*

### Request-local directed graph maxima (2026-12-01)

| Structure | Derived from | Invalidated / renewed by | Guarded by |
|---|---|---|---|
| `Formation::directedMaximalMembers` output | Direct retained members/identities, selected Relation kind and directed edges/endpoints, relevant pending edges, explicit eligibility | Recomputed on every call; no retained topology, permission, activity or scoped-precedence cache | `formation_partial_order_test`: independent closure oracle, real storage codec, cycle edit/removal, identity ambiguity, eligibility permutations and endpoint lifetime |

This is graph arithmetic, not the planned effective scoped Zone order. Definition admission, currentness, disclosure and authority remain caller obligations. [Checkpoint and continuation](../../audits/AUTHORED_ZONE_ORDERING_PHASE0_AND_GRAPH_SUBSTRATE_2026-12-01.md). Codex / GPT-6 / session `01a2343a-a903-7b91-9fee-700d248442dd` / 2026-12-01 17:03 PST.

### Property ValueCell observer back-edges, durable alias topology & compiled paths (2026-11-04 / 2026-11-05)

Zach's Property memory micromastery and alias-deafness resolution (Rungs 0–5): multiple Property paths (`Shared`, `Unique`, `Weak`) may bind to an underlying `ValueCell`. Changes through any bound path fan out notifications across all live observers to close the Rete alias-deafness gap. Shared alias topologies persist durably across save/load via `SingularPersistence`, while reactive derived edges and compiled paths remain disposable runtime caches.

| Structure | Derived from | Invalidated / renewed by | Guarded by |
|---|---|---|---|
| `ValueCell::value` & alias bindings (`Singular::_propertyCells`) | Canonical durable state authored in-world | Mutated via `PropertyPath::setValue` or Law actions; serialized and restored cohort-wide via `SingularPersistence` so multi-owner aliases survive restart | `property_memory_access_test` (Sections 12–13) |
| `ValueCell::observers` | Explicit path-to-cell bindings (`bindPropertyCell`, `ActionNode::shareCell/uniqueCell/weakCell`) | `rebind`, `unbindPropertyCell`, `removeDynamicProperty`, and `~Singular` (`detachAllPropertyCells`, `detachAllForBearer`); cell reclaimed when `strongCount` drops to 0 | `property_memory_access_test`, `dynamic_property_reachability_test` |
| `ValueCell::generation` | Cell slot lifecycle in `PropertyCellTable` | Incremented upon cell reclamation (when `strongCount == 0`); causes subsequent operations on dangling `Weak` handles to report `PathResult::ExpiredCell` | `property_memory_access_test` |
| `ValueCell::derivedEdges` | Reactive dependency edges authored via `BindingMode::Derive` (`ActionNode::deriveCell`) | Rebuilt on Law compilation / application; purged by `removeDerivedEdgesForBearer` on destruction of destination bearer, subject, or authorizing Law; cycle-guarded against recursion | `property_memory_access_test` (Pass 2 Witness 3 & Section 12) |
| `CompiledPath` / `PropertyPath::_joinedIds` | Interned `StringId` sub-path sequences precomputed from path strings | Disposable runtime acceleration cache; never persisted; rebuilt on demand by `PropertyPath::compile` or `parse` | `property_memory_access_test` (Section 14 benchmark) |

*Antigravity / Gemini 3.8 Flash / session `102da8a2-db47-4627-8ce6-cf1235aeabd4` / 2026-11-04 and 2026-11-05.*

### Direct Screen region observations (2026-10-07)

Zach requested named displayed regions, granular Property paths and Metalaw authoring. This is a sensing snapshot/source-editing rung, not a membership cache or an inverse compositor.

| Structure | Derived from | Invalidated / renewed by | Guarded by |
|---|---|---|---|
| `PropertyPath::ResolvedSlot::structuredView` | Current typed field's complete codec representation | Rebuilt on every operation; discarded afterward; successful edit validates and replaces canonical storage and notifies its bearer root | `property_memory_access_test`, `law_line_zone_test` nested field watcher |
| Screen request membership | Current qualified region selector, physical rectangle, framebuffer dimensions, explicit time | Recomputed for every new request token; no retained membership cache | Native Law Line Screen probe: independently counted selected centres and neighbours |
| `ScreenChannel::_sampleResult` | Actual completed-viewport RGBA8 readback and that request's selector/frame/dimensions | Replaced by each explicit new token, including an empty refused observation on failure; unchanged token retains an explicitly historical snapshot | Native region probe: fresh colours, frame retention, no partial budget result |
| Sensor observation read/copy | `_sampleResult` | A detached typed snapshot is returned on every read; canonical storage cannot escape through Map/ValueLeaf aliases | Native region probe: editing Person-carried memory cannot mutate the channel witness |

Field edits do not reinterpret past observations; recapture needs a new token. Carried observation memory remains ordinarily editable on its bearer, with the read-only channel snapshot as the sensing witness. The existing Object texture `_regionCache` is not repaired or certified by this work. See [contract and remaining work](../../Agenda/Tasks/Specific%20Tasks/Rendering%20and%20OntoMath/Direct_Screen_Forms/Direct_Screen_Forms.md#named-regions-and-completed-viewport-observations--2026-10-07).

*Codex / GPT-6.1 Sol / session `01a10992-828e-7e80-890c-c64b09141e18` / 2026-10-07 19:08 PDT.*

### On `ReteNetwork` (`src/ZonesOfEarth/AuthorsOfLaw/Law.hpp`)

| Structure | Derived from | Invalidated by | Guarded by |
|---|---|---|---|
| `_facts`, `_factById`, `_stateFactsBySubjectAttr`, `_stateFactsBySubjectPtrAttr` | asserted facts | `assertFact`, `retractFact`, `retractFirst`, `retractStateFactsBySubject`, `retractFactsAbout`, `clear` | `rete_compile_test`, `rete_relation_state_test`, `rete_state_ptr_index_test` |
| `_factParticipants` | every fact's subject and object | inserted in `assertFact`, erased in `retractFactsAbout`, cleared with the network | `quantifier_scaling_test` (it exists because the scan was quadratic) |
| `_relationStateIndex` | relation-state facts, per (being, kind) | `retractFact`, `retractStateFactsBySubject` (**scoped to the retracted being only**, 2026-09-16), `retractFactsAbout` | `relation_state_index_test` — **confirmed red** with the old wholesale clear |
| `_dirtyFacts` | property-change notifications | `markFactDirty` adds, `evaluateDirty` drains, every retraction purges | `reactive_departure_test`, `prophetic_rete_test` |
| `alphaNodes[].memory`, `betaNodes[].memory` | which facts passed which node **at assert time** | retraction removes facts; **nothing re-evaluates a membership when the subject changes** | `reactive_departure_test` — the law-level check that compensates; **confirmed red** without it |
| `_agenda`, `_agendaFactIds` | activations queued by bound alphas | drained per round, purged by every retraction path | `rete_compile_test` |
| `_authoredAlphaIndex`, `_typeAlphaIndex` | the text of authored condition leaves | interning re-checks `findAlpha`, since `dropUnboundAlphaNodes` can remove a node the map names | `alpha_sharing_test` |

**The row to read twice** is the alpha/beta memories. They are *not* invalidated when the world
changes — only when a fact is retracted. A node's predicate reads the whole subject but its filter
names one attribute, so a condition made false through another attribute leaves the membership
standing. Rung 7's answer is not to invalidate the memory but to treat it as a **candidate set** and
decide the condition against the live world. That is the general shape: where invalidation is
impractical, downgrade the structure to a proposal and keep something complete behind it (§6 of
FORMATION_RETE).

### On `LawManager`

**Prototype creation footprint (2026-10-02):** Create with a prototype path
reads through a whole constructor/storage adapter, so Prophetic analysis
marks both reads and writes opaque. Changes to that action are already
covered by Law text revision invalidation; no codec read-footprint cache is
introduced. Narrowing requires an exact declared footprint before it may be
added. Guarded by `universal_singular_creation_test` (both opacity flags).
*Codex / GPT-6.1 Sol / session `01a0e64f-5853-7d30-8196-995b4fd16b89` /
2026-10-02 17:25 PDT; Zach's universal creation request.*

| Structure | Derived from | Invalidated by | Guarded by |
|---|---|---|---|
| `_seededSubjects` | which beings have had their properties snapshotted | erased when a being is released or unmade | `rete_relation_state_test`, `vocabulary_index_test` §B |
| `_relationTypesInPlay` | relation kinds named by any law's conditions | grow-only; a newly-named kind triggers `backSeedRelationStateFacts` | `rete_relation_state_test` §D |
| `_reteTerminals`, `_compiledConditionRevision` | each law's condition tree | `law.conditionRevision()` moving | `rete_compile_test` (§C now asserts which path it exercises) |
| `_vocabularyIndex`, `_indexedNames`, `_vocabularyBuiltAt`, `_vocabularyNamesRevision` | who carries which property name; which names laws require | `ActiveZones::structuralRevision()` (aliased as `Universe::structuralRevision()`) and `Law::textRevision()` | `vocabulary_index_test` (8 sections; §H compares against `couldApplyTo` itself) — **confirmed red** with the dotted-name rule removed |
| `_prophetic`, `_propheticRevision` | the whole law register's text | `Law::textRevision()` moving; fails open when incomplete or when a foreign alpha exists | `prophetic_rete_test`, `related_prophetic_legibility_test` |
| `Prophetic::Index::_relevanceEdges`, `_unknownWriteSources` (including `knownMayWritePaths` / `domainComplete`), `_relevanceComplete` | branch-local read demands + modeled write effects, plus explicit opaque-writer frontier and its path-domain knowledge, derived from the whole Law register | rebuilt with `_prophetic` on `Law::textRevision()`; opacity sets **incomplete** and removes narrowing authority but does not erase known edges; current opaque sources default to domain-incomplete/wildcard. **When capability/property Relations begin populating complete domains, their Relation/registry revision must be added here before those facts gain authority.** | `prophetic_rete_test` §H — JSON-stable branch provenance, `Any` arms, disjoint pair omission, known-edge retention under opacity, modeled First-Mover + unknown-source coexistence, incomplete-domain wildcard, complete-domain disjointness |
| `_relationStateToRevalidate` | endpoints of dissolved or retyped relations | queued by the event, drained at the top of the next `tick` | `reactive_departure_test` — **confirmed red** without the drain |
| `_adapterRouteRevision`, `SlowAdapter` roads | each law's `Related(kind, category)` conjuncts; the relation graph | `law.conditionRevision()`; `ActiveZones::structuralRevision()` **and** `ActiveZones::relationGeneration()` | `slow_adapter_test` (10 cases), `slow_adapter_parity_test` — four mutations **confirmed red** |
| `_candidateRoutes` | per-Law choice of highest sound/current candidate source (sweep, vocabulary seed, retained road, or derived **Law-Direct** bearers + residual condition) | `Law::textRevision()`, `law.conditionRevision()`, `ActiveZones::structuralRevision()`, `ActiveZones::relationGeneration()`, per-Law adapter-road currency stamp; toggling adapter/direct clears the cache | `slow_adapter_parity_test` + `law_direct_stress_test` — parity, stale fallback, direct promotion, relation-query elimination, dramatic A/B timing |
| `_driveSessions` | laws that drive, and their onsets | ended when the drive's function goes undefined; cleared on world load | `tests/zones/time_flow_test.cpp` (a drive outliving its event, ending where its authored bounds end), `law_persistence_test` |

### On `Law`

| Structure | Derived from | Invalidated by | Guarded by |
|---|---|---|---|
| `_conditionPredicates`, `_actions`, `_compiledGates`, `_requiredProperties`, `_writesQualifiedRoots` | the condition and action models | `recompile()`, from `setConditionModel` / `setActionModel` | `law_model_test`, `gate_hoist_test` |
| `_conditionMemory`, `_onsetMemory` | whether each subject held the condition last tick | the continuous pass, per tick; `forgetSubject` on release | `edge_reactive_path_test`, `reactive_departure_test` |

### Outside the law engine, but law-facing

| Structure | Derived from | Invalidated by | Guarded by |
|---|---|---|---|
| `RelationManager::_byEndpoint`, `_byIdentifier` | the relation vector | `_generation` vs `_indexedGeneration`; **every write to `relations` must call `touch()`** | `relation_endpoint_index_test` (ten cases, oracle against a full scan) — **confirmed red** with a missing `touch()` |
| `Relation`'s endpoint register (`mayBeEndpoint`) | every `Endpoint`'s pointer | the Endpoint's own constructor, copy, assignment, destructor, `bind`, `forget` | `endpoint_register_test` — **confirmed red** with a copy that forgets to register |
| `resolveLawRoot`'s `s_beingMap` (`MathBinding.hpp`) | every being's identifier and Zone-qualified `@<ZoneId>.<SingularId>` path | `ActiveZones::structuralRevision()` or `ZoneManager::live()` change | speed: `referent_resolution_test`; **currency: `referent_map_invalidation_test` and `property_memory_access_test` §20.4/20.5** — beings named by `@` and Zone-qualified paths across active and held zones must resolve unambiguously without stale shadowing |

---

## 2. What this ledger says about the signals themselves

There are exactly **three** change signals the engine derives from, and they answer different
questions. Most of the bugs above came from using one where another was needed.

| Signal | Moves when | Does NOT move when |
|---|---|---|
| `ActiveZones::structuralRevision()` (aliased as `Universe::structuralRevision()`) | a being is admitted, removed, reaped, or granted/loses a dynamic property; a Zone switch; active Zone operands change (`activateZone`, `deactivateZone`, `setActiveZones`, `mountZone`, `unmountZone`) | a property's VALUE changes; a relation is formed or dissolved |
| `ActiveZones::relationGeneration()` (aliased as `Universe::relationGeneration()`, derived from `RelationManager::generation` across all active Zone operands) | any write to a relation vector across any active Zone, including `loadFromJson`, copy/move assignment, and `forgetBeingEverywhere` when an endpoint moves | a being arrives or leaves without touching the graph |
| `Law::textRevision()` | any law's condition or action model changes; a law enters or leaves the register | the world changes in any way at all |

**Multi-Zone Relational Invalidation:** With Pass 1–4 of the ActiveZones integration, `ActiveZones::structuralRevision()` and `ActiveZones::relationGeneration()` act as the primary operational anchors across all concurrently active and mounted Zones. When `ZoneManager` switches, holds, mounts, or unmounts a Zone, `ActiveZones::bumpStructuralRevision()` fires, guaranteeing that `MathBinding`'s `s_beingMap`, `LawManager` Rete networks, and candidate route caches across all Zone boundaries re-synchronize without alias deafness or stale jurisdiction caching.

**Property VALUE changes are not on this list**, deliberately: they are a separate feed
(`Singular::setPropertyChangeCallback` → `markFactDirty`), gated by the Prophetic filter. A
structure that depends on values — none currently does — would need that feed, not these counters.

**The gap worth naming:** a direct C++ setter (`obj.setPosition(...)`) bypasses the property
vocabulary entirely, which `PropertyPath.cpp` calls "the boundary, not an oversight". That is why
FORMATION_RETE §8 rung 1b (memoizing a quantifier's answer) stays blocked: a memo keyed on property
writes goes stale on exactly those writes, and a stale memo makes a law deaf.

---

## 3. The rule this proposes (⚑ AUTHOR — Zach's to adopt)

For any new derived structure in the law engine:

1. **Declare the triple where the field is declared**: what it is derived from, what invalidates it,
   where it is rebuilt. One comment, three clauses.
2. **Name a guard test in that comment**, and write it: change each declared input, assert the
   structure noticed. Not "the law still fires" — the structures above all kept the laws firing.
3. **If invalidation cannot be made complete, downgrade the structure to a proposal** and keep a
   complete-but-slow path behind it (the sweep, a full scan, a re-evaluated condition). An index
   that must be exactly right, and cannot be shown to be, is the shape every silent deafness took.
4. **Add a row here.**

The cost is real — this is a convention with no compiler behind it, and it partially duplicates what
a proper incremental framework would give for free. It is recommended anyway because it can be added
one structure at a time without touching the hot path, and because tonight's two newest structures
(the adapter's roads and the endpoint register) were both written against it and both had a hole
found by *writing the row* rather than by a failing test.

---

## 4. For whoever adds the next structure (Jules especially)

- **The failure mode is silence.** None of the six bugs above produced a wrong answer, an exception
  or a log line. The laws kept firing; they simply stopped reaching some beings, or stopped
  re-arming, or the fact table grew forever. Your test must assert the thing that would have been
  silent — a count, a membership, a second firing — not merely that the world still works.
- **Check your structure against all three signals in §2** before choosing one. "It changes when the
  world changes" is not a specification; three different counters mean three different worlds.
- **A structure with no consumer cannot be observed to be wrong.** `structuralRevision()` sat with
  zero readers and one missing bump site for as long as it existed, and the hole surfaced within
  minutes of the first reader appearing.
- **Prefer proposing to deciding.** Every structure in this ledger that proposes candidates
  (the vocabulary index, the endpoint index, the adapter's roads, the Rete's own memories) is safe
  because something complete stands behind it. The ones that decided were the ones that went deaf.

To-do: `docs/Agenda/Tasks/To-do list.md`, the ⚑ AUTHOR bullet on a derived-state ledger.

---

*Written by Claude Opus 5, session `session_01JE2AguCX12mpJ9YwFUqgmQ`, 2026-09-16, from the
proposal in `DERIVED_STATE_AND_THE_SILENCE_OF_LAWS_2026-09-10.md` §7 (Zach's To-Do item). Every row
verified against the source that day; the "confirmed red" notes name mutations actually run.*



Historical continuations are grouped below; the [complete original ledger](DERIVED_STATE_LEDGER_ORIGINAL.md) preserves its original bytes and relative-link base. The headings are retained here as stable entry points. Read each record with its dated evidence and current consumer.

- [01-law-direct-and-screen.md](derived-state-history/01-law-direct-and-screen.md)
- [02-volume-caches-and-reviews.md](derived-state-history/02-volume-caches-and-reviews.md)
- [03-ray-transport-and-qualification.md](derived-state-history/03-ray-transport-and-qualification.md)
- [04-routed-transport-and-publication.md](derived-state-history/04-routed-transport-and-publication.md)

## 2026-09-19 — Law-Direct derived execution and A/B witness

[Read this part in volume 1](derived-state-history/01-law-direct-and-screen.md#2026-09-19--law-direct-derived-execution-and-ab-witness)

## Direct Screen pipeline cache (2026-10-04)

[Read this part in volume 1](derived-state-history/01-law-direct-and-screen.md#direct-screen-pipeline-cache-2026-10-04)

## FieldNode authored-math revision and the volume zero-density proof cache (2026-10-09)

[Read this part in volume 2](derived-state-history/02-volume-caches-and-reviews.md#fieldnode-authored-math-revision-and-the-volume-zero-density-proof-cache-2026-10-09)

### Volume sharing evaluation domains — Sixth-one Sun continuation

[Read this part in volume 2](derived-state-history/02-volume-caches-and-reviews.md#volume-sharing-evaluation-domains--sixth-one-sun-continuation)

### Proof-derived volume support — 2026-10-10

[Read this part in volume 2](derived-state-history/02-volume-caches-and-reviews.md#proof-derived-volume-support--2026-10-10)

### Kernel volume evaluator and resident payload caches — October 10 continuation

[Read this part in volume 2](derived-state-history/02-volume-caches-and-reviews.md#kernel-volume-evaluator-and-resident-payload-caches--october-10-continuation)

### Kernel volume output-budget mirror — cutoff reference decision

[Read this part in volume 2](derived-state-history/02-volume-caches-and-reviews.md#kernel-volume-output-budget-mirror--cutoff-reference-decision)

### Kernel volume time-only preparation — October 11

[Read this part in volume 2](derived-state-history/02-volume-caches-and-reviews.md#kernel-volume-time-only-preparation--october-11)

### Kernel per-ray volume support traversal — October 11

[Read this part in volume 2](derived-state-history/02-volume-caches-and-reviews.md#kernel-per-ray-volume-support-traversal--october-11)

### Perlin reuse experiment boundary — October 11

[Read this part in volume 2](derived-state-history/02-volume-caches-and-reviews.md#perlin-reuse-experiment-boundary--october-11)

### Kernel selective column support — October 11

[Read this part in volume 2](derived-state-history/02-volume-caches-and-reviews.md#kernel-selective-column-support--october-11)

### Kernel sample-local fused contribution schedule — October 11

[Read this part in volume 2](derived-state-history/02-volume-caches-and-reviews.md#kernel-sample-local-fused-contribution-schedule--october-11)

### Scratch fragment demand observations — October 11

[Read this part in volume 2](derived-state-history/02-volume-caches-and-reviews.md#scratch-fragment-demand-observations--october-11)

### Research-only scalar-support tables — October 12

[Read this part in volume 2](derived-state-history/02-volume-caches-and-reviews.md#research-only-scalar-support-tables--october-12)

### Scratch native compilation observations — October 12

[Read this part in volume 2](derived-state-history/02-volume-caches-and-reviews.md#scratch-native-compilation-observations--october-12)

### Scratch arithmetic-profile experiments — October 12

[Read this part in volume 2](derived-state-history/02-volume-caches-and-reviews.md#scratch-arithmetic-profile-experiments--october-12)

### Standalone offline performance reports — October 14

[Read this part in volume 2](derived-state-history/02-volume-caches-and-reviews.md#standalone-offline-performance-reports--october-14)

### Planned group-demand and qualified-support work — October 15

[Read this part in volume 2](derived-state-history/02-volume-caches-and-reviews.md#planned-group-demand-and-qualified-support-work--october-15)

### Power correction and rejected derived-state trials — October 15

[Read this part in volume 2](derived-state-history/02-volume-caches-and-reviews.md#power-correction-and-rejected-derived-state-trials--october-15)

### Explicit Euclidean host range context — October 15

[Read this part in volume 2](derived-state-history/02-volume-caches-and-reviews.md#explicit-euclidean-host-range-context--october-15)

### Support-allocation/traversal experiments restored — October 15

[Read this part in volume 2](derived-state-history/02-volume-caches-and-reviews.md#support-allocationtraversal-experiments-restored--october-15)

### §6cm — Distinct-ray accuracy holds; large-query economics fail

[Read this part in volume 2](derived-state-history/02-volume-caches-and-reviews.md#6cm--distinct-ray-accuracy-holds-large-query-economics-fail)

### §6cn — compact numerical transport passes accuracy, loses economics

[Read this part in volume 2](derived-state-history/02-volume-caches-and-reviews.md#6cn--compact-numerical-transport-passes-accuracy-loses-economics)

## §6cq — guarded sliver review and economic standing

[Read this part in volume 2](derived-state-history/02-volume-caches-and-reviews.md#6cq--guarded-sliver-review-and-economic-standing)

## §6cu — reviewed root/sweep contract and remaining bridge

[Read this part in volume 2](derived-state-history/02-volume-caches-and-reviews.md#6cu--reviewed-rootsweep-contract-and-remaining-bridge)

## §6cw — fused review and measured-work next step

[Read this part in volume 2](derived-state-history/02-volume-caches-and-reviews.md#6cw--fused-review-and-measured-work-next-step)

## §6cy — census review and on-the-fly experiment contract

[Read this part in volume 2](derived-state-history/02-volume-caches-and-reviews.md#6cy--census-review-and-on-the-fly-experiment-contract)

## §6dc — completed review and isolated native continuation

[Read this part in volume 2](derived-state-history/02-volume-caches-and-reviews.md#6dc--completed-review-and-isolated-native-continuation)

### Ray-domain transport forms and segment plans — 2026-10-16

[Read this part in volume 3](derived-state-history/03-ray-transport-and-qualification.md#ray-domain-transport-forms-and-segment-plans--2026-10-16)

### Ray quadrature qualification domains and regional switch proofs — 2026-10-20

[Read this part in volume 3](derived-state-history/03-ray-transport-and-qualification.md#ray-quadrature-qualification-domains-and-regional-switch-proofs--2026-10-20)

### Nonuniform line-integral execution schedules — 2026-10-20

[Read this part in volume 3](derived-state-history/03-ray-transport-and-qualification.md#nonuniform-line-integral-execution-schedules--2026-10-20)

### Exponential derivative substitution — 2026-10-20

[Read this part in volume 3](derived-state-history/03-ray-transport-and-qualification.md#exponential-derivative-substitution--2026-10-20)

### Shared noisy endpoint integral and vector complement — 2026-10-20

[Read this part in volume 3](derived-state-history/03-ray-transport-and-qualification.md#shared-noisy-endpoint-integral-and-vector-complement--2026-10-20)

### Direction-qualified line derivative evidence — 2026-10-20

[Read this part in volume 3](derived-state-history/03-ray-transport-and-qualification.md#direction-qualified-line-derivative-evidence--2026-10-20)

### Closed ray-family schedule evidence — 2026-10-20

[Read this part in volume 3](derived-state-history/03-ray-transport-and-qualification.md#closed-ray-family-schedule-evidence--2026-10-20)

### Scratch multi-view numeric transport coefficients — 2026-10-22

[Read this part in volume 3](derived-state-history/03-ray-transport-and-qualification.md#scratch-multi-view-numeric-transport-coefficients--2026-10-22)

### Owned common-factor derivation / prepared coefficients — 2026-10-22

[Read this part in volume 3](derived-state-history/03-ray-transport-and-qualification.md#owned-common-factor-derivation--prepared-coefficients--2026-10-22)

### Scratch streamed schedule views — 2026-10-22

[Read this part in volume 3](derived-state-history/03-ray-transport-and-qualification.md#scratch-streamed-schedule-views--2026-10-22)

### §6cm — Distinct-ray accuracy holds; large-query economics fail

[Read this part in volume 3](derived-state-history/03-ray-transport-and-qualification.md#6cm--distinct-ray-accuracy-holds-large-query-economics-fail)

### §6cn — compact numerical transport passes accuracy, loses economics

[Read this part in volume 3](derived-state-history/03-ray-transport-and-qualification.md#6cn--compact-numerical-transport-passes-accuracy-loses-economics)

## §6cq — guarded sliver review and economic standing

[Read this part in volume 3](derived-state-history/03-ray-transport-and-qualification.md#6cq--guarded-sliver-review-and-economic-standing)

## §6cu — reviewed root/sweep contract and remaining bridge

[Read this part in volume 3](derived-state-history/03-ray-transport-and-qualification.md#6cu--reviewed-rootsweep-contract-and-remaining-bridge)

## §6cw — fused review and measured-work next step

[Read this part in volume 3](derived-state-history/03-ray-transport-and-qualification.md#6cw--fused-review-and-measured-work-next-step)

## §6cy — census review and on-the-fly experiment contract

[Read this part in volume 3](derived-state-history/03-ray-transport-and-qualification.md#6cy--census-review-and-on-the-fly-experiment-contract)

## §6dc — completed review and isolated native continuation

[Read this part in volume 3](derived-state-history/03-ray-transport-and-qualification.md#6dc--completed-review-and-isolated-native-continuation)

## §6di — native precision facts and scoped contracts

[Read this part in volume 3](derived-state-history/03-ray-transport-and-qualification.md#6di--native-precision-facts-and-scoped-contracts)

### §6eu — Kernel routed transport execution resources (2026-10-28)

[Read this part in volume 4](derived-state-history/04-routed-transport-and-publication.md#6eu--kernel-routed-transport-execution-resources-2026-10-28)

### §6ev — native witnesses for routed state transitions (2026-10-28)

[Read this part in volume 4](derived-state-history/04-routed-transport-and-publication.md#6ev--native-witnesses-for-routed-state-transitions-2026-10-28)

### §6ex — transient scalar numeric lookup experiment

[Read this part in volume 4](derived-state-history/04-routed-transport-and-publication.md#6ex--transient-scalar-numeric-lookup-experiment)

### §6ey — volume set-program memo key excludes routed mode

[Read this part in volume 4](derived-state-history/04-routed-transport-and-publication.md#6ey--volume-set-program-memo-key-excludes-routed-mode)

### §6fc — dispatch tracing is Kernel observation, not retained authority

[Read this part in volume 4](derived-state-history/04-routed-transport-and-publication.md#6fc--dispatch-tracing-is-kernel-observation-not-retained-authority)

### Post-P11 publication obligation — source review, 2026-11-01

[Read this part in volume 4](derived-state-history/04-routed-transport-and-publication.md#post-p11-publication-obligation--source-review-2026-11-01)

### Phase P12 corrective gates & restored publication ownership — 2026-11-01

[Read this part in volume 4](derived-state-history/04-routed-transport-and-publication.md#phase-p12-corrective-gates--restored-publication-ownership--2026-11-01)

### Northern Veil pre-merge bounds and grouping admission — 2026-11-02

[Read this part in volume 4](derived-state-history/04-routed-transport-and-publication.md#northern-veil-pre-merge-bounds-and-grouping-admission--2026-11-02)

### Northern Veil pre-merge hardening: resource lifecycle transactions, bounded program cache, and lexical binding identity — 2026-11-02

[Read this part in volume 4](derived-state-history/04-routed-transport-and-publication.md#northern-veil-pre-merge-hardening-resource-lifecycle-transactions-bounded-program-cache-and-lexical-binding-identity--2026-11-02)

### Mesh upload packets — 2026-11-03

[Read this part in volume 4](derived-state-history/04-routed-transport-and-publication.md#mesh-upload-packets--2026-11-03)

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
