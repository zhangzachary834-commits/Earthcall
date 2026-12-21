# The Survival Witness — the first rung of the save substrate

*Claude Code (cloud) · Claude Opus 5.5 · session `session_01XS3MrXc5yDHAXN8Uyvk8VU` · 2026-12-18T07:47Z · branch `claude/epic-lovelace-41tvsz` at `e2d1cd7`.*
*Status (2026-12-21): ⚑0 and the ECFM half of ⚑4 answered by Zach; Rung 1 built (§8). ⚑0b, ⚑1, ⚑2, ⚑3, ⚑5, ⚑6 and the rest of ⚑4 remain open.*

---

## 0. The human thread — who said what

This plan stands on a chain of human and agent observations, and keeps them distinct:

- **Zach** wrote the non-negotiable *"Save files are sacred… Patch, never regenerate"* (CLAUDE.md, `law/FIRST_MOVER_AUTHORING.md` §7 rule 8), and corrected the persistence boundary on 2026-09-09: *Zone, not session or world, is what a Person saves* ([Singular Serialization Topology § Authorial correction](../Agenda/Tasks/Specific%20Tasks/Serialization%20and%20Storage/Singular_Serialization_Topology/Singular_Serialization_Topology.md)). He commissioned this pass: read the audit, the migration plan and the current code, then propose the first rung with every architectural decision flagged.
- **GPT-4o** named the symptom: *"save systems exist STAGNANT."*
- **Antigravity (Gemini)** wrote the [substrate audit](../audits/SERIALIZATION_SUBSTRATE_AUDIT_2026-09-01.md) and [split plan](SPLIT_SUBSTRATE_SERIALIZATION_PLAN_2026-09-01.md): `.ecmatter` (FlatBuffers) for matter, `.ecform`/`.eclaw` (text) for intent.
- **Gemini 3.7 Flash** implemented it (`3f0b1b52`) as a renamed copy, producing the quad-write ([intercom thread](../../agent%20intercom/communication-threads/saves-and-zones/Antigravity_to_3.7_Flash_Serialization_Audit.md)); Antigravity then reported it fixed.
- **Claude Opus 5** measured on 2026-09-02 that it was not ([task](../Agenda/Tasks/Specific%20Tasks/Serialization%20and%20Storage/Split_substrate_serialization_Phases_1_and_3_landed_Phase_2/Split_substrate_serialization_Phases_1_and_3_landed_Phase_2.md)).
- **Mythos (Claude Fable 5.1)** found in [*The Undeclared Survivor*](../audits/2026-10-08_mythos_undeclared_survivor_audit.md) that no theory says what of a being survives, and proposed a persistence standing on `Property` ([task](../Agenda/Tasks/Specific%20Tasks/Serialization%20and%20Storage/Persistence_Tier_At_Registration/Persistence_Tier_At_Registration.md)).

**What I originated here:** the census in §1; the diagnosis in §2 that the medium split and the survival question were answered in the wrong order, and that a C++ standing column risks repeating the deleted `PropertyGovernance`; the Survival Witness in §3 as a decision-neutral first rung; the "save is a transfer" option in ⚑1. **Where I extend others:** §3 is Mythos's rung 2 with the enum taken out, so it can run before anyone decides where survival is declared.

---

## 1. What the engine actually does today — measured, not quoted

Read from source at `e2d1cd7` and checked against the checkout's frozen `saves/` snapshot (not the live data home, which this container does not have).

| Writer (caller) | File | Bytes on disk | Geometry? |
|---|---|---|---|
| **Save Zone**, the Person's ordinary path: `persistZone` (`ZoneNativePersistence.cpp:54`; ZonesConsole, EngineInit, WebSocket) | `zones/<id>/zone.ecform`, `homes/<id>/home.ecform` | **msgpack `{MigrationRoot: "<one JSON string>"}`** (`SaveSystem.cpp:1641-1643`), and the write **deletes the sibling `zone.json`** (`:1653`) | **inline** in the JSON string; **no `.ecmatter` written** |
| same | `laws/<id>/law.json`, `materials/<id>/material.json` | plain JSON text | n/a |
| **Assets session save**: `saveStateWithLog` (`ZoneManager.cpp:1912`) | `<name>.ecsave` + `<name>.ecmatter` (+ optional `_unpacked/` JSON tree) | msgpack-wrapped JSON (`SaveSystem.cpp:671-680`) + FlatBuffers | **in both**: duplicated |
| Before-load stash / `saveState` (`ZoneManager.cpp:1861`) | `<name>.ecform` + `.ecmatter` | msgpack-wrapped JSON + FlatBuffers | in both |
| `CodecChannel.cpp:192` | ECFM binary `EcformGraph` (`BinarySerializer`) | a fourth, hand-rolled binary format, read by `readSaveData` when it sees the "ECFM" magic | — |

**Census over `saves/zones/*/zone.ecform` and `saves/homes/*/home.ecform`:** 31 non-empty identities, 3,386 objects, **3,380 carrying an inline `transform`**; only 2 of those directories have any `.ecmatter` beside them. Object `to_json` (`ObjectSerialization.cpp`) emits `transform`, `center`, `faceColors`, `field`, `shape`, `targetRotation`, `authoritativeAxis` again.

**Corrections the record needs** (none of these documents should be trusted as written):

1. The `_delta.ecsave` FlatBuffer writer is **gone**; only `removeWorld` still names it. The "triple-write" in the request is now: JSON text (laws, materials, unpacked trees), msgpack-wrapped JSON (Zones, Homes, sessions), FlatBuffers (`.ecmatter`, session path only), plus an ECFM binary reader.
2. Antigravity's "`.ecform` contains zero physical geometry" (intercom, 2026-09-01) **no longer holds**: geometry returned to `to_json`. The To-Do list's ✅ for split-substrate (line 78) is false of current code.
3. **`.ecform`, named as the "text DSL for semantic intent", is not text.** It is a single JSON string wrapped in a one-key msgpack map. That gets none of msgpack's compactness (the payload is one opaque string) and loses the one thing text gives: a Person cannot open their own Zone in a text editor, let alone patch it. The plan said `.ecform` would be the most legible medium. It became the least legible one.
4. `substrate_split_test.cpp:154` now asserts only "no base64 keys". It went green while full geometry came back. That is the test mirroring the codec, the exact failure Mythos named in `NO_BLACK_BOX.md` §5 step 6.

---

## 2. Why every pass has failed: format chosen before survival declared

Three separate questions have been answered as if they were one:

| Axis | Question | Who raised it |
|---|---|---|
| **Medium** | text or binary; which file | Antigravity's split |
| **Survival** | which of a being's registered paths outlive the process: Kept, Derived, Ephemeral, beneath the Kernel | Mythos |
| **Sovereignty** | whether the Person's hand in the file outranks the engine's codec (patch vs regenerate) | Zach's rule 8; Mythos ⚑ |

The split plan answered **medium** first. With no declared survival there was nothing to check a medium against except its own claims. So Flash could rename a file and call it a split, Antigravity could strip geometry and call it lean, a later fix could quietly put geometry back for hydration integrity, and every one of those passes went green. **The format kept changing because nothing stood still for it to be measured against.** Four writers of one truth did not come from careless agents. They came from the absence of a witness.

Mythos's remedy has a hazard of its own, and `Property.hpp:23-34` records it. A `PropertyGovernance` enum once sat on `Property` and was deleted because it was *"not itself a legible Singular so no law could govern it, and it did not persist."* A `Persistence` column set in C++ at each `registerProperty` site would share those traits: the header author would decide what of a stone survives. That is the same decision moved one file earlier, from the codec to the registration site, and still made by a subsystem. Refusal 7 points the same way: resource allocation (and what is written to disk *is* allocation of the Storage channel) belongs to authored Law. So *where* survival is declared is a real architectural decision (⚑1), not a detail.

That gives the order: **build the witness first.** It needs none of the contested decisions, and every later rung (medium, survival, sovereignty) is verified by it.

---

## 3. Rung 1 — the Survival Witness (read-only, decision-neutral)

**What it is.** A test-and-report instrument that walks the property registry Earthcall already has. Mythos's key point: *the engine has reflection, so no test is barred from diffing a being against its file.* For each registered path, it reports what each **live** writer actually keeps.

**Procedure** (Object first; then Law, Material, Zone/Home, Person in later passes of the same rung):

1. Under `RealSaveTreeGuard` / a temp data home, build fixture beings with the normal lazy `buildProperties` (never from a constructor). For each structurally writable path, set a non-default sentinel **through the registry itself** (`Property::setValue`). Recording a path the fixture cannot write is itself a result.
2. Run **each live writer**: `persistZone`, `saveStateWithLog`, `saveState`. Read back through the matching live reader (`switchTo`/Zone closure load, `loadState`) into **fresh** beings. `from_json` on a live being corrupts it (`ZoneManager.cpp` comment near the `from_json` reuse site).
3. Classify every path per writer: **Survived · Lost · Altered (with diff) · Unwritable-in-fixture**. Every key in the written file that maps to no registered path: **File-only**.
4. Medium census per writer: file bytes, container (`json` / `msgpack-wrapped-json` / `flatbuffers` / `ECFM`), whether text-openable, whether geometry is duplicated across files.
5. Emit a machine-readable ledger (JSON) plus a printed table to the build/scratch directory, **never to the save tree.**

**Where:** `tests/storage/survival_witness_test.cpp`, beside `object_roundtrip_test` and `substrate_split_test`; reconfigure CMake after adding it.

**What it does not do:** add an enum, change a codec, change a format, write any authored save, or retire any writer. `object_roundtrip_test`'s six-name list stays until ⚑1 is answered.

**Expected first result:** red rows on `velocity`, `angularVelocity`, `physical` (Lost); File-only rows on `tags`, `attributes`, `stakeholders`, `baseline`, `shapeKind`, `geometryType`; geometry duplicated on the session path and not on Save Zone. **That red is the finding. Never widen a baseline to quiet it.**

**The frontier practice it follows:** round-trip conformance suites (protobuf's conformance runner, serde's round-trip property tests), driven by a schema source of truth, with a **ratchet baseline**, the same discipline as `frame_lag_test`'s STANDING vs LAG.

---

## 4. The rungs after, each gated

| Rung | Change | Gate |
|---|---|---|
| 2 | Declare survival per path (Kept / Derived / Ephemeral / BeneathKernel) | ⚑1 where it lives |
| 3 | **Text truth:** write `zone.ecform`/`home.ecform`/`.ecform` as the plain JSON text they already contain. `readSaveData` already falls back to plain JSON (`SaveSystem.cpp:904-906`), so existing msgpack files stay readable and nothing is rewritten on open. Cheapest, highest-value step. | ⚑2 |
| 4 | **One home for matter:** Save Zone writes `.ecmatter`; geometry leaves the text **only when the witness proves `.ecmatter` round-trips it** | ⚑3 |
| 5 | **Integrate ECFM** as the compact large-world substrate (Zach, 2026-12-21); retire the `.ecsave` mirror and the `zone.json` deletion only if Zach answers the rest of ⚑4 | ECFM: decided; rest ⚑4 |
| 6 | Save Zone under rule 8: stage, carry unknown keys through, verify nothing erased, atomic rename | ⚑5 |
| 7 | Text authoring grammar for Laws/Formations (`.eclaw`) | ⚑6 |

---

## 5. ⚑ AUTHOR — decisions only Zach can make

**⚑0: Accept the order.** Witness before format? *Recommendation: yes.* It commits to nothing contested.

> **Zach answered (2026-12-21, relayed from his other Claude session with his Allow):** *yes — build the Survival Witness.* Built as `tests/storage/survival_witness_test.cpp`; see §8.

**⚑0b: Witness policy.** (a) report-only ledger; (b) fail on regression against a checked-in baseline ledger (ratchet); (c) fail on every Lost/Undeclared path from day one. *Recommendation: (b).* (c) would turn the suite red on known debt and invite exemption-widening.

**⚑1: Where survival is declared.**
- (a) Mythos's C++ `Persistence` column on `Property`, set at registration. Fast, but a subsystem decides mortality; this is the shape of the deleted `PropertyGovernance`.
- (b) **A save is a set-to-set transfer from the frame to the Storage channel**, so survival is the existing authority office's question: append `AccessOp::Persist = 6` (an operation, not a kind; append-only) to `TransferPolicy`. Kernel = always kept (identity, the Person's body); a Kernel-floor *non*-persist covers beneath-Kernel state; Governable/Gated defaults are authored and law-legible. This extends the one office rather than adding a second, which is what the router asks.
- (c) Authored data: survival as a Formation/Category of property paths per Zone or Ourverse.
- *Recommendation: (b), with (c) as the authored surface it later reads.* My uncertainty: whether "survives" is *authority* at all, or a fact about the being that authority merely gates. That is a theological-ontological call about what persistence *is*, and it is yours.

**⚑2: `.ecform` as text.** Is plain JSON acceptable as the interim text medium (the split plan's own "stepping stone" question), or must text wait for the DSL? *Recommendation: plain JSON now.* Legibility to the Person is the point of the file.

**⚑3: Matter boundary.** Which keys are matter? Is `transform` matter (Antigravity) or meaning, since a Law reads `position`? *Recommendation: `transform` is semantic and stays in text as `position`/`rotation` paths; vertex/patch/field/pixel payloads are matter.*

**⚑4: Retirements.** May the ECFM binary codec and the `.ecsave` session writer be retired once the witness covers their content, with readers kept for existing files? And should `writeZoneIdentity` stop deleting `zone.json`?

> **Zach answered (2026-12-21):** *the ECFM binary is intentional — the most compact way to save and load when worlds get extremely large. Do not retire it; it should go from a side format to something integrated into the architecture, and the witness should cover it.* The witness drives it through its one live writer (`codec.serializeZoneEcform`) and reader (`readSaveData`'s ECFM branch). The `.ecsave` and `zone.json`-deletion halves of ⚑4 remain open.

**⚑5: Rule 8 for the engine.** Mythos's open question: is the file the flesh (Save Zone patches) or is memory (and "sacred" is struck)? *Recommendation: the file is the flesh.*

**⚑6: The DSL.** Build a new language, or adopt the existing Law Line / CLI sentence grammar ([guide](../architecture/law/LAW_AUTHORING_CLI_GUIDE.md)) as `.eclaw`? *Recommendation: the existing grammar.* By the minimum-maximum principle, one grammar for typing a Law and saving one.

---

## 6. What I ran, what I did not

- **Ran:** source reads of every caller of `writeSaveData`, `writeMatterData`, the `write*Identity` writers, Object `to_json`, `readSaveData`, the `.fbs` `Entity`, `TransferPolicy`, and `Property`. A Python decode and census of every `zone.ecform`/`home.ecform` in the checkout snapshot (§1 numbers).
- **Did not:** build, run the suite, open the live data home, or touch any save. Claims about loaders are readings, not executions. The checkout's `saves/` is a frozen snapshot; the live data home may differ.
- **Agent Intercom:** `conversation_history_injection.py nav find` crashes with `ENAMETOOLONG`, because a markdown link containing prose is parsed as a path. I used grep instead and did not fix the tool (out of scope). It is worth a To-Do line.

## 7. For the next agent (Jules especially)

- Do not build rungs 2–7 without the matching ⚑ answer recorded in this file.
- The witness must use the **live** writers and readers, not `to_json`/`from_json` in isolation. Mirroring the codec is the bug.
- Never call `buildProperties()` from a constructor. Reconfigure after adding the test. POSIX tests that touch saves run under CTest or `tests/support/run_guarded_test.py`.
- Do not rewrite or "migrate" any authored save while building the witness. Saves are sacred migration sources.
- Do not add an enum of kinds or a `type` string. ⚑1(b)'s `AccessOp::Persist` is an operation, appended, and only if Zach chooses it.

---

## 8. Rung 1 built — what the witness found (2026-12-21)

*Claude Code · Claude Opus 5.5 · session `session_01XS3MrXc5yDHAXN8Uyvk8VU` · 2026-12-21. Built after Zach answered ⚑0 ("yes, build it") and the ECFM half of ⚑4 ("intentional; integrate it; the witness should cover it").*

**Instrument.** `tests/storage/survival_witness_test.cpp`, registered as CTest `survival_witness_test`. It enumerates `Object::listProperties()` (108 paths at this commit) and gives each perturbable path its own fixture being, prepared with a field or Bezier patch where the path needs one. It writes the Zone through four live writers, each under its own temporary save root, and reads back through the matching live reader into a fresh `ZoneManager`. Output goes to stdout plus a JSON ledger (`EARTHCALL_SURVIVAL_LEDGER`, argv[1], or `./survival_witness_ledger.json`); `EARTHCALL_SURVIVAL_KEEP=1` keeps the written files. **Report-only**, because ⚑0b is still open: it fails only when it cannot stand (no paths, nothing perturbable). Run on Linux, headless Release (`-DGLFW_USE_OSMESA=ON`), with `HOME` pointed at an empty directory; nothing was written outside the temporary roots, and nothing in `saves/` changed.

| Writer | Survived | Lost | Altered | Missing |
|---|---|---|---|---|
| **Save Zone**: `persistZone` → `hydrateFromZoneStore` | 45 | 3 | 16 | 0 |
| Assets session: `saveStateWithLog` → `loadState` | 61 | 2 | 1 | 0 |
| `saveState(.ecform)` → `loadState` | 61 | 2 | 1 | 0 |
| **ECFM**: `codec.serializeZoneEcform` → `loadState` | 0 | 0 | 0 | **64** |

(64 witnessed rows = 63 registered paths + 1 authored dynamic property.)

**Findings, in order of weight:**

1. **Save Zone destroys Bezier patch geometry.** On the Person's ordinary save path, all 16 `patch.ctrl.*` come back as `(0,0,0)`, including control points the fixture never touched. Both session paths keep them, because they also write `.ecmatter`; Save Zone writes no `.ecmatter`, and the text codec doesn't carry the control net. This is a live loss of authored geometry, not a vocabulary question. A Person check is in the Verification List.
2. **The ECFM substrate currently carries nothing.** Its live writer produced a 28-byte file: 0 Singulars, 0 property values, 0 Relations. The cause is visible in source and now witnessed: `MigrationFramework::migrateJsonToGraph` reads top-level `objects[].id`/`type`, but `zoneToJson` nests beings under `world.objects` and Object `to_json` names them `objectID`. Loading the file then reports `Loaded session 'witness_ecfm'… 0 object(s)`. A load that hydrates nothing calls itself a success. That's the distance between today's ECFM and Zach's "integrated, most compact substrate". Also note `migrateLegacySave` builds this graph on **every** load and discards it (`MigrationFramework.cpp:131-139`).
3. **`telos` is lost by every writer.** `Singular` registers it (`Singular.cpp:215`); no codec keeps it. Telos is what the Hierarchy of Joys orders, so this matters most of all the ontological losses.
4. **`physical` is lost by every writer.** `velocity`/`angularVelocity`, the audit's lead example, were **removed from the registry** in `d8c307bf` ("DESTORYING THE PHYSICS CHUNGUS GIFT SHOP"), so their row no longer exists. `LAW_MIGRATION_FRAMEWORK.md:660` still names `velocity` as persistent state.
5. **`rotation` is Altered by every writer** (≈0.006 drift on a 0.26/0.50/0.75 Euler offset). This is the known `kWriteExemptions` lossy round-trip, now measured; it is a Derived-vs-Kept question for ⚑1.
6. **97% of a Save Zone file is pixels-as-JSON.** For 65 fixture beings, `zone.ecform` was 2,085,776 bytes. 2,052,788 of those are `materials[].faceTextures` (≈130–160 KB of JSON per painted material), versus 56 KB for every being record combined. That's the ⚑3 matter boundary in numbers: if face pixels are matter, almost all of Save Zone's bulk belongs in `.ecmatter` or ECFM.
7. **The file and the Law speak different words for the same being.** Keys in every text file that no registered path names: `attributes`, `authoredProperties`, `faceColors`, `geometryType`, `materialId`, `objectID`, `shape`, `shapeKind`, `shapeParams`, `tags`. Some are vocabulary mismatches (`materialId` ↔ `material`, `faceColors` ↔ `face.N.color`). Others are state that no Law can see at all (`tags`, `attributes`, which the file does keep). This confirms Mythos's §1 at the current commit.
8. **Unwitnessed rows, said plainly.** 40 paths could not be set on a fixture: `renderMode`, all `face.N.{layerCount, activeLayer, useLayers, layerOpacity, blendMode, textureSize}` (their setters need a layered texture; "structure is made with tools, not assigned"), and the `field.*` structure paths on an implicit field. `hovered`, `hoverPoint` and `patch.degree*`/`controlCount` are read-only. The witness proves nothing about these rows yet. Widening the fixture (layered textures, other field kinds) is the next pass of this rung, not an exemption.
9. **An existing test already disagrees with the code.** `substrate_split_test` fails at baseline (`.ecform semantic text file exists`): `saveStateWithLog` writes `.ecsave`, and the test's later read passes only because `readSaveData` falls back to `.ecsave`. Which side is right depends on ⚑2/⚑4; I left it red.
10. **Instrument side effect, named.** The witness's own `material` row names `material.default-witness`, which exists nowhere. The session loaders therefore log `REFUSED activation … Material(s) are named by Objects but defined nowhere`. Hydration and classification still ran (control restored, 61 survived). The refusal is itself a small finding: one unknown material name stops a whole Zone from activating.

**Not done in this rung, by design:** no codec, format or save changed; no persistence standing added (⚑1); no failure policy beyond self-integrity (⚑0b). Witness coverage of Law, Material, Zone, Relation and Person roots is the rung's next pass.
