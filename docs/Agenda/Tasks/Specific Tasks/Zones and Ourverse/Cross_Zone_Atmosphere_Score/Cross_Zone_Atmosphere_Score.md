# The Common Breath: a cross-Zone atmosphere score

**Main-checkout documentation import, 2026-11-30:** This document was brought over from `/Users/zacharyzhang/.codex/worktrees/active-zone-ordering/Earthcall`. Its implementation files and dated execution evidence remain associated with that checkout; this documentation transfer does not import code, scripts, tests, or saves, or certify the current main checkout. Run any historical reproduction commands from the stated source checkout.

**Commission and parent:** Zach requested shared Singulars and Properties, cross-Zone Relations, and cooperating Laws while preserving existing worlds and their authorship. This continues [Cross-Zone Cooperating Laws](../Cross_Zone_Cooperating_Laws/Cross_Zone_Cooperating_Laws.md). Astra selected the three existing atmospheres; Sixth-One Sun designed the distinct readings, canonical output custody, explicit rebinding, and separate preview. Nothing here changes the meaning of Person, Zone containment, or the active-Zone ordering plan.

**Status, 2026-11-28:** a useful isolated authoring slice passes ten Python checks and a production-linked C++ witness, including save/export and fresh Lexeme rehydration. No production C++ changes, installed-app changes, live-data writes, commits, or pushes. Native appearance, complete original interaction parity, and Person acceptance remain unverified.

## What is authored

The new `atmosphere-score` Zone owns the `atmosphere-score-source` Lexeme. Each original receives one additive non-spatial interpreter: `atmosphere-score-merry`, `atmosphere-score-veiled`, or `atmosphere-score-sunlit`. Six explicit Relations connect these interpreters to the canonical source and their respective Zones. The companion also retains these Relations so The Veiled Hour's legacy dictionary-shaped relation envelope remains untouched.

There are six ordinary authored Laws, named `atmosphere-score-bind-{merry,veiled,sunlit}` and `atmosphere-score-generate-{merry,veiled,sunlit}`. No new domain class, opcode, permission office, rendering channel, or audio behavior is introduced.

| State | Canonical custody and authored access |
|---|---|
| `scorePhase`, `scoreIntensity`, `scoreVariation` | Source Lexeme owns the cells; each interpreter deliberately binds a weak, read-only observation |
| `scoreRequest` | Source owns one cell shared by all three interpreters; a changed positive token requests a reading |
| `{merry,veiled,sunlit}ProposalColor`, `ProposalTempo`, `ProposalSeconds`, `ConsumedRequest` | Source owns distinct output cells per reading; that reading's interpreter shares them under local `proposalColor`, `proposalTempo`, `proposalSeconds`, `consumedRequest` paths |

`atmosphere-score-binding-requested` is an event directed to each interpreter. Its corresponding binding Law establishes all aliases. The generation Law requires that exact interpreter, its actual `interprets-score` Relation, a positive request, and a request different from its consumed token. The token is the invocation boundary: editing the score after consumption does not silently regenerate a draft. It is not a globally monotone counter or an authorization token.

Canonical output custody matters. Saving duplicate interpreter values in the companion alone was insufficient: restart hydration could preserve an original Zone's stale local Lexeme values. Rebinding every output to the companion source restores the intended canonical state without depending on equal serialized cell keys or duplicate-Lexeme load order. Lexeme cells are not automatically reunited across independent files.

All RGB components clamp to `[0,1]`, tempo to `[20,180]`, and duration to `[4,120]`. These are proposal Properties. Existing atmosphere expressions, material choices, geometry, clocks, and audio have no new binding to them.

For the executed score `(phase=.5, intensity=.8, variation=.25, request=1)`:

| Interpretation | RGB, approximately | Beats/minute | Seconds |
|---|---|---:|---:|
| The Merry Dancers | `(0.215, 0.697, 0.503)` | 83.1 | 26 |
| The Veiled Hour | `(0.467, 0.265, 0.647)` | 59.1 | 38 |
| Sanctuary of Sunlit Mist | `(0.881, 0.643, 0.377)` | 71.1 | 32 |

## Files and authorship

- [Authoring and preview tool](/Users/zacharyzhang/.codex/worktrees/active-zone-ordering/Earthcall/scripts/author_cross_zone_atmosphere_score.py)
- [Python preservation/codec checks](/Users/zacharyzhang/.codex/worktrees/active-zone-ordering/Earthcall/tests/singularity/test_cross_zone_atmosphere_score.py)
- [Production-linked runtime witness](/Users/zacharyzhang/.codex/worktrees/active-zone-ordering/Earthcall/tests/zones/cross_zone_atmosphere_score_test.cpp)

Installation patches each existing `zones/<original>/zone.json` additively, creates `zones/atmosphere-score/zone.json`, and creates six `laws/atmosphere-score-*/law.json` roots. Existing subtrees and existing installed Person edits survive. The new beings record Zach's existing commissioning DID `did:earthcall:dmvokvvtp4jwmhhkyzv23xanzyukspdv5aykm7okru3mdidyncga` and injector `Codex / GPT-6.1 Sol / Sixth-One Sun / atmosphere_score`. Earlier attribution is retained. Saved source-Lexeme provenance remains visible through `authoring.person` and `authoring.firstMover`; the legacy Lexeme writer does not retain every top-level seed metadata field.

The installer requires an explicit root and existing source identities matching their directory names. It stages beside each target, retains byte-identical hash-named backups outside identity discovery, checks additive preservation and concurrent edits, then replaces files individually. This detects cooperative concurrent edits; it is not a multi-file transaction or a kernel compare-and-swap. Existing dependencies must match this installer's identifier, injector, and commissioning author; unrelated collisions refuse before staging. Recognizable prior roots retain Person edits.

**Codec boundary:** production selects `.ecsave`, then `.ecform`, then JSON. The installer supports JSON patching only and refuses an authoritative binary sibling. Sunlit Mist actually has a preferred `.ecform` beside different JSON in this checkout, so direct installation against checkout/live roots is not a supported route. The isolated witness reads authoritative identities through the production codec, then creates a new decoded JSON first-seed fixture. It does not replace either source file.

The preview reads the companion's saved canonical source. Production Save Zone writes a MessagePack `MigrationRoot` envelope to `zone.ecform`; Python `msgpack` is required to read that form (1.2.3 was installed in the executed environment). Other binary forms refuse explicitly. The tool does not silently prefer stale JSON. It exports one completed common positive request to a new HTML file and refuses overwrites, unfinished requests, and invalid output bounds. This is a snapshot of saved Properties, not cryptographic proof that a Law produced arbitrary input data.

## Run and inspect in isolation

Use the assigned checkout `/Users/zacharyzhang/.codex/worktrees/active-zone-ordering/Earthcall`. The existing Release build is `/private/tmp/earthcall-cross-zone-build`; its cache names this checkout. Do not configure or build it concurrently with the other cooperating-Laws lanes.

```sh
cd /Users/zacharyzhang/.codex/worktrees/active-zone-ordering/Earthcall
python3 -B tests/singularity/test_cross_zone_atmosphere_score.py
(
  set -e
  mkdir /private/tmp/earthcall-cross-zone-build.lock
  trap 'rmdir /private/tmp/earthcall-cross-zone-build.lock' EXIT
  cmake --build /private/tmp/earthcall-cross-zone-build --target cross_zone_atmosphere_score_test -j4
  /private/tmp/earthcall-cross-zone-build/cross_zone_atmosphere_score_test --output /private/tmp/my-new-atmosphere-score
)
```

`--output` must name a new directory. The witness seeds only isolated data, invokes the actual EventBus/LawManager path, verifies and saves request 1, exports `common-breath.html`, then separately checks restart rebinding and extreme finite inputs. The retained HTML and checkpoint describe request 1; the later in-memory stress requests are not silently saved over that observation. Default invocation without `--output` removes its temporary fixture afterward.

To export another observation from an already saved companion checkpoint:

```sh
python3 scripts/author_cross_zone_atmosphere_score.py \
  --root /private/tmp/my-new-atmosphere-score \
  --preview /private/tmp/my-new-score-observation.html
```

`--root ROOT` without `--preview` performs additive installation into an existing JSON-only isolated root. It does not activate Zones, publish the binding event, or tick Laws. The runtime witness is the delivered repeatable invocation route; a native authoring control for this score is not delivered in this pass.

## Executed evidence and limits

Ten Python checks pass: additive preservation/backups, idempotence with Person edits, concurrent-edit refusal, missing-source refusal, identity/path collision refusal, matching-ID provenance collision refusal, binary-shadow refusal, saved-codec precedence, ungenerated-preview refusal, and completed-preview/no-overwrite behavior.

The C++ witness passes with the authoritative source fixture: normal `switchTo`/`mountZone` activation and endpoint retry; actual authored event binding; canonical pointer/cell equality; weak-write refusal; one shared request authored through another interpreter; independently expected RGB/tempo/duration; no replay after consumption; companion persistence; preview from actual saved output; cleared-LanguageSystem rehydration and deliberate rebind; upper/lower finite-input clamps; and negative-request refusal. The installed original Zone JSON files remain byte-identical throughout runtime. The visual-state comparison retains object/field/material values but excludes `stakeholders` application metadata, which boot physics Laws append even for unchanged numeric state. It is not native pixel evidence.

Latest retained authoritative-source artifact: `/private/tmp/earthcall-atmosphere-score-authoritative-20261128/common-breath.html`. Logs: `/private/tmp/earthcall-cross-zone-atmosphere-build.log`, `/private/tmp/earthcall-cross-zone-atmosphere-test.log`, and `/private/tmp/earthcall-cross-zone-atmosphere-retained.log`. The earlier non-authoritative fixture observation is superseded by this retained run.

The three checkout JSON sources and three corresponding live-data JSON sources still match the supplied November 27 SHA-256 baseline. Sunlit Mist's checkout binary was separately read and hashed before the final witness; no source binary is rewritten by this lane. The test supplies the real shared `material.cathedral_basalt` dependency through its production root codec and normal global Material manager, with no test-only ownership workaround.

Existing debt is explicit: The Veiled Hour's `formationRelations: {relations: []}` is ignored by current relation hydration, while the Save Zone loss guard counts that dictionary as one stored entry and refuses its ordinary save when live Relations are empty. An observed test failure established this; this lane does not alter the codec or evade the guard. Saving the new companion is the supported checkpoint route. Initial unresolved-endpoint warnings can still precede normal retry; the companion's actual Relations and generation are tested. The separate Craft Formation lifetime crash is not repaired here. TransferPolicy still has first-active jurisdiction debt; weak aliases and open matched operations do not establish universal AAA or complete cross-Zone mediation.

## Person checks and coordination handoff

- [ ] Open the retained `common-breath.html`: confirm three clearly labeled, distinct colour readings and the table's tempo/duration values; judge whether this separate score is useful.
- [ ] Before any future native deployment, compare the original three atmospheres under the proposed active closure, including their existing interactions, animation, sound, and restart behavior. This pass has no native acceptance claim.

The coordinating chat owns the shared Agenda indexes and Person Verification List. Add the first check there with this task link; retain the second as a future deployment gate. This lane intentionally owns only its script, two focused witnesses, and this task document. Core codec repair, a native binding/request control, codec-aware inhabited-save authoring, and cross-Zone jurisdiction remain follow-up work.

*Codex · GPT-6.1 Sol · Sixth-One Sun · session `01a223de-9639-7723-b3ce-e9c673eef7a3` · parent `01a1fc29-5539-7f12-bc32-783dde165cfc` · 2026-11-28T12:47:20-08:00 (America/Los_Angeles).*
