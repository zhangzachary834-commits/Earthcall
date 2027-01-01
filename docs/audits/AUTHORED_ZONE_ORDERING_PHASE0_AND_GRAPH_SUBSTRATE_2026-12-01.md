# Authored Zone ordering: recovered stopping point and first implementation checkpoint

**Commission:** Zach asked Codex to recover where Firmament of Carbon stopped and continue the [World Forger implementation plan](../plans/AUTHORED_ACTIVE_ZONE_ORDERING_AND_CONTAINMENT_IMPLEMENTATION_PLAN_2026-11-25.md). Zach supplies plural bounds-derived containment and authored priority over active Zones; World Forger supplies the phased migration and [performance addendum](../plans/ACTIVE_ZONE_ORDERING_AND_CONTAINMENT_PERFORMANCE_ADDENDUM_2026-11-30.md). Codex contributes the durable Court characterization and exact graph query below.

**Source:** `sync-from-earthcall-main`, initial HEAD `9ea49d739`; changes in this working tree. **Signature:** Codex / GPT-6 / session `01a2343a-a903-7b91-9fee-700d248442dd` / 2026-12-01 17:06 PST. No inhabited save, installed application, or author policy was changed.

## Carbon's actual stopping point

Zach identified DeepAI as Carbon's harness. Its local **Author Zone Ordering and Containment** chat (`fbfd9f28-f2d5-48e9-948c-289539e4f098`, `deepai/gemini-4-carbon`) ran from 14:41 to 14:50 PST on December 1. The recovered run contains 53 reads, 16 command-execution items, tool discovery and source analysis, and a final provider refusal with code `theos_insufficient`. It contains no file-edit/write calls. Its last source investigation was Formation/Relation storage restoration in `SingularSetToSetCreation.cpp` and `applyFormationRelations` callers. Its baseline build/test command was started; this record makes no independent claim about that command's full success.

There is no Carbon patch from this run to transplant. Main was clean before Codex's changes. The separate `active-zone-ordering` worktree contains the plan and cross-Zone example work, not a new containment/order runtime. Recovery used read-only local records, including the SQLite WAL in a temporary snapshot; no chat, credential, or provider setting was changed.

## Durable Court permission characterization

`confluence_court_test::checkSelectionScopedReadCharacterization` installs a temporary parent-scoped Read denial over the common lens through the existing TransferPolicy office. It prepares the inherited child views, then reads the same live bearer/cell under Court, Copper, Indigo, Court focus. It checks the bare path and all three Zone-qualified spellings. Storage residence, position, cell identity, and overlap remain fixed.

Observed results: **AccessDenied, Ok, Ok, AccessDenied** for each spelling. The temporary rule is removed without clearing the device memory rules. **Interpretation corrected December 3:** the original “false allows” / CHARACTERIZATION DEBT language assumed a referent-wide restriction without establishing that authored scope. Zach identifies intentionally route-sensitive permissions as legitimate. The witness now records presentation-sensitive inference without calling the outcome inherently a conflict or bypass. Preserve it and add separate explicitly route-sensitive and referent-wide fixtures before selecting Phase 4 expectations; do not automatically convert the child-focus results to denial. See [Zach's upstream scope correction](../plans/AUTHORED_ACTIVE_ZONE_ORDERING_AND_CONTAINMENT_IMPLEMENTATION_PLAN_2026-11-25.md#author-correction-the-authored-shape-of-jurisdiction-precedes-conflict--2026-12-03).

The fixture is the existing five-root isolated Court copy. All persistence checks still operate in that temporary root. No beings or Laws were injected into the live data home.

`dimensional_zone_test` also carries the addendum's concrete scalar constitution example: `dimension.score` reads `fixture.score`; Copper's identity predicate admits [0,1], Glass admits [1,2]. At 1 both hold. At 2 only Glass holds; widening Copper to [0,2] makes both hold without any geometry movement. Checked scalar/bound edits and Zone codec hydration exercise the actual existing machinery. Object custody supplies the legacy source frame in this witness, explicitly labelled as such. This validates an isolated mathematical fixture, not the missing Person binding, disclosure, or unresolved-read contract.

## Exact graph arithmetic

`Formation::directedMaximalMembers(kind, eligible, maximal, unresolved)` senses the direct retained graph of one explicitly supplied Relation kind. It computes maxima of transitive reachability restricted to eligible endpoints. In **A → B → C**, making B ineligible does not remove A's path to C. Multiple incomparable maxima remain multiple results. Output enumeration is not precedence.

The method validates the full supplied graph before computing the mask, including when eligibility is empty. It refuses an absent kind, ambiguous member IDs, eligible nonmembers, relevant pending/dangling endpoints, nonmember endpoints, undirected edges of the requested kind, and cycles. Refusal clears any previous output and names its cause. Duplicate eligible pointers are harmless, and input/output vectors may alias. It reads no unrelated Zone or global active list, holds no cache, and uses no recursion. Adjacency uses contiguous offsets/targets, avoiding a heap allocation per nonempty vertex. Expected hashing/traversal work is linear in direct members, scanned relations, pending relations, eligibility and identifier bytes; **no measured performance improvement is claimed**.

This is generic graph arithmetic, not a priority class or a new authority office. The caller must supply the admitted definition, kind identity, current/historical edge selection, scope and eligibility. The kernel does not decide that all directed Relations mean precedence, assign meaning to `ordering.scope`, grant access to protected graph inputs/results, or connect itself to TransferPolicy. Subformations are the existing derived views; the query uses the parent Formation's direct members and Relations.

`formation_partial_order_test` compares the query with independent Floyd-Warshall closure for all 64 forward DAGs on four vertices and all 16 eligibility masks (1,024 oracle cases, each also checked with reordered/duplicate eligible inputs). It exercises the actual Singular storage codecs with a stable Lexeme kind, preserved scoped Property, and A → inactive B → C after hydration. Malformed stored references and a cycle refuse. Separate cases cover lower-level cycle insertion, cycle removal, an unrelated kind, ambiguity, undirected edges, pending endpoints, and endpoint destruction. These are mathematical, codec and lifetime witnesses, not native Engine or Person acceptance.

## Consumer migration inventory

Search source, tests, examples, scripts and serialized fixture formats for `switchTo`, `active()`, `currentIndex`, `_currentIndex`, `primaryZone`, the three legacy world readings, and entry/exit events. The table assigns the resulting source families a migration concern and parent-plan phase. Symbols are more durable than line numbers.

| Source family / seam | Actual concern | Migration phase |
|---|---|---|
| `ZoneBounds.cpp`, `ZoneManager.hpp`: residence, coordinate root, locator, world readings | Containment/coordinate provenance plus legacy custody fallback | 1–2 |
| `ZoneManager.cpp`: `switchTo`, active operand synchronization, closure holds, restoration | Presentation + activity + Law/Material/Relation dependencies + false entry/exit | 3, 5–6 |
| `ActiveZones.{hpp,cpp}`: vector-front primary, Relation destination, operand/relation providers | Activity, discovery, implicit creation custody | 3, 5 |
| `TransferPolicy.{hpp,cpp}`: resolver, supplied context, scoped rule matching | Origin/target jurisdiction and permission | 1, 4 |
| `Person.hpp`: voluntary joined Zones | Join intent; keep separate from derived membership | 2 |
| `EngineUpdate.cpp`: removal, update, formation actuation, timings | Execution and custody; shared-identity deduplication | 5 |
| `EngineRender.cpp`, `AudioSystem.cpp` | Presentation reach and audio candidates | 5 |
| `InteractionChannel.cpp`, `LocomotionChannel.cpp`, `CursorTools.cpp`, `Tool.cpp`, `CreationTools.cpp` | Picking/pointer reach, legacy support/obstacle reads and creation tools | 5 |
| `EngineInit.cpp`, `terminal_entry.cpp` | Boot/global providers, export source, navigation adapters, tool destination | 3, 5–6 |
| `SingularSetToSetCreation.cpp`: destination checks; Law action destination resolution in `ActionModel.hpp` | Explicit creation destination and relation registration | 5 |
| `ZoneLawMembership.cpp`, `LanguageSystem.cpp` | Law/Lexeme custody and active closure bookkeeping | 3, 5–6 |
| `ZoneNativePersistence.cpp`, `ZoneManager.cpp` save/load, `CodecChannel.cpp` | Named save/export destination and restored presentation selection | 5–6 |
| `WebSocketServer.cpp`, `EarthcallAPI.cpp`, `WebRealizer.cpp` | External projections, target lookup, creation/deletion/save destination | 4–6; preserve ForeignActuationGuard |
| `TerminalChannel.cpp` | Vocabulary reach, display focus, save feedback; separate terminal presence events | 5 |
| CreatorConsole `AssetsConsole`, `Create3DConsole`, `CreatorConsoleState`, `CreatorConsoleWindow`, `RelationsConsole`, `ZonesConsole`; `PerformanceMetricsWindow` | Presentation controls, undo/redo destination, births, relation edit/save, per-Zone timings | 5 |
| `LawGraphWindow.cpp`, `Time/Event/Event.hpp` | Entry-event vocabulary/documentation and subject semantics | 2, 5 |
| `PerspectiveManager.*`, `OntoMath/LineRestriction.cpp` `_model.active()` | Search false positives: perspective selection / mathematical model activation | No Zone migration |

Serialized policy exists in both JSON and ecform; unchanged format is not permission compatibility. Selection fields in frozen Zone/session fixtures need a versioned migration audit rather than blanket rewriting. The saved `law-line-scope` and disabled `law-line-preset-zone-entered` Laws subscribe to `zone-entered` as Zone-opening behavior. `law-terminal-identity-unlock` uses **terminal-zone-entered**, a separate presence channel. Adapt opening consumers explicitly before replacing Person-containment event semantics. The hardcoded 3D physics system is already retired; remaining locomotion support reads do not establish a physics migration task.

## Verification and continuation boundary

The initial focused baseline passed `confluence_court_test`, `dimensional_zone_test`, and `property_memory_access_test`. Seven downstream baseline tests passed: `zone_manager_test`, `world_switch_test`, both manager/load error-path tests, `zone_native_save_isolation_test`, `zone_material_closure_test`, `zone_relation_roundtrip_test`. The GLFW `zone_switch_invalidation_test` stalled in sandbox initialization, was terminated, then passed with desktop access in 1.27 seconds. This is an environment rerun, not a green sandbox result.

Final rebuild and execution passed **15 named tests**: the graph, Court, dimensional-Zone, Property memory, universal creation, Zone manager, world switch, manager/load error-path, native save isolation, Material closure, Relation round-trip, Formation merge, joy hierarchy, and Zone-switch invalidation witnesses. The final first twelve ran through CTest in the sandbox (8.06 seconds); Formation merge, joy hierarchy and Zone-switch invalidation passed with desktop access (3.61 seconds). The first two of those also timed out in sandbox GLFW/XPC setup before their successful desktop rerun. These are focused results, not a whole-suite verdict, app launch, native Court workflow, or Person acceptance.

The new graph test and changed Court/dimensional tests are built in the configured Release tree with assertions enabled by the test targets. `git diff --check` passes; AGENTS remains 199 lines. Build with the required CMake/OpenSSL flags in [Build and Environment](../BUILD_AND_ENVIRONMENT.md), then:

```sh
cmake --build build --target formation_partial_order_test confluence_court_test dimensional_zone_test property_memory_access_test -j8
ctest --test-dir build -R '^(formation_partial_order_test|confluence_court_test|dimensional_zone_test|property_memory_access_test)$' --output-on-failure --timeout 30 -j4
```

**Next:** finish Phase 1's concrete authored constitution/frame-binding, activity and scoped-order selection contracts, checked input/disclosure and bounded permission-bootstrap contract. The graph method is available for the explicitly transitive form; an edge-conditioned ordering is a different authored definition. Then implement the first complete Court runtime slice across Phases 2–4. Do not wire this helper to an implicit vector-front/custody winner. No new Person containment fields, plural public reading, activation policy, permission-context cutover, native control, save migration or installed app is claimed here. The [Person checks](../Agenda/Tasks/For%20Zach/Person%20Verification%20List.md#authored-active-zone-ordering-and-containment) remain pending.

### Concrete compatibility choice for Zach

**Historical December 1 proposal, superseded in its framing by Zach's December 3 correction linked above.** The upstream question is the authored shape of jurisdiction, including route/configuration scope, state definition and exclusivity, before conflict analysis. The narrower binary choice below was not adopted and should not be presented as the remaining authorial gate in that form.

The parent plan §7 left the meaning of existing scoped permission records open. The original review proposal, not an installed reinterpretation, was:

1. Existing `originZoneId` / `targetZoneId` name **authored act jurisdiction**. An admitted authored definition establishes which contexts apply to this actor, authorizing Law, effective bearer/cell, path and operation. The admitted definition/evidence is also the basis for validating explicit caller context. A caller's Zone pointer, qualified alias, presentation focus, storage residence, or generic containment result is not that evidence.
2. Preserve every applicable candidate until authored scope/order settles the act. A relevant scoped rule with missing or ambiguous applicability cannot disappear into the current `matching.empty()` open default: return an unresolved refusal. Already established unrelated operations retain the existing migration default and Kernel/device protections.
3. Do not silently rewrite old policy files. Isolated tests supply the definition explicitly: the Court denial applies to the effective common lamp cell under Court act jurisdiction, including when the actor views Copper/Indigo or chooses another qualified alias. Changing the authored applicability definition must be an independently authorized edit; changing focus cannot accomplish it.
4. Containment-derived jurisdiction remains authorable by defining it in that applicability structure. This proposal does not decree that every geometric overlap always governs every operation, or that custody always governs. An alternative authorial decision could give legacy scoped IDs an explicitly containment-derived meaning; that would need its own compatibility and incomplete-discovery witnesses.

The original request above is retained as history, not an outstanding demand to choose one fixed scope model. Follow the December 3 correction when specifying authoring and compatibility: preserve deliberate route differences, determine the same governed state/act and overlapping conditions, and establish contradiction before invoking resolution. Existing graph, mathematical fixture and characterization assertions do not implement that authored-scope representation. Codex / GPT-6 / session `01a2343a-a903-7b91-9fee-700d248442dd` / 2026-12-03T14:56:22-08:00; semantic interpretation and test naming/commentary corrected, production permissions unchanged.

December 3 verification: rebuilt `confluence_court_test` and reran it through CTest (passed, 0.67 seconds); the assertions are unchanged. Fourteen local links in this checkpoint and its parent plan resolve, and the correction heading exists. This correction does not rerun or recertify the December 1 fifteen-test matrix.
