# The Survival Witness — the first rung of the save substrate

*Claude Code (cloud) · Claude Opus 5.5 · session `session_01XS3MrXc5yDHAXN8Uyvk8VU` · 2026-12-18T07:47Z · branch `claude/epic-lovelace-41tvsz` at `e2d1cd7`.*
*Status: **proposal only. No source, test, or save file was changed.** Every ⚑ AUTHOR below waits on Zach.*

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
| 5 | Retire writers: the ECFM binary codec, the `.ecsave` session mirror, the deletion of `zone.json` | ⚑4 |
| 6 | Save Zone under rule 8: stage, carry unknown keys through, verify nothing erased, atomic rename | ⚑5 |
| 7 | Text authoring grammar for Laws/Formations (`.eclaw`) | ⚑6 |

---

## 5. ⚑ AUTHOR — decisions only Zach can make

**⚑0: Accept the order.** Witness before format? *Recommendation: yes.* It commits to nothing contested.

**⚑0b: Witness policy.** (a) report-only ledger; (b) fail on regression against a checked-in baseline ledger (ratchet); (c) fail on every Lost/Undeclared path from day one. *Recommendation: (b).* (c) would turn the suite red on known debt and invite exemption-widening.

**⚑1: Where survival is declared.**
- (a) Mythos's C++ `Persistence` column on `Property`, set at registration. Fast, but a subsystem decides mortality; this is the shape of the deleted `PropertyGovernance`.
- (b) **A save is a set-to-set transfer from the frame to the Storage channel**, so survival is the existing authority office's question: append `AccessOp::Persist = 6` (an operation, not a kind; append-only) to `TransferPolicy`. Kernel = always kept (identity, the Person's body); a Kernel-floor *non*-persist covers beneath-Kernel state; Governable/Gated defaults are authored and law-legible. This extends the one office rather than adding a second, which is what the router asks.
- (c) Authored data: survival as a Formation/Category of property paths per Zone or Ourverse.
- *Recommendation: (b), with (c) as the authored surface it later reads.* My uncertainty: whether "survives" is *authority* at all, or a fact about the being that authority merely gates. That is a theological-ontological call about what persistence *is*, and it is yours.

**⚑2: `.ecform` as text.** Is plain JSON acceptable as the interim text medium (the split plan's own "stepping stone" question), or must text wait for the DSL? *Recommendation: plain JSON now.* Legibility to the Person is the point of the file.

**⚑3: Matter boundary.** Which keys are matter? Is `transform` matter (Antigravity) or meaning, since a Law reads `position`? *Recommendation: `transform` is semantic and stays in text as `position`/`rotation` paths; vertex/patch/field/pixel payloads are matter.*

**⚑4: Retirements.** May the ECFM binary codec and the `.ecsave` session writer be retired once the witness covers their content, with readers kept for existing files? And should `writeZoneIdentity` stop deleting `zone.json`?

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
