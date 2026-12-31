# What generalizes across Earthcall’s workshops?

**Living technical report · Garden Room through Atomic v23, Garden Radiance and editable palettes · 24 December 2026**

**Finding.** Pixel Atelier and Shape Garden can both supply newly created works to one Home. They share a rule for *which work comes next*. They still use different means to find works, verify a change and display the result. Pixel Atelier and Tide Studio now use one compiler for two independently ordered collections. Both use A and B. Home can restore the correct A even after the workshop unlists it. Integrating an unfamiliar kind of work still requires someone who knows the workshop’s vocabulary to write the connection.

**For the next agent.** Start with the [executable transfer recipes](../architecture/law/GROUPED_PROPERTY_TRANSFERS.md). The [shared Python module](../../scripts/law_transfers.py) generates the same Law data across workshops.

**Screen handoff.** The [same refused final write](#a-refused-screen-handoff) left an authorized painting usable and a previously released view empty.

**Atomic pause.** [Grouped weak observation](#atomic-release-of-a-view) keeps the selection and the displayed view together if either transfer is refused.

**Persistent pause.** A [saved restoration condition](#persistent-pause-and-live-return) kept one pin blank across restart. Lifting it left the subsequent borrow subject to TransferPolicy.

**Suspension.** The [disposable observation trial](#suspending-one-observation) releases one view while retaining the selection, denies a new borrow and restores the same original on a later permitted opening.

**Radiance.** A [17 × 16 painting](#independent-wall-and-easel-after-recovery) stayed pinned through recovery while the easel reopened a different 16 × 17 work.

**Interrupted saving.** A [committed group](#coordinated-zone-saving) can finish on restart even when the writer exited between two Zone replacements.

**Restart.** The [fresh-process trial](#cross-zone-membership-after-restart) removes the seed graph and checks that Home refers to Shape Garden’s actual reopened works.

**Relation-selected membership.** A [checked route](#relation-selected-membership) can follow a role in one Zone and require direct membership in a Formation held by another.

**Named participants.** A [checked route](#named-participant-continuity) can require uninterrupted participation in one specified membership while tolerating temporary changes elsewhere.

**Source roster continuity.** [Two checked routes](#source-roster-continuity) disagree deliberately about a temporary departure. Only one requires uninterrupted membership.

**Binding continuity.** A [same-cell reattachment](#binding-continuity) can leave every final comparison unchanged. The checked group now remembers the interruption.

**Mixed branches.** A [declared Property comparison](#mixed-branch-evidence) can fail late while an independent Relation still supports the action. No extra Property read is needed.

**Alternative branches.** A [surviving alternative](#alternative-relation-evidence) can support a publication when another branch fails.

**Absence update.** A [newly matching Relation](#absence-at-publication) can now stop an otherwise prepared publication when the Law required its absence.

**Relation update.** [Home checks the edge it used](#relation-continuity) even if all listing values are unchanged.

**Shared-cell update.** The rebuilt Atomic launcher [checks cell identity and revision](#shared-cell-publication) even when the final value looks unchanged.

**In the original v23.** [Atomic listing publication](#atomic-listing-publication) closes the demonstrated stale wrap. New C++ validates the declared evidence immediately before publishing seven Properties.

**In v22.** Home [checks excluded works again](#rechecking-exclusions). A relisting can still be missed if it happens after the final check of that work.

**In v21.** [Two Laws counting one work](#distinct-sculpture-contributions) can no longer compensate for a missing contributor in the tested rotation.

**In v20.** Home keeps the current sculpture if an unreadable listing might change which work comes next. [See the test and assumptions](#checked-sculpture-search).

**In v19.** Home retains the played v17 collection alongside the v18 orientation and notice Laws. Painting C is pinned while page 5 is on the easel. The two references survived reopening.

**In v18,** Home can copy the orientation of a tilted box while retaining its own placement and scale. A failed acquisition keeps the previous selection and displays “Could not exhibit solid” when feedback is writable.

**Consequence for a painter.** Unlisting a painting stops new selections through the rotation. A wall already following that painting can still show the very next stroke, even after a restart. This is the most important observable difference between the trial’s behavior and a possible human understanding of “withdraw.”

Zach commissioned a digital Home where people can create, exhibit, return and continue across existing Zones while authority relations develop. He asked that earlier work survive, that new C++ dependencies be disclosed, and that this analysis continue across passes. His distinction between authored jurisdiction and mere identity of a referent governs the conclusions below. The implementation choices and proposed tests are the contributors’ work. The trial makes no permanent decision for a Person about who may keep looking.

[Mechanisms](#what-home-actually-receives) · [Selection](#one-ordering-rule-two-executions) · [Authority](#who-may-keep-looking) · [Storage and cost](#what-history-costs) · [Evidence](#evidence-and-reproduction) · [Declared collections](#declaring-collections) · [Projection](#grouped-sculpture-projection) · [Orientation](#orientation-and-exhibition-feedback) · [Continuity](#continuing-a-saved-room) · [Update procedure](#maintaining-this-report)

| Scope | Current boundary |
|---|---|
| Source | Main checkout on `sync-from-earthcall-main`. v20 through v23 prepared over `da39ac109`. v17 through v19 developed over `2e8769fb8`. Earlier checkpoints include `3d2d49705` and `fdb453ed3`. |
| Runtime | Separate macOS WebGPU trial via [Run Garden Room Atomic.command](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Atomic.command). No inference about an installed app, a shared network session or a Person’s acceptance. |
| Data | The launcher continues v22 once into `scratch/capture-verification/garden-room-exhibition-v23/data`. Reopening an edition preserves it. Later work in other rooms does not automatically follow. |
| C++ | v23 adds scoped read validation in the engine and an adapter in the launcher. v19 through v22 change the walkthrough only. v18 adds an opt-in orientation operation. v17 extends grouped copying to four native Object Properties. v14 through v16 added walkthrough code only. It still depends on earlier engine extensions and the temporary C++ trial host. The First Mover writes workshop-specific data in Python. |
| Companion records | The [implementation plan](../plans/EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md) preserves dated experiments. The [participant specification](../plans/RELATION_BOUND_LAW_PARTICIPANTS_SPEC_2026-12-14.md) defines resolution and checkpoint witnesses. This report analyzes the claims those experiments support. |

## What Home actually receives

A Person can leave a painting on the wall, create two sculptures, list both, cycle the sculpture, unlist one and reopen Home. The native test checks the identity of the painting’s cell **and** the identity and four displayed Properties of the sculpture. A screenshot alone cannot tell which of these relations held.

| Route | Participant and identity | What crosses the boundary | What to inspect after a change |
|---|---|---|---|
| Shared swatch to Shape Garden | `home-swatch` and the consuming tool | A shared color can be sampled for a particular act | Change the swatch, create another solid and check the earlier solid’s color. |
| Pixel Atelier editing | One original in a book, selected by painting key | The easel shares the original’s mutable cells. Page, label and active key are copied. | Switch A → B → A. Check history cells as well as pixels. |
| Pixel Atelier exhibition | Follow the easel, pin a named member or resolve an accepted original by key | A weak observation of the resolved canvas cell | Change the editing page, then edit the pinned original. A stable pin and a following easel answer different questions. |
| Tide Studio · Hang tide | A local A scoped to the named Tide offer | Weak observation of tide-window.sea | Deny the tide borrow, hang the painting, then unlist and change the tide under an accepted pin. |
| Tide Studio · Next tide | A or B in the Tide collection | Weak observation of the selected plate’s horizon | Check Frost first, deny Dusk, retry and reopen with Dusk unlisted. |
| Dawn Study | An invited Zone presents `first-light.light` | A weak vector field through the same frame as a painting | Verify exact source cell, reject a denied borrow, then retry. |
| Ink Studio | A common Material referenced by both Zones | A material-backed texture in a separate frame | Reopen and compare the texture. This route needs no Atelier history or painting key. |
| Shape Garden | A generated object constrained by edition, identifier and birth serial | A Home object receives copies of `field.expr`, `field.extent`, `rotation` and `color` through a standing Law | Check the original identifier and serial even when two solids look identical. Check the four values separately. |

A Singular participating in several Zones, two Singulars sharing a Property cell, and two values that currently compare equal are three different facts. The [Zone removal regression](../../tests/law/zone_switch_invalidation_test.cpp) concerns participation. The [nested field regression](../../tests/singularity/property_memory_access_test.cpp) concerns whether a write reaches the underlying mathematical value. The [two-provider walkthrough](../../scratch/probes/garden_room_walk.hpp#L329) checks both identity and representation. None alone establishes all three facts.

### Where selection happens

The following example is the authored **follow** route. A live collection pin takes a different path.

```text
@viaZone(weak-atelier-artwork).via.presents.canvas

Home exhibit ── weak-atelier-artwork ──► PixelAtelier
                                             │
                                          presents
                                             ▼
                                       atelier-artwork
                                             │
                                           canvas
                                             ▼
                                      resolved cell
```

The [weak Map resolver](../../src/ZonesOfEarth/AuthorsOfLaw/ActionModel.cpp#L1684) interprets the special source spelling. The first directed role supplies one Zone. The workshop’s own Formation must then supply an unambiguous current member. The final segment names a whole dynamic Property. The Map asks to borrow the source and write the destination. The role’s spelling carries no permission. This mechanism needs neither a canvas stored on the Relation nor an inherited Relation kind. It also does not make arbitrary Property paths into graph queries. See the [two-role restrictions](../plans/RELATION_BOUND_LAW_PARTICIPANTS_SPEC_2026-12-14.md#the-workshop-chooses-the-original).

Three kinds of discovery now coexist.

1. **At first seed**, [screen_offers](../../scripts/garden_room.py) reads explicit declarations on invited Relations. It validates the contract, role, key, member and field tag, then generates controls and Laws. The seven-choice limit belongs to this layout. The mechanism has no ambient search over everyone’s saves.
2. **During a session**, newly created paintings inherit a listing Property. A collection Law finds candidates by book, status, key and page. No new per-painting Law is required.
3. **For generated solids**, the [trial host](../../scripts/garden_room_main.cpp#L234) binds templates to unambiguous generated identifiers for the foreground view. Each solid can then enter or leave rotation. The host already knows which workshop supplies those templates.

This distinction is observable in the prepared v14 manifest. Its `offerProviders` contains DawnStudy and PixelAtelier. ShapeGarden enters through `source`, `predicate` and `templates`. Counting that array would miss one live provider and count one static provider as live.

### Presentation and containment

[Session::open](../../scripts/garden_room_main.cpp#L293) holds designated Zone closures and calls `switchTo` to present the start view. The v15 manifest holds atelier-presentation, PixelAtelier, DawnStudy and TideStudio. The host still uses the foreground Zone for click routing, target lookup and template binding. Active participation, foreground input, availability of a loaded source and Person containment must be recorded separately.

Zach’s [containment and ordering decision](../plans/ZONES_AS_MATHEMATICAL_BOUNDS_PLAN_2026-09-23.md#author-correction-on-containment-and-active-ordering-2026-11-25) makes the distinction precise. A coordinate can be measured in a frame. Which Property represents a Person’s location and which bounds constitute membership are authored or constitutional choices. A view change supplies no proof that a Person crossed such a bound. The room demonstrates cooperation despite the remaining foreground dependency. It does not close the active-Zone ordering project.

## One ordering rule, two executions

Let $E$ be the eligible works for one route, $r(x)$ a stable numeric rank and $c$ its cursor. Choose the lexicographic minimum

$$
    \operatorname*{arg\,min}_{x\in E}
    \left(\mathbf{1}[r(x) \le c],\ r(x)\right).
$$

A rank above the cursor wins over any rank at or below it. Within either group the lowest rank wins. With ranks 2, 4, 6 and cursor 4, the answer is 6. With cursor 6 the answer is 2. Remove 4 and the cycle becomes 6, 2, 6.

**Why order independence holds.** After one successful comparison the accumulator contains the best candidate seen so far. At each subsequent step retaining it or replacing it with a smaller pair preserves that invariant. With fixed eligibility, unique ranks, stable reads and admitted writes the final result is independent of visitation order. Equal ranks leave identity unresolved by this proof. A policy change during traversal, denied improvement or concurrent mutation also falls outside it. The test covers all 24 permutations of four ranks at 12 cursor positions. These are 288 predicate cases, not 288 desktop runs.

| Input to [rotation_candidate](../../scripts/garden_room.py#L35) | Painting | Sculpture |
|---|---|---|
| Eligible members | Originals of the selected book with a nonempty key and listing | Generated works of the correct edition with a field, matching identifier, listing and validated serial |
| Rank | Page | Plain `offerOrder` checked against `gallery.serial` |
| Cursor | Last confirmed live page | Existing exhibit serial copied into the search origin |
| How the search runs | An event triggers an Everyone sweep when the painting frame is empty | **Next solid** triggers candidate Laws bound by the host |
| Improvement | Group page and key into a candidate for later borrowing | Stage best rank, then group the winner’s identity and visual fields |
| Empty result | No candidate for **Hang next** | Preserve the current exhibit, including an empty plinth |

**Through v16.** Painting discovery stages a proposal. The actual click rechecks listing before a new borrow. Once confirmed, the pin can restore by its own key. The sculpture sweep writes each improvement into selection state. A later Law projects the visual fields. A group protects one improvement. It supplies no general guarantee of one publication for the entire sweep. Another observer could distinguish these algorithms by observing intermediate changes. Test this before attaching expensive or irreversible effects to candidate changes.

## Who may keep looking?

The user-facing verbs correspond to different decisions.

| Change | Trial effect | Remaining authority question |
|---|---|---|
| List | Make the original eligible on a particular route | Who may learn that it exists? |
| Choose | Identify a candidate and its source | Are the source, key and conditions still current? |
| Hang | Attempt a borrow or a projection and confirm the requested outcome | Which source and destination operations are permitted for this act? |
| Unlist | Suppress subsequent selections through that listing | Does an earlier recipient retain a live view, a frozen edition or nothing? |
| Take down | Release or clear this Home’s presentation | What about other displays and retained history? |
| Reopen | Reconstruct from durable intent and attempt the applicable access again | Which current evidence is required for restoration? |

Zach’s [jurisdiction correction](../plans/AUTHORED_ACTIVE_ZONE_ORDERING_AND_CONTAINMENT_IMPLEMENTATION_PLAN_2026-11-25.md#author-correction-the-authored-shape-of-jurisdiction-precedes-conflict--2026-12-03) comes first. Identify the governed act or state occurrence, path, configuration, conditions and exclusivity. A denial through Court and an allowance through Copper may be intentional. In the room, an unlisted A can remain reachable through an independently authored **Hang A** route. It would defeat an intended *all-routes* prohibition if that wider scope applied. Missing scope leaves the interpretation open. The availability of an alternate route cannot settle the question.

### A discriminating experiment

Claude Opus 5.6’s [The Easel Said “No Offer”](../../agent%20intercom/Claude%27s%20Monastery/The_Easel_Said_No_Offer.md) identified a flaw in the original evidence. An unchanged picture across withdrawal fits both a retained print and a continuing window. The decisive experiment changes the original **after** withdrawal.

| Hypothesis | Immediately after unlisting | After reopening and adding a stroke |
|---|---|---|
| Live pin | Earlier image visible | New stroke visible |
| Frozen edition | Earlier image visible | Earlier image unchanged |
| Release | Display cleared | No display through that pin |

The [listings walkthrough](../../scratch/probes/garden_room_walk.hpp#L433) observes the first outcome, including equality with the original’s cell and the new mathematical color. The easel reports “Home follows this painting” from authored intent and selection. It cannot certify that a particular human is looking. Whether to let a painter choose among all three outcomes remains open. Authorship, permission to observe a Property and consent to actuate a Person’s body remain separate.

## Where a successful action can still fail

**Selection.** In the earlier denial experiment, blocking B’s third undo slot while switching from A let the remaining transfers proceed. The picture could look correct while undo targeted the wrong original. In the inspected v14 seed, `atelier-choose-A` groups 22 transfers. Nineteen shared slots cover canvas, revision, eight undo/redo steps, their eight availability flags and listing state. The other three copy key, page and caption.

[compileTogether](../../src/ZonesOfEarth/AuthorsOfLaw/ActionModel.cpp#L686) resolves supported whole slots, checks access, validates overlap and types, stages conversions and checks the access policy revision. In the single-threaded tick it commits before notifying observers. The grouped path now admits weak observation from inline and shared slots. It still excludes borrowing through a weak source and the special Relation source syntax. It covers synchronous admission failures for supported transfers. The v17 group includes the four display fields. Creation, event cascades and disk checkpoints remain separate.

**Confirmation.** [afterWrite](../../src/ZonesOfEarth/AuthorsOfLaw/ActionModel.cpp#L1016) lets a guarded continuation depend on an actual write. The [host receipt](../../scripts/garden_room_main.cpp#L384) correlates the click’s arrival, issuing Law, request occurrence, confirming Law and actor. For a source-side receipt it also checks a unique selected actor and the resulting cell. Schema 4 compares the candidate occurrence with the accepted marker. A repeated event name, an unrelated successful writer, a matching final value or a Law reaching its action would each be weaker evidence.

**Durability.** A workshop save, navigation and Home save happen in stages. A successful first save can coexist with a failed second save. Preserve retry information and check which request survived reopening. The [rename experiments](../plans/RELATION_BOUND_LAW_PARTICIPANTS_SPEC_2026-12-14.md#which-request-crossed-the-rename) distinguish interruptions around publication. They establish neither a transaction across all roots nor recovery of every outstanding intent. The sculpture route has no equivalent per-borrow painting receipt.

**Regression to keep.** Denying the second sculpture’s serial write produced an access-denied trace, preserved the first sculpture’s identifier, serial and four displayed Properties, and left the painting pinned. Retrying after removal of the denial selected the second sculpture. The v17 witness below exercises each visual component before the new selection can publish.

## What history costs

Zach’s request for many paintings exposed two distinct costs. A blank history slot could consume the same representation as a populated painting. Later, even saved history that nobody viewed could require constructing a mathematical expression tree at load.

- **v10** allocated a compact placeholder for an unused step.
- **v10.1** retained populated history as tagged field JSON. In the [bounded decoder experiment](../plans/EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md#on-demand-history-decoding), the median for 1,000 cumulative records fell from 14.496 s to 3.005 s. The process decoded ten at a time from pre-parsed JSON. That experiment says nothing directly about 1,000 concurrently resident originals or interactive latency. Escaped strings increased the ten-painting Zone file by 187,620 bytes.
- **v10.2 onward** stores compressed payloads separately. A populated slot holds the 73 ASCII bytes of `field-z1:` and a lowercase SHA-256 digest, before serialization overhead. The four-byte length and zlib stream live under `data/field-archive`. The [storage driver](../../src/Singularity/Storage/SaveSystem.cpp#L693) limits decoded fields to 16 MiB, publishes without overwriting an existing name and verifies the bytes before handing back the reference. Identical content can share a file. The digest checks content. It grants no access and conceals no plaintext from someone with file access.

### A fresh comparison of saved artifacts

Re-read the final `history/data` fixtures on 22 December. Each contained ten originals, including seven births beyond A, B and C. Grouped by page, the current canvases and decoded undo/redo fields compared equal across all three fixtures. The decoder also checked availability flags against occupied slots. Page alignment supports this controlled comparison only. Page numbers do not establish identity across unrelated books.

| Edition | PixelAtelier zone.ecform bytes | All archive files | Archive bytes | Combined bytes |
|---|---:|---:|---:|---:|
| v10.1 | 5,712,664 | 0 | 0 | 5,712,664 |
| v10.2 | 4,050,664 | 6 | 16,703 | 4,067,367 |
| v14 | 4,064,545 | 6 | 16,703 | 4,081,248 |

The v10.2 reduction was **28.8%** relative to v10.1 for these files. In both archived fixtures, the ten originals’ 80 history slots contained two populated references to **one** distinct payload. The five other files totaled 13,936 bytes. These counts exclude the easel from the reference census and include every payload in the byte total. They establish neither that the five are unreachable from all roots nor that they can be discarded. A prior checkpoint may still depend on them.

**Operational consequence.** Preserve the whole room data directory. The launcher copies existing data to a `before-…` directory when reopening the playable trial. A measure of one Zone and its archive omits those backups, other identity files, active fields and resident memory. Safe reclamation requires enumerating protected roots and a policy for how long to retain them. A future test should restore the oldest retained checkpoint after a proposed collection pass.

### Where work grows

These are source-derived bounds on particular operations. No whole-frame speed claim follows.

| Operation | Work that scales | Failure a benchmark should expose |
|---|---|---|
| Painting discovery | One request visits eligible subjects of the Everyone sweep. The winner needs constant selection state. | A large unrelated active population may dominate even with few listings. |
| Sculpture template binding | The host counts identifiers in an ordered map, tracks valid works and instantiates templates for new work in the view. The v14 manifest has four Home and eight Shape Garden templates. | Repeated view changes can pay instantiation cost again. Measure created Laws, registrations and return latency separately. |
| Confirmation | The source actor check scans the named provider’s owned objects before dispatch and again before confirmation. | Duplicate or missing keys must still refuse if an index replaces the scans. |
| Group admission | For $m$ transfers the current overlap check compares up to $m(m-1)/2$ pairs. At 22 transfers the bound is 231, before path, policy and payload costs. | A faster check must preserve alias and overlapping-destination refusals. |
| History | Hashing, compression, synchronization and readback cost depend on field bytes and storage behavior. Undo and Redo pay for fetch, decompression and decoding. | Measure first paint, repeated paint, cold restore, high-entropy work and retained disk growth separately. |

The high-value next measurement is the same input sequence at increasing collection sizes, with unrelated Zones alternately held and released. Record cold and warm click-to-visible latency, peak resident memory, disk bytes including backups, template counts and work visited. Keep exact cell, image and denied-operation checks enabled in a separate correctness run. This follows [the active-Zone performance plan](../plans/ACTIVE_ZONE_ORDERING_AND_CONTAINMENT_PERFORMANCE_ADDENDUM_2026-11-30.md).

## Which parts still need C++?

Zach allows temporary device drivers where authored operations cannot yet express the needed machine guarantee. Each exception needs a replacement test. The same discipline applies to hardcoded choices in First Mover tools.

| Boundary today | What is authored | Replacement criterion |
|---|---|---|
| [Map resolution and grouped execution](../../src/ZonesOfEarth/AuthorsOfLaw/ActionModel.cpp) | Roles, field, mode, group and continuation | Keep the minimal execution primitive. Demonstrate equivalent participant ambiguity, access, alias and failure behavior before broadening its grammar. |
| [Field archive](../../src/Singularity/Storage/FieldArchive.hpp) | Which field to save or restore and when | General storage operations can publish immutable bytes, validate retrieval and participate in admission. Retain missing, damaged, wrong-key, duplicate and symlink tests. |
| [Trial host](../../scripts/garden_room_main.cpp) | Routes, destination, save order, receipt fields, templates and held Zone names | Laws can express the lifetime of participants, unique actor evidence, committed cell and durable outcome. Preserve replay, denial, interruption and recovery witnesses. |
| [Python First Mover](../../scripts/garden_room.py) | Generated Relations, controls, predicates, templates and policies | A provider declaration can replace a workshop-specific generator branch without granting authority by registration. |

Generating Law data reduces engine specialization. A human still needs to understand the current authoring script to add many kinds of provider. That remaining dependency is the practical test of generality.

## Evidence and reproduction

**Evidence levels.** On 22 December the v14 report pass reran the original four Python offer tests, inspected the prepared manifest and Laws, rechecked the three native save sets with `verify_history` and `verify_collection`, and compared decoded page contents. It reviewed prior native logs and walkthrough assertions. It did not launch a new GPU session. Native observations below come from the implementation runs. The [Person verification list](../Agenda/Tasks/For%20Zach/Person%20Verification%20List.md) tracks interaction and judgment still reserved for Zach.

| Witness | Observation | Limit |
|---|---|---|
| [Ordering and seed checks](../../tests/zones/garden_room_offers_test.py) | Ten tests passed through v18, including launch selection, permutation checks, malformed offers and separation of ranking from grouped projection. | The Python predicate evaluator is a separate implementation of a small condition subset. |
| [Continuity v19](../../scripts/garden_room.py#L1514) | Imported history, painting identity, pinned C, Ink texture and the selected sculpture survived two launches. | The desktop fixture assumes the recorded December 22 source. Playable rooms have no fixed page count. |
| [Orientation v18 walkthrough](../../scratch/probes/garden_room_walk.hpp#L338) | A tilted box and a sphere. Denied serial plus ten visual access cases preserved the sphere. The failed request image survived reopening byte for byte, retry cleared the notice and the box reopened. Each axis matched the workshop and the 15°/25° preset within 1e-5 in normalized vector distance. | All ten standard Home image pairs matched byte for byte in addition to the failure/reopen pair. The strict preset comparison ran on a disposable seed. A separate populated copy exercised the notice, direction match and retry with the imported art. These checks concern static generated solids. |
| [Projections v17 walkthrough](../../scripts/garden_room.py#L1612) | Four launches each on a fresh seed and a copy with imported artwork. After refusal the Home image matched byte for byte on restart. Retry selected the second work, which reopened before withdrawal. | The denial matrix targets Next solid. The direct route shares the group and has a successful traversal. It has no separate denial matrix. |
| [Tide v15 walkthrough](../../scripts/garden_room.py#L1604) | The full run matched ten Home view pairs. A focused follow-up denied the tide borrow and changed the field after unlisting across three processes. | This tests live continuation for one invited field. No new GPU backend or universal permission claim. |
| [Full v14 walkthrough](../../scripts/garden_room.py#L1612) | Ten pairs of Home views matched byte for byte. The run included history faults, restart, pinning, listing, navigation and checkpoint interruptions. | It does not run every older trial branch. In particular, the listings branch replaces the v12-only live branch. |
| [Focused provider check](../../scratch/probes/garden_room_walk.hpp#L329) | The later three-process denial check passed on blank and populated copies. Both logs contain the denied serial write. | The two workshops use separate routes. No cross-provider transaction was attempted. |
| [Withdrawal and subsequent edit](../../scratch/probes/garden_room_walk.hpp#L433) | The original and wall shared the cell after restart. The later painted square appeared at Home. | This is evidence of behavior. The Person still decides which behavior is appropriate. |

From a configured main checkout on macOS, follow the [build guide](../BUILD_AND_ENVIRONMENT.md). These commands use disposable verification roots. The native ones require a desktop session. Use the directories printed by each run, never an inhabited data home, for fault injection.

```sh
python3 -B tests/zones/garden_room_offers_test.py
python3 -B scripts/garden_room.py --providers --verify
python3 -B scripts/garden_room.py --orientation --verify
python3 -B scripts/garden_room.py --projections --verify
python3 -B scripts/garden_room.py --catalogs --verify
python3 -B scripts/garden_room.py --scoped --verify
```

For the historical storage comparison, keep separate outputs of `--deferred --verify`, `--archive --verify` and `--providers --verify`. The current checkout can generate comparable fixtures, though exact bytes can change with later writers. The following read-only check accepts those three printed directories in that order. It assumes trusted local test fixtures.

```python
import json
from pathlib import Path
import sys
import zlib

sys.path.insert(0, "scripts")
import garden_room as room

baseline = None
assert len(sys.argv) == 4
for index, directory in enumerate(sys.argv[1:]):
    root = Path(directory) / "history/data"
    zone = root / "zones/PixelAtelier/zone.ecform"
    archive = root / "field-archive"
    room.verify_history(root, True, index > 0)
    room.verify_collection(root, {}, 7)
    pages, references = {}, []
    for obj in room.sw.migration_root(zone)["world"]["objects"]:
        props = obj.get("authoredProperties", {})
        if props.get("isPainting") != room.value(True):
            continue
        fields = []
        for side in ("undo", "redo"):
            for suffix in ("", "2", "3", "4"):
                raw = props[side + suffix]["v"]
                if raw.startswith("field-z1:"):
                    digest = raw[9:]
                    references.append(digest)
                    raw = zlib.decompress((archive / digest).read_bytes()[4:])
                fields.append(json.loads(raw) if raw else None)
        page = props["page"]["v"]
        assert page not in pages
        pages[page] = (props["canvas"], fields)
    assert len(pages) == 10
    if baseline is None:
        baseline = pages
    assert pages == baseline
    files = {p.name: p.stat().st_size for p in archive.glob("*") if p.is_file()}
    print(zone.stat().st_size, len(files), sum(files.values()),
          len(references), len(set(references)),
          sum(size for key, size in files.items() if key not in references))
```

The six outputs are Zone bytes, file count, archive bytes, occupied original slots, distinct referenced payloads and bytes outside that reference set. Exact identity and author edges within a run need the native collection checks as well.

## The third workshop test

**v15 result, partial.** The [provider declaration](../../scripts/garden_tide_studio.py) supplies a different field name and an overlapping key. The two generated weak Maps resolve as follows.

```text
Pixel Atelier   @viaZone(offer-A).via.presents-A.canvas
Tide Studio     @viaZone(offer-zone-10-TideStudio-A).via.presents-A.sea
```

The local role is identical. Each source Zone owns the meaning of that role. The v2 token length-prefixes the Zone name to distinguish provider and key even when either contains hyphens. Legacy tokens stay unchanged. A collision with an existing compiled token refuses. Renaming a provider would still need explicit continuity handling.

The screen-vector-v2 declaration provides field, caption, key, Boolean availability Property, workshop label, return control and continuation. Only live continuation is supported. A field that lives in time needs [v3](#a-third-provider-whose-work-lives-in-time). The First Mover still invites the workshop explicitly. The Python compiler gained a contract branch, while the C++ host and engine gained no Tide dispatch. Current layout permits three workshop doors and seven named choices, with one scoped offer per workshop. A provider supplies a vector field in the shared frame. This establishes reuse across differently named fields and controls within one medium. It does not demonstrate arbitrary presentation types or discovery of new Zones after launch.

Availability gates the choice and acquisition request. A retained pin can attempt a fresh borrow without relisting. The [native test](../../scratch/probes/garden_room_walk.hpp#L297) denied the Tide borrow while Pixel Atelier A remained selectable, then hung Tide, unlisted it and changed the sea. Home changed and the new image matched byte for byte on reopen. After removal, the unlisted route stayed unavailable. Relisting restored it. The six Python tests include provider reordering, token collisions and unsupported declarations. These observations do not prove revocation or atomicity if eligibility changes during dispatch.

**Experiment proposed at v15.** Introduce a provider with different local names, an overlapping key and an alternate representation. Let it declare the source Relation, eligibility, scoped identity, ranking, presentation operation and lifetime of its offer. Home supplies compatible display capabilities and an authored ordering preference. Keep the artist’s choice about continuing observation separate from the representation format.

1. Use two workshops with the same local key. Reorder enumeration and change focus without changing the intended participants. A valid scoped choice should survive. A genuinely ambiguous choice should refuse.
2. Withdraw after discovery but before acquisition. Then withdraw after acceptance, change the original and restart. Record the behavior for each authored continuation policy.
3. Deny a component after candidate selection. Observe intermediate publications and verify whether Home can expose a mixed work or an incorrect success marker.
4. Add the third provider without editing Home’s dispatch or teaching the engine a domain noun. A new modality may still require a disclosed hardware channel. Record exactly what changed.

Living Instrument is a useful first pressure test because color can inform a musical gesture without transferring permission to sound. A chess study is a second test because a published position, annotations and authority to advance a game have distinct lifetimes. See the [expansion plan](../plans/EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md#expand-the-connected-set). Neither integration is established by v14.

## Declaring collections

The decisive question for v16 was whether Home could choose a second workshop’s next work without a second selection algorithm. The [seed reader](../../scripts/garden_room.py#L858) follows a directed `offers-collection` Relation from an invited Zone to its local selector. The [compiler](../../scripts/garden_room.py#L909) substitutes the declared Property names into selection, acquisition, confirmation and restoration Laws.

| Role | Pixel Atelier | Tide Studio |
|---|---|---|
| Selector | `atelier-artwork` | `tide-almanac` |
| Scope and membership | `book`, `isPainting` | `series`, `isStudy` |
| Availability | `listedAtHome` | `published` |
| Local key and rank | `paintingKey`, `page` | `plate`, `sequence` |
| Live field | `canvas` | `horizon` |
| Home action | Hang next | Next tide |

Each workshop has its own cursor. The wall stores one local key together with a pin mode that identifies the route. Pixel retains its earlier spelling. Tide uses a Zone suffix. Dusk (A, 20) precedes Frost (B, 10) in the file. Frost wins the first selection. After displaying painting A, the next tide is Dusk. The older Hang tide control still selects the separate Ebb/Flow work.

**Failure witness.** The [three-launch walkthrough](../../scratch/probes/garden_room_walk.hpp#L238) checks actual Property cell identity. On a populated copy it denied the Tide pin Law a weak borrow of Dusk’s horizon. The wall cell, Home file modification time and both cursors (10 and 1) stayed unchanged. Painting A could still hang. After removing the denial, Dusk could hang. Unlisting it left the accepted pin able to borrow again on restart. Taking it down made the next selection skip it. A file timestamp alone cannot establish crash safety.

**Boundary.** Each invited Zone can declare one `ascending-live-vector-v1` collection. The seed checks distinct scopes, typed selector slots, positive finite unique ranks, unique local keys, Boolean listing and a vector field. The provider authors the ranks. The compiler fixes the ordering algorithm, selector slots, single-field operation and continuation behavior. Invitation and control placement remain in Python. Runtime additions to known collections can participate. Arbitrary new providers and duplicate ranks introduced after seeding need further work. With P independent sweeps over S subjects an empty wall can require O(P × S) visits. No timing gain was measured.

**Proposed at v16.** Shape Garden currently projects four fields through its own templates. Deny one field after selecting a work and observe every publication, the cursor and the saved pin. Require either the complete previous projection or the complete new one before sharing this mechanism with more Zones.

## Grouped sculpture projection

**What changed.** Previously each better candidate could replace the selection. A separate standing Law then copied four Properties independently. In [the v17 seed](../../scripts/garden_room.py#L221), intermediate ranks go only to a working accumulator. An event asks the matching work to recheck the listing, identity, edition, serial and display Relation. The accepted cursor is still the exhibit serial. In a valid unique-rank collection the winning Law alone can publish.

| Operation | Inside the group | Outside |
|---|---|---|
| Next solid or direct exhibit | Original identifier, serial, listed flag, field expression, extent, rotation and color | Working search rank, navigation, subsequent position, labels and checkpoint |
| Standing refresh | The four native visual copies | Existing selection, removal, reset on entering Home |

**Why C++ was needed.** The four native Properties execute setters. An expression can fail to parse. Extent requires a field. Color paints through the Object’s own material. The [adapter](../../src/ZonesOfEarth/AuthorsOfLaw/ActionModel.cpp#L686) restricts native transfers to matching whole Properties on exact Objects without cell aliases, codecs or sharing. It stages values, checks TransferPolicy and the policy revision, validates expressions and finite vectors, and checks extent prerequisites before committing on the Law thread. Group notifications follow the writes. Adding an arbitrary setter on the strength of its name would invalidate that argument. A future registration contract should expose preparation, affected storage and a guaranteed commit operation.

**Evidence.** The [ActionModel witness](../../tests/law/action_model_test.cpp#L159) denies each read and write of a ticket and four native Properties. It counts notifications only during application because policy changes invalidate reads themselves. A denied group produces zero destination notifications. On success all five notifications observe the complete group. An extent before an expression on an empty object refuses. The [desktop witness](../../scratch/probes/garden_room_walk.hpp#L369) alternates denials of the second candidate’s source reads and destination writes. A condition can refuse before a Map runs. It checks the old serial, identifier, listing, label, fields and painting pin after each attempt.

**Failure found by the full walkthrough.** Rotation through Next solid passed while direct exhibition failed. The latter tried to copy `gallery.serial` directly. Its dotted dynamic key lies outside the plain-slot grammar. The corrected direct Law reuses the already checked `room-show.serial` and still verifies it against the original’s birth serial before publication. The [seed test](../../tests/zones/garden_room_offers_test.py) checks that binding. The direct paint-and-exhibit traversal then passed. A full rerun on fresh data with the same compiled walkthrough matched all ten standard Home image pairs byte for byte, in addition to the refusal/reopen pair. The focused CTest and all eight Python tests passed. This fix leaves the accepted path grammar unchanged.

**What the desktop test can distinguish.** The two listed works have different identifiers, serials and colors. Both are spheres. The independent ActionModel test uses a different expression, nonuniform extent, multi-axis rotation and color so equal-looking inputs cannot conceal partial publication. Both tests check metadata. Only the ActionModel test observes the first Property notification.

**Orientation caveat.** The nonzero multi-axis experiment exposed the [known Euler round-trip difference](../../tests/singularity/no_black_box_test.cpp#L121). The setter composes XYZ, then the getter decomposes the resulting basis through a quaternion. The test requires the exact requested target angles and exact agreement with an ordinary write’s matrix and readback. It does not prove that a tilted original and its copy face the same direction. A standing equality check can keep requesting refresh when rotation reads back differently. Test a tilted box on both sides before claiming visual equivalence.

**Limits.** The group protects admission. It cannot undo an unexpected exception in a setter or a process interruption. It does not authorize continuation, guarantee labels can be written, or make the disk save transactional. A refusal may still checkpoint the previous selection. The ranking scratch state assumes available search inputs and unique ranks. Test loss of search access separately. The following pass addresses orientation and unsuccessful selection feedback.

## Orientation and exhibition feedback

**A mistaken success.** The first denial experiment left the sphere on display but cleared the warning. Inspection showed that the rank accumulator had chosen the sphere again. Reading the box’s expression during ranking had eliminated the intended candidate. The v18 ranking Law uses edition, generation, listing, key and ordinal metadata. Acquisition checks the actual subject and visual Properties. A refused shape read can now leave a chosen candidate unconfirmed without publishing a substitute. A denied metadata read can still change the pool of candidates.

**Two different rotation errors.** V17 passed Euler values between conventions. The [v18 adapter](../../src/ZonesOfEarth/AuthorsOfLaw/ActionModel.cpp#L817) composes the displayed orientation directly from the source basis using [affineSelectTRS](../../src/Singularity/OntoMath/Affine.cpp#L151). The first box then matched its source yet had drifted away from the preset. Its source controller was chasing the original requested angles after decomposing them differently. The birth Law now copies the actual rotation reading to the controller target once. Subsequent authored motion is still possible. This trial does not globally change angle conventions or correct existing saves.

**What the operation admits.** Read source rotation and transform, read the destination transform, and write destination rotation and transform under the same policy revision. Reject a repeated rotation writer, shear, reflection or a collapsed basis. The destination transform setter also synchronizes its usual internal rotation state. The checks reject pairwise normalized column dot products above 1e-5 in magnitude. Smaller deviations are accepted as numerical noise. The [ActionModel test](../../tests/law/action_model_test.cpp#L234), compiled with assertions against the WebGPU build objects, exercises five denied accesses, unequal nonuniform scales, distinct translations, rejected bases and first-notification consistency. The extra matrix work is constant per candidate admitted for projection. No frame-time gain was measured.

**What a Person sees.** A selection attempt sets the notice’s `unconfirmed` Property. The [success continuation](../../scripts/garden_room.py#L171) clears it after acquisition. Refreshing the previous selection cannot clear it. Removing an exhibit explicitly dismisses it. An empty collection and a blocked acquisition can both produce “Could not exhibit solid”. This tells a Person the operation did not confirm. It cannot identify a policy cause. The notice itself remains subject to access and persistence.

**Continuity.** This edition starts from the earlier v5 import. The prepared artwork matched v17’s pre-launch backup. The current v17 A and C canvas records and Ink texture differed at inspection. Data equality is a separate question from visible change. No cross-edition merge was attempted. A future import should show a Person source, destination, changes and conflicts before modifying an existing collection.

## Continuing a saved room

**Why the source matters.** V18 starts with the earlier v5 artwork. An initial check of A, B, C and Ink alone missed two paintings created at runtime. The v17 save contains five paintings, ten generated sculptures and 179 archive files. The archive count includes earlier snapshots and does not indicate undo depth. The selected page is 5, with revision 83. Page 4 has revision 126. The white grid at Home is the saved pin to C. The purple ring is `object-10`.

**What generalizes.** The [copy procedure](../../scripts/garden_continuity.py) acquires a shared lock on the previous edition, inventories regular files, stages a private copy beside the destination, checks source and destination bytes, verifies the referenced history and publishes with one directory rename under the destination lock. Resume skips the transfer. This preserves existing authorship, cell bindings, archive references and work identifiers. With B bytes in F files the copy and inventory need O(B + F) work for ordinary files, O(F) digest entries, memory for the largest processed document and disk for a full copy plus temporary references. No power-loss durability or concurrent synchronization guarantee follows from the rename.

**What remains specific.** Two temporary declaration seeds describe the expected old and new Laws. They never replace the source saves. The adapter reuses the source gallery edition, checks the relevant v17 declarations, and patches the four action models, Home templates and notice records described in the [plan](../plans/EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md#continuing-a-saved-room). Local changes in the checked declarations refuse the operation. The launcher uses the played v17 branch and does not incorporate separate v18 edits. A future general tool needs a source chooser and a review of divergent identities, permissions and edits.

**Reproduction.** Run `python3 -B tests/zones/garden_room_continuity_test.py` for ten disposable checks including a busy source, local Law changes, symlinks, concurrent changes, late validation failure and destination reuse. With the recorded v17 layout closed, `python3 -B scripts/garden_room.py --continuity --verify` runs the [native test](../../scratch/probes/garden_room_walk.hpp#L1161) on a new disposable copy. It verifies the cell shared with C, all ten generated works by count, the selected identifier and the easel bindings. Undo changed the page 5 image. Redo and later reopening restored it byte for byte. Page 6 was created solely on the test copy and survived reopening. The Home images matched and the Ink texture and generated painting identities survived each save. The playable v19 copy remains at five pages.

## Checked sculpture search

With 6 displayed, suppose 7 is next but Home cannot read its rank. Choosing 2 would look exactly like a legitimate wrap. Zach’s jurisdiction distinction leaves the intended collection up to its author. In this trial I chose to preserve the exhibit whenever the complete rotation cannot be established. TransferPolicy still decides each access. The notice communicates failure without naming a withheld work.

**How it works.** A [grouped reset](../../scripts/garden_room.py#L196) records the cursor, empties the provisional rank and reserves one count for a winner. Only a successful reset starts ranking. Each [accounting Law](../../scripts/garden_room.py#L231) for this edition then contributes one if its generated work is explicitly unlisted or is a valid listing [strictly later](../../scripts/garden_room.py#L46) than the provisional winner. Compare ranks above the cursor first, then wrapped ranks, ascending within each group. A failed comparison supplies no positive evidence. A tie at the winning rank leaves two works unable to contribute. Only one count was reserved. The total falls short. Acquisition still needs a valid winner, agreement with the forge count and the existing grouped transfer.

**Limits.** The added scan costs O(N) Law evaluations per search with N generated works. This assumes an accurate forge count, one accounting Law firing at most once per work and stable membership and metadata throughout dispatch. A duplicate contribution could hide an omission. Test changes during dispatch and prove distinct participation before generalizing. Notice visibility depends on writable feedback. No new production C++ or timing claim.

**Evidence.** The [three-process walkthrough](../../scratch/probes/garden_room_walk.hpp#L1107) kept 6 through eight read denials, three scratch write denials and a tied winner. With access restored it selected 7 then 2. The refusal and wrapped captures each matched byte for byte after reopening. The prepared copy retained five paintings and ten sculptures. Of 630 files, 627 matched v19 byte for byte. Only the manifest, SwatchHouse and search Law changed. This leaves the human check open.

Run `python3 -B tests/zones/garden_room_offers_test.py` and `python3 -B tests/zones/garden_room_continuity_test.py` for the 21 isolated tests. With the December 22 v19 fixture closed, run `python3 -B scripts/garden_room.py --checked --verify` on a macOS desktop. The walkthrough expects that specific initial rotation. Play resumes the independent v20 copy.

## Distinct sculpture contributions

**Counterexample.** The [walkthrough](../../scratch/probes/garden_room_walk.hpp#L1080) disconnected the accounting Law for object-6 and gave object-5 a second Law with a different identifier. The launcher already rejects identical Law identifiers. Both distinct Laws could still describe the same work. In v20 the total reached 10 and Home advanced to 7. In v21 it reached 9 and Home kept 6. Restoring the missing Law while leaving the duplicate active produced exactly 10 and selected 7. Object identifiers here differ from sculpture serials.

**Mechanism.** The [templates](../../scripts/garden_room.py#L235) substitute the source identifier into one Home Property name. During ranking the reset Law initializes it to −1. During accounting a qualifying exclusion must read −1 and successfully copy the unit value into that slot before incrementing the total. A second sequential invocation sees 1. The winner still uses the single reserved count. A failed increment after claiming a slot can cause a conservative refusal. The next click resets the marks.

**Boundaries.** This handles cooperating Laws in ordered dispatch with unique source identifiers, stable membership and a reliable forge count. A reset interleaved with accounting, arbitrary writes to the total, or a replacement under the same identifier could invalidate the argument. The check and write are separate. The [AddProperty initializer](../../src/ZonesOfEarth/AuthorsOfLaw/ActionModel.cpp#L2237) writes dynamic state directly. The new denial tests cover the mark read and grouped claim, without establishing policy coverage for initialization. Reserve the counting prefix for this trial. [Continuation](../../scripts/garden_continuity.py#L205) refuses pre-existing names in that prefix. One extra Law per work and one saved scalar per encountered identifier add linear space. Removed identifiers have no reclamation mechanism yet.

**Evidence.** The 13 denials, tied rank, retry and wrap passed on the disposable desktop run. Refusal and wrapped captures matched their reopened versions byte for byte. Use `--checked --verify` and `--distinct --verify` with `python3 -B scripts/garden_room.py` and the December 22 source rooms for the control and treatment. Only the manifest changed on preparation, leaving 629 of 630 files byte-identical. No new production C++ or general authority guarantee. Human verification remains open.

## Rechecking exclusions

Home starts with sculpture 6. With 7 unlisted, 2 is the provisional winner after wrapping. If 7 comes back, Home needs fresh evidence about 7 even though the selected candidate 2 has remained eligible throughout.

| Change in the [disposable walkthrough](../../scratch/probes/garden_room_walk.hpp#L1001) | v21 | v22 |
|---|---|---|
| Withdraw 7 during accounting while it is the provisional winner | Kept 6 | Kept 6 |
| Restore 7 just after Home counts it as excluded | Displayed 2 | Kept 6 with 9 of 10 accounted for on the second pass. Retry selected 7. |
| Restore 7 immediately after its final recheck | No second check | [Stale wrap to 2 reproduced](../../scratch/probes/garden_room_walk.hpp#L1022) |

**Mechanism.** The [reset](../../scripts/garden_room.py#L196) reserves one unit for the provisional winner in each total. The [new Law template](../../scripts/garden_room.py#L260) evaluates the exclusion again. Only a work whose first mark is 1 and whose exclusion still holds may consume the mark by copying 0 into it. Successful consumption permits one increment. Both totals must equal the forge count before the candidate can acquire the exhibit. This adds one linear pass over the works and two Home scalars. No production C++ changed. Timing remains unmeasured.

**Limit.** The late-change test deliberately records a known failure of freshness. Passing the walkthrough means the boundary was reproduced. The test changes a listing synchronously from a Law callback. It establishes an ordering the engine permits, without establishing how often it happens during ordinary use. A third scan would leave the same question open. A future commit-time guard must cover all writers relevant to the authored selection and refuse to publish obsolete evidence. Existing assumptions about trustworthy counters, mark initialization and serialization of contributions remain.

**Evidence.** The December 22 run covered 16 permission denials, a tied rank, duplicate participation, retry and restart. The refusal and wrapped images each matched their reopened captures byte for byte. The independent v22 copy preserved 627 of 630 files byte for byte. Only the manifest, search Law and SwatchHouse changed. For the recorded December 22 source fixtures, run `python3 -B scripts/garden_room.py --distinct --verify` and `python3 -B scripts/garden_room.py --recheck --verify` with the corresponding source rooms closed. The two Python suites passed 11 and 9 tests. Human acceptance is pending.

## Atomic listing publication

Zach asked to close the interval between deciding that a selection is valid and publishing it. In the [desktop witness](../../scratch/probes/garden_room_walk.hpp#L1022), Home displays 6, excludes 7 and prepares to wrap to 2. All ten contributions have already been checked. Restoring 7 at this point made v22 accept 2. In v23 Home keeps 6, reports failure and accepts 7 on a clean retry. A second injection restores 7 inside the permission callback for the destination color. It produces the same refusal, even though the candidate condition has passed.

**What the data chooses.** [The manifest patch](../../scripts/garden_continuity.py#L242) opts one route into a named read set. It requires the source count and each bound work’s generation flag, edition and listing flag. It watches offer key, order and serial when read. An unlisted work need not reveal its rank. The previous ordering, single-contribution checks and eligibility Laws remain in place.

**What required C++.** The [launcher](../../scripts/garden_room_main.cpp#L431) pins the source Zone and its owned objects for one synchronous dispatch. It compares membership, identity and order conservatively, so even unrelated membership changes can refuse. [Compare](../../src/ZonesOfEarth/AuthorsOfLaw/ConditionModel.cpp#L392) supplies successful reads of declared paths under the ordinary authority checks. The [read set](../../src/ZonesOfEarth/AuthorsOfLaw/GroupedReadSet.hpp) remembers exact scalar values and rejects contradictory observations. It is transient execution state.

[The grouped write](../../src/ZonesOfEarth/AuthorsOfLaw/ActionModel.cpp#L949) first prepares transfers and checks permissions. It then consumes the matching scope once, verifies the pinned membership and policy revision, and compares the current plain dynamic slots with the evidence. The initial version refused missing required reads, cell-backed or projected slots and stale values. The shared-cell extension below changes cell admission. No additional Law, permission callback or Property notification separates successful validation from the existing synchronous commit. The first notification follows all seven writes. The group contains serial, original, listing flag, field expression, extent, orientation and color. Display text and feedback follow successful acquisition separately.

**Boundary and cost.** This is local atomic publication of the declared listing evidence and grouped copies on the single Law thread. It assumes stable direct path resolution, trusted scope declarations and the existing synchronous setter contract. It neither locks concurrent writers nor rolls back saves. It compares final values, so an unobserved change that fully reverses before validation can pass. Unwatched geometry, arbitrary policy inputs outside the revision, unrelated Properties and later UI updates have no snapshot guarantee. Archive writes and cross-thread use remain outside this operation. For N owned objects and R declared paths the host retains O(N + R) entries plus strings and scalar values. Validation also pays for name and registration lookups. No frame-rate claim.

**December 23 comparison.** On the same WebGPU verification binary, v22 accepted the stale wrap and v23 refused it. The v23 refusal and wrapped captures each matched their reopened versions byte for byte. The [standalone Law test](../../tests/law/action_model_test.cpp#L393) passed, including missing, conflicting and stale evidence, membership changes and repeated consumption. The prepared copy changed only the manifest among 630 files. Both Python suites passed (11 + 10). This evidence covers the disposable walkthrough and prepared launcher. It leaves the human check open.

**Reproduction.** With the recorded source closed, run `python3 -B scripts/garden_room.py --atomic --verify` on the macOS desktop. The walkthrough also exercises the earlier mutation, duplicate participation, 16 denials, tied rank, retry and two restart image comparisons. Run `--recheck --verify` for the v22 control. The Python suites cover 21 cases including rejection of local edits, staged continuity and the exact manifest change. Human acceptance remains pending.

## Shared cell publication

Zach asked what happens when a Law depends on a Property whose sharing relationship changes before publication. Two different cells can say “listed.” If a permission callback replaces one with the other, equality of the displayed answer cannot establish continuity of the source.

**Read evidence.** The [binding snapshot](../../src/ZonesOfEarth/AuthorsOfLaw/GroupedReadSet.hpp) records the slot and generation, ownership mode, liveness and cell revision when the host declares a watched path. It holds no strong cell reference. Authorized Compare reads supply the scalar value. A live Weak observation can qualify, but expiry, a unique lock, a changed mode, a different generation or a changed revision invalidates the evidence. No access is granted by this check.

**Publication.** The [group](../../src/ZonesOfEarth/AuthorsOfLaw/ActionModel.cpp#L949) checks transfer endpoints around permission evaluation and again before publication. A later filter cannot silently redirect a prepared write. A validated group can establish a strong sharing relationship or copy a scalar through an existing Shared destination. Overlapping cell writers and conflicting aliases refuse. Weak writes and Unique participation remain outside this operation. The underlying check uses the existing TransferPolicy. Cell identity is copied before filters and the cell is looked up again after a filtered PropertyPath read. No unguarded fallback is introduced.

**Evidence.** The [desktop witness](../../scratch/probes/garden_room_walk.hpp#L813) gave sculpture 7 a shared listing in disposable data. Reuse of the same slot with a different generation kept 6 displayed. Changing the original value away and back on the replacement cell also kept 6 displayed. An unchanged retry advanced to 7. The remaining Atomic walkthrough passed, including both restart image comparisons. The [standalone test](../../tests/law/action_model_test.cpp#L446) exercises weak expiry, mode change, duplicate destinations, rebinding during permission checking, strong sharing and an in-place write visible through a peer. The action model, PropertyPath precalculation and both TransferPolicy CTest targets passed. Rebuilding the playable launcher left all 630 data files byte-identical.

**Limits.** The added checks are constant per watched binding and transfer endpoint. Existing pairwise overlap checks remain quadratic in group width. A revision change can conservatively refuse even when the value returns to its starting point. Unreported mutations can escape detection. The [binding continuity update](#binding-continuity) covers same-cell round trips through the Singular binding API. This remains synchronous local publication. It provides no rollback of independent callback effects, disk writes or concurrent activity. Only the disposable test intentionally changes the listing’s storage.

Run `python3 -B scripts/garden_room.py --atomic --verify` with the recorded v22 source closed. The [Atomic launcher](../../Older%20Garden%20Rooms/Run%20Garden%20Room%20Atomic.command) uses existing v23 data.

## Relation continuity

**Which connection did the Law use?** Home’s authored candidate condition asks whether `room-form` has a `displays-from` Relation to Shape Garden. Changing a directed edge to an undirected edge can leave that condition true for Home. Yet participation is now different. For this trial I chose a conservative rule. The exact witness must survive the dispatch. This is an engineering choice, open to a different authored rule about interchangeable edges.

**Mechanism.** A successful [Related evaluation](../../src/ZonesOfEarth/AuthorsOfLaw/ConditionModel.cpp#L24) records the Relation through a weak reference, its active Zone, endpoint bindings and names, type and direction. A cached category proof resolves its actual witness during recording. The [grouped read set](../../src/ZonesOfEarth/AuthorsOfLaw/GroupedReadSet.hpp) rechecks the publishing subject’s witnesses after permission callbacks and before the first write. A different subject cannot veto the group through its own unrelated edge. This adds production C++ to the existing operation. The authored condition still selects the route. An edge by itself never grants access.

**Evidence.** The [desktop probe](../../scratch/probes/garden_room_walk.hpp#L776) changes type and direction separately inside the color write permission callback. Both changes leave sculpture 6 and its geometry in place. The restored route admits 7 on retry. Only the disposable fixture mutates the edge. The [Law test](../../tests/law/action_model_test.cpp#L566) covers a different endpoint with the same name, direction and type drift, an inactive Zone, substitution by an equivalent edge and an unrelated subject. The playable room remains on the Atomic edition.

**Limits.** The guard checks successful matches observed during the dispatch, including other evaluations on the same publishing subject. It can conservatively refuse a valid alternative. The positive guard alone cannot prove a negative assertion, the complete history of a temporarily changed edge, authority over a different route or the continuity of arbitrary provider-only edges. It checks endpoint pointers and names under the existing lifetime contract. Active Formation membership lookup scans the graph for the first owning Zone and rechecks its members. With W distinct witnesses and E active edges this can cost O(W × E) plus repeated checks, with O(W) witness records. No timing claim. No new mechanism erases a Relation.

## Absence at publication

**The question.** Home can retain its original display Relation while a second Relation changes whether the exhibit is permitted. For the [disposable test](../../scripts/garden_room.py#L1395), the candidate must have no outgoing `fixture-suspended` Relation to Shape Garden. This is a synthetic route restriction. It makes no claim about Zach’s intended jurisdiction for the playable room.

**Mechanism.** A successful direct negation of a Related leaf records the publishing subject’s query, including the type and the resolved far-end identifier. A wildcard stays a wildcard. A missing event participant cannot silently become one. [Validation](../../src/ZonesOfEarth/AuthorsOfLaw/ConditionModel.cpp#L113) checks original Zone coverage and searches both the live graph and endpoint candidates using the same direction and saved-name rules as the ordinary predicate. The full scan covers retargeting that an index might miss. Membership, policy, positive witnesses, scalar evidence and transfer endpoints still have to pass before publication.

**Results.** The [desktop walkthrough](../../scratch/probes/garden_room_walk.hpp#L746) introduces the blocking edge inside the destination color permission callback. Home keeps sculpture 6 and the same geometry. Another click while the edge exists also refuses. Reclassifying it as inactive lets 7 appear. The [standalone cases](../../tests/law/action_model_test.cpp#L612) include reverse direction, undirected links, unrelated types and destinations, wildcards, a retained identifier, resolved and missing event participants and loss of Zone coverage. Three native test targets and 21 Python tests passed. The launcher rebuild left 630 playable files unchanged.

**Limits.** This covers direct negative Relation leaves recorded for the publishing subject. Outside the graph-only Any case below, an observed branch can conservatively veto an alternative. It does not prove arbitrary negated expressions, absence outside the active graph or an uninterrupted history of absence. It assumes synchronous, stable graph enumeration. With Q distinct questions and E graph edges, the extra full scans cost O(Q × E) for a fixed set of Zones. No permanent index or independent permission system was added.

## Alternative Relation evidence

**Two clicks, identical final Relations.** In the [disposable Home trial](../../scratch/probes/garden_room_walk.hpp#L712), the original candidate condition remains mandatory. An extra authored Any requires either no suspension or a separate allowance. In the first click both Relations appear during the color permission callback. The absence has ceased to hold and the allowance arrived too late. Home keeps 6. In the second click the allowance already exists before the suspension takes effect. The allowance survives and Home displays 7. The allowance is fixture data and never overrides TransferPolicy.

**Mechanism.** The [condition compiler](../../src/ZonesOfEarth/AuthorsOfLaw/ConditionModel.cpp#L558) recognizes nonempty graph-only branches made from Related, direct Not(Related), All and Any. During a guarded dispatch it evaluates every alternative in this subset. The [read set](../../src/ZonesOfEarth/AuthorsOfLaw/GroupedReadSet.hpp) retains a tree of successful evidence for each subject. At publication each Any needs one complete surviving child. Obligations outside the Any still apply. For `(A and B) or (C and D)`, B and C alone cannot justify publication. Each original edge still has to meet its identity and direction checks. Initial and final observations do not establish an uninterrupted history between them.

**Limits and cost.** This requires production C++ because the old short-circuit evaluation could omit a valid backup and the flat evidence set could retain a failed branch. The trial evaluates more graph predicates and can repeat graph scans for negative branches. It stores the successful subtrees without enumerating every possible combination. Undeclared mixed Property expressions, arbitrary negation, quantifiers and unrelated transfer routes receive no new fallback. The existing guarded group still requires scalar evidence.

**Verification.** The [standalone cases](../../tests/law/action_model_test.cpp#L644) cover nested alternatives, failed branches, late completion, mandatory conjuncts and multiple independent Any groups. The action model and both Relation endpoint targets passed, along with 21 Python tests and ten desktop phases. Run `python3 -B scripts/garden_room.py --atomic --verify` with the recorded source closed. Rebuilding the playable launcher preserved all 630 data files byte for byte.

## Mixed branch evidence

**What the three clicks prove.** The [temporary Next Solid Law](../../scripts/garden_room.py#L1413) adds a condition to the original candidate checks. Either fixtureFirst or fixtureBackup must be true, or an allowance Relation must exist. The [desktop probe](../../scratch/probes/garden_room_walk.hpp#L667) counts attempts through TransferPolicy.

| Evidence at evaluation | Change during publication | Backup read attempts | Home |
|---|---|---|---|
| First true, no edge | First becomes false | 0 | Keeps 6 |
| First false, no edge | Backup read denied | At least one | Keeps 6 |
| First true, edge present | First becomes false | 0 | Selects 7 |

**Mechanism.** The [route declaration](../../scripts/garden_room_main.cpp#L495) names the subject and optional source keys. [ConditionModel](../../src/ZonesOfEarth/AuthorsOfLaw/ConditionModel.cpp#L148) checks eligibility for positive comparisons, Related, direct Not(Related) and nested nonempty All and Any. Both paths of a path comparison must be declared for that subject. [GroupedReadSet](../../src/ZonesOfEarth/AuthorsOfLaw/GroupedReadSet.hpp#L75) keeps observed scalar values and binding checks with each successful branch. It discards failed branches. After success only graph-only siblings can contribute additional evidence. A true but skipped Property cannot rescue an action. This preserves the author's evaluation order even when it limits fallback.

**Costs and limits.** Eligibility checks scale with declared operand occurrences in the expression. Each retained branch stores its own distinct watched reads. Graph alternatives may require further scans. A global scalar witness is still required. TransferPolicy still governs the action. The trial exercises a change during publication preparation and does not prove continuous participant identity, general negation or concurrent isolation.

**Verification.** [Seven focused cases](../../tests/law/action_model_test.cpp#L687) include stale operands, an undeclared RHS, a failed comparison, a skipped comparison, a global veto and nesting. Three CTest targets, 21 Python tests and 11 isolated desktop phases passed. Rebuilding Atomic v23 preserved all 630 playable data files byte for byte. The new condition exists only in the verification copy.

## Binding continuity

**Can the same binding disappear and return?** Yes. In the [isolated Home probe](../../scratch/probes/garden_room_walk.hpp#L813), a second owner holds sculpture 7’s listing cell while the original detaches and rejoins. The second owner then releases it. The cell generation, revision, value and final mode agree with the initial observation. Home must keep sculpture 6 and its geometry until a clean retry.

**What records the interruption?** Each grouped dispatch opens a [temporary watch](../../src/ConstructedBeing/Singular/Property/BindingWatch.hpp). A [capture](../../src/ZonesOfEarth/AuthorsOfLaw/GroupedReadSet.hpp#L23) for a bearer and Property key shares a flag with copies of that evidence. [Singular](../../src/ConstructedBeing/Singular/Singular.cpp#L512) marks it invalid on a binding transition in every enclosing scope. Moving out or assigning a bearer invalidates all its watched slots. A later capture gets a fresh flag. A second observer on the same cell has its own key. No watch keeps a weak cell alive.

**Cost and scope.** Storage scales with watched slots and retained captures. A binding change takes an expected constant number of hash lookups per enclosing scope. Bearer replacement visits that bearer’s watched keys. This is synchronous validation. It assumes pinned owners and mutations through the instrumented APIs. Direct table edits, inline value changes that return to the original value, and temporary removal from a Zone roster remain separate cases. The [roster check](#source-roster-continuity) covers the last case when requested.

**Verification.** The [focused tests](../../tests/law/action_model_test.cpp#L446) exercise nested weak reattachment, inline round trips, bearer moves, a destination restored during a later permission check, an unrelated observer and unchanged Shared mode. The first executable refused the unchanged-mode control. The rebuilt version marks mode conversion only when the mode changes. Three CTest targets, 21 Python tests and all 11 isolated desktop phases passed on the final pass. The same-cell interruption held Home at 6 and a clean retry reached 7. Rebuilding the playable launcher preserved all 630 data files byte for byte.

## Source roster continuity

**One departure, two legitimate contracts.** In the [paired desktop trials](../../scripts/garden_room.py#L1424) Home starts on sculpture 6. While the same recheck Law runs, the [probe](../../scratch/probes/garden_room_walk.hpp#L858) removes sculpture 7 from Shape Garden’s ordered Object roster and restores the same pointer in the same position. It leaves Formation membership and the work’s Properties alone.

| Next Solid route | First click | Clean retry |
|---|---|---|
| Existing endpoint checks | Selects 7 | Unnecessary |
| `readSet.continuousSourceRoster` set to true | Keeps 6, preserves the field expression and reports refusal | Selects 7 |

**Where the distinction lives.** The [Garden Room adapter](../../scripts/garden_room_main.cpp#L431) samples the source revision with the pinned roster before dispatch. At publication both routes still compare the source slot, Zone identity, ordered member pointers and identifiers. Only the second requires the same revision. The condition adds no permission. The playable v23 route retains its existing behavior.

**New production C++.** [Zone](../../src/ZonesOfEarth/Zone/Zone.hpp#L128) exposes a transient revision for the ordered Object projection. Add, successful removal, nonempty clear, replacement and assignment advance it. Moves invalidate both sides. [Projection replacement](../../src/ZonesOfEarth/Zone/Zone.cpp#L520) compares ordered pointers and skips identical input. The mutable vector accessor is retired. ZoneManager now stages the legacy projection before publishing it. As before, projection replacement leaves Formation and global synchronization queues alone. Use addObject and removeObject for normal membership changes.

**Cost and limits.** One 64-bit counter per Zone and one extra comparison on a strict route. Pinned roster checks remain linear. Projection replacement stages linear temporary storage to prevent callers retaining mutable iterators into the published vector. [Focused cases](../../tests/law/action_model_test.cpp#L724) cover unrelated Zones, no-ops, removal and return, reorder, clear, move and copy assignment. A strict route also refuses unrelated roster churn. It cannot establish continuous identifier spelling, Formation membership, manager registration, spatial containment or a Person’s presence. It assumes synchronous dispatch.

**Verification.** The action model, world switch and both Relation endpoint CTest targets passed, along with 21 Python tests and 13 isolated WebGPU phases. The rebuilt playable launcher preserved all 630 data files byte for byte.

## Named participant continuity

**What changed.** A checked route can now name the member and the particular relationship that must hold throughout dispatch. The [trial manifest](../../scripts/garden_room.py#L1436) adds one entry to the existing read set.

```json
{"continuousSourceMembers":[{"member":"object-11","via":"formation"}]}
```

The [adapter](../../scripts/garden_room_main.cpp#L443) resolves the identifier among pinned source Objects. Missing or ambiguous participants fail validation. For `formation`, the same Object must be a direct member of the source Zone’s Formation. For `roster`, it must remain in the ordered Object collection, although its index may temporarily change. All declared claims must hold. The original final roster, identifier, binding and permission checks remain in force.

**Paired observations.** The [isolated probe](../../scratch/probes/garden_room_walk.hpp#L891) uses sculpture 7 as the named participant and starts on 6. Each departure is followed by reentry before publication.

| Required membership of 7 | First click | Second click |
|---|---|---|
| Roster | 7 leaves roster. Home keeps 6 and its geometry. | Another work leaves roster and 7 leaves Formation. Home selects 7. |
| Formation | 7 leaves Formation. Home keeps 6 and its geometry. | Another work leaves Formation and 7 leaves roster. Home selects 7. |

**Mechanism and cost.** [MembershipWatch](../../src/Relation/Formation/MembershipWatch.hpp) records container and member pointers for a synchronous dispatch. Zone and Formation operations report departures to all enclosing watches. Each watch remembers failure through reentry. Replacing a container or clearing its membership invalidates its evidence. This conservatively includes a topology rebuild that clears and readmits members. Storage is linear in declared claims. A direct departure scans active claims. A projection replacement can scan the roster for each watched member. No per-frame traversal is added.

**Limits.** The host selects a single source Zone. The [role extension](#relation-selected-membership) adds independent Formations and Relation selection. Recursive membership, continuous names and concurrent mutation remain open. No new Person containment or permission rule follows. Existing playable routes have no new claim.

**Verification.** [Focused cases](../../tests/law/action_model_test.cpp#L761) cover independent containers, nested scopes, multiple claims, moves, missing initial membership and restoration. Four CTest targets, 21 Python tests and 15 isolated WebGPU phases passed. Rebuilding the playable launcher left all 630 files byte-identical.

## Relation-selected membership

**Who must remain a member?** Zach asked for the Relation and the Formation to answer separate parts of that question. Both [trial manifests](../../scripts/garden_room.py#L1440) use the same addition to the Next Solid read set.

```json
{
  "continuousRoleMembers": [{
    "relationZone": "ShapeGarden",
    "role": "featured-work",
    "formationZone": "SwatchHouse",
    "formation": "exhibited"
  }]
}
```

ShapeGarden supplies the unique current outgoing featured-work Relation. SwatchHouse retains the named Formation. The participant must be the very same Singular in both. The route names neither sculpture. This condition gates publication. The existing search still chooses the next sculpture.

**What the desktop trial distinguishes.** The [probe](../../scratch/probes/garden_room_walk.hpp#L931) decodes the Relation and Formation from disposable data. The Formation contains both works. Home starts on sculpture 6 and the ordinary search proposes 7. Between trials only the Relation endpoint changes.

| Relation endpoint | Named work leaves and returns | Relation redirects before publication | Other work leaves and returns |
|---|---|---|---|
| object-11 | Keeps 6 | Keeps 6 | Selects 7 |
| object-6 | Keeps 6 | Keeps 6 | Selects 7 |

Here “named work” means the endpoint of the Relation. For example, object-11 leaving the Formation blocks the first trial and permits the second. Both refusals preserve the field expression.

**Mechanism.** The [host](../../scripts/garden_room_main.cpp#L465) resolves both Zone identifiers uniquely among loaded Zones and checks their registrations again before publication. The [shared observation resolver](../../src/ZonesOfEarth/AuthorsOfLaw/ActionModel.cpp#L571) checks direction, currency, pending competitors and endpoint uniqueness. The [new check](../../src/ZonesOfEarth/AuthorsOfLaw/ActionModel.cpp#L616) pins an Object or retained Singular owned by the role Zone and the exact retained Formation. It watches continuous direct membership and separately rechecks the original edge, participant identity and Formation selection. All claims must succeed. Existing binding, roster and TransferPolicy checks remain in force.

**Cost and limits.** Each claim scans loaded Zones, the role graph, source owners and the holder’s retained Singulars. Currency checks can scan the graph again for each matching edge. Membership watches retain their previous linear cost in active claims. The role and Formation are sampled at both ends. A temporary role change restored between samples can escape detection. Continuous direct membership is checked throughout synchronous dispatch. The first trial supplied fixture data at startup. The [restart pass](#cross-zone-membership-after-restart) removes that dependency on reopen. An in-world authoring interface remains open.

**Verification.** [Focused cases](../../tests/law/action_model_test.cpp#L808) include ambiguity, missing and pending evidence, direction, retargeting and same-name Formation replacement. The action model, Home neighbors, world switch and both Relation endpoint CTest targets passed, along with 21 Python tests and 17 isolated WebGPU phases. Rebuilding the launcher preserved all 630 playable data files byte for byte.

## Cross-Zone membership after restart

**What has to survive?** A new process cannot reuse an address from the old one. After reopening, the display Relation must connect Home’s view to the loaded Shape Garden. The featured-work Relation must point from that Zone to its chosen Object. Both members of Home’s exhibited Formation must be those same workshop Objects in memory. A separate copy carrying an identical identifier would fail this test.

**Storage.** [Native Zone saving](../../src/ZonesOfEarth/ZoneNativePersistence.cpp#L76) and bulk identity saving call the [manager-aware writer](../../src/Singularity/Storage/Serialization/ZonesOfEarth/ZoneSerialization.cpp#L562). It uses pointer identity to locate the source of each borrowed Object. The retained Formation keeps its member list and gains the following map on its record.

```json
{"memberZones":{"object-11":"ShapeGarden","object-6":"ShapeGarden"}}
```

The existing Relation codec carries the role in ShapeGarden’s zone.ecform. SwatchHouse’s home.ecform carries the display Relation and the retained Formation. The trial explicitly saves both Zones. Saving Home alone does not save the workshop.

**Resolution.** [Cold store hydration](../../src/ZonesOfEarth/ZoneManager.cpp#L1433) still admits Homes first. For a holder with qualified members, it delays the stored graph and Relation pass until the Zone rosters are available. The [decoder](../../src/ConstructedBeing/Singular/Creation/SingularSetToSetCreation.cpp#L718) requires a unique source Zone and Object for each qualified reference before admitting the stored graph. A missing original cannot be supplied by a local namesake. Existing local records retain their earlier resolution rules. This is a scoped storage reference and grants no authority.

**Costs and limits.** Source discovery scans loaded rosters for each candidate Object. Restoration scans the admitted Zones and relevant roster for each qualified member. The delayed path temporarily copies affected documents. This covers direct Object members of retained Formations in the identity store. It does not establish a general solution for multiple same-named members in one Formation, arbitrary borrowed Singular kinds, legacy ambiguous records, snapshot import or crashes between the two writes. The loader stages the stored graph for one holder. It does not provide a transaction across all Zone admissions.

**Verification.** The [launcher](../../scripts/garden_room.py#L1449) removes membershipFixture before each second process and reads both saved documents before and after that process. The [runtime probe](../../scratch/probes/garden_room_walk.hpp#L956) verifies identity and repeats the interrupted-membership, retargeting and unrelated-departure clicks for both endpoints. [Codec tests](../../tests/law/universal_singular_creation_test.cpp#L41) exercise a same-named local shadow, root identity, missing and duplicate sources, and a repeat write.

**Results.** The first writer correctly refused to save ShapeGarden without its named Laws loaded. The corrected writer holds ShapeGarden’s Law closure for that process only. The reader uses the original held Zones. Both endpoint variants passed after restart. Comparison with the sibling snapshot trial showed no loss of existing Relation type and endpoint tuples or Law references in either identity. The only added tuple in the workshop was the selected featured-work edge. Eight CTest targets, 21 Python tests and 19 isolated desktop phases passed. The successful walkthrough reused the compiled verifier after the writer manifest change. Preparing the playable launcher preserved all 630 data files byte for byte.

## Coordinated Zone saving

**Which files belong together?** Zach asked what happens when the process ends after saving Shape Garden and before saving Home. [One explicit group](../../src/ZonesOfEarth/ZoneNativePersistence.cpp#L292) can now include both. The [Garden Room adapter](../../scripts/garden_room_main.cpp#L355) uses an authored route’s save list. Single-Zone saves retain their individual publication boundary. The existing Ink Studio return route pairs its palette and workshop. Later arrival saves, separate calls, bulk persistence and cloud sync have their own boundaries.

**Commit and recovery.** The manager prepares all Zone documents and changed shared Law and Material roots. Identical shared targets coalesce. Conflicting versions refuse. The [storage writer](../../src/Singularity/Storage/SaveSystem.cpp#L1833) records prior bytes and the proposed documents in a checksummed MessagePack journal. Renaming the journal to `.zone-group-v1` commits the decision to complete the group. Each identity uses its ordinary encoding and a separate atomic rename. The writer verifies every result before removing the journal.

[Before identity-store hydration](../../src/ZonesOfEarth/ZoneManager.cpp#L1357), recovery checks every target before changing any. It skips already published bytes and installs the remaining documents only over the expected prior versions. Recovery never replays the Law that produced them. Unexpected content or a damaged journal blocks hydration and leaves the journal in place for investigation. Ordinary identity writers refuse while a journal is pending. Preserve the complete data root on conflict. Deleting the journal can expose a mixed save.

| Forced exit or conflict in the [disposable trial](../../scripts/garden_room.py#L1452) | Observation |
|---|---|
| Before journal rename | Both original files stayed byte-identical |
| After Shape Garden rename | Workshop changed, Home still old, committed journal present |
| Independent Home edit in a separate copy | Recovery refused before hydration and kept both edit and journal |
| After Home rename during replay | Journal remained until a subsequent fresh process verified the group |
| Clean reopen | The journal retired and the original membership and Relation checks passed |

**Cost and limits.** The journal holds complete prior bytes and proposed documents. Temporary memory, disk use and verification I/O scale with the participating data. The checksum detects accidental corruption and provides no authentication. This is local process-exit recovery for a single writer. Raw file readers may see intermediate versions. It provides no cross-process writer lock, filesystem power-loss guarantee or recovery of uncommitted temporary files. Higher-priority .ecsave files block grouped .ecform publication. Recovery depends on current write permission.

**Verification.** [Native isolation cases](../../tests/zones/zone_native_save_isolation_test.cpp) cover refusal before commit, successful grouped writes, shared-root conflicts, coalescing and journal corruption. Eight CTest targets and 21 Python tests passed. The atomic walkthrough passed 22 phases including expected exits. Both role variants retained all previous Relation type and endpoint tuples and Law references against the snapshot control. The four ordinary workshop phases passed with both Home frames byte-identical across restart. The launcher rebuild preserved all 630 playable data files.

## Radiance after an interrupted save

Zach commissioned variable painting sizes and full-cell ink, then asked to continue after the visual redesign. Merge `4088ec77a` brought the Radiance and WebGPU changes together with coordinated saving. [Canvas authoring](../../scripts/garden_canvas.py) supplies the sizing and paint Laws. This pass adds [test-only C++ pointer input and cell checks](../../scratch/probes/garden_room_walk.hpp#L1939) and a [Python verifier](../../scripts/garden_room.py#L1759). The production save code needs no knowledge of rows, columns, frames or ink.

Run `python3 -B scripts/garden_room.py --atomic --verify --verify-canvas` on a desktop with the Atomic trial prerequisites. The test dresses and upgrades a disposable copy. The control uses three processes and the comparison below shares the first of those processes.

1. Create a painting, widen it to 17 × 16, paint the top left and use ordinary Save & Home. Identify the original by the new painting key. The first attempt looked for page four and inspected an older work because five already existed.
2. Paint the top right, hang the painting and pin it. **Only the interrupted writer** defers Save & Home, Hang Painting and Pin Current into one explicit group. Hang alone normally writes Home, which an earlier trial detected by comparing bytes. Exit 84 immediately after replacing Pixel Atelier leaves both strokes on disk, Home byte-identical to its prior version and a committed journal.
3. Restore the ordinary manifest and reopen. Decode all 272 visible cells independently of the renderer. Only (0, 0) and (16, 0) carry ink, both in the original colour. Home stores the new key and the journal is gone. The wall holds a weak reference to the same live canvas cell as the easel and the uniquely selected original. Inspect `canvas/recovered-painting.png` in the trial directory for the recovered view.

**Evidence.** Two independent recovered Home PNGs matched byte for byte at 2560 × 1440. In the final disposable `canvas/data/zones/PixelAtelier/zone.ecform`, `atelier-sheet.branch-3` retained both `branched-from` → `atelier-sheet` and `authored-by` → the fixture’s existing Person `did:earthcall:dmvokvvtp4jwmhhkyzv23xanzyukspdv5aykm7okru3mdidyncga`. The four Python suites (canvas, Radiance, offers and continuity) passed 46 tests. All five focused native tests passed (authored noise, controls over solids, Zone save isolation, action model and Home neighbors).

**Boundary.** The playable controls still save separately. Group recovery applies once a caller submits a group. It cannot join independent earlier clicks or recover an edit still in memory. The comparison below exercises different identities during recovery. The [Person checks](../Agenda/Tasks/For%20Zach/Person%20Verification%20List.md#paintings-of-any-size) cover appearance and responsiveness.

## Independent wall and easel after recovery

Zach asked to take the pin-independence test through an interrupted save. On top of `a4f4fa5f9`, the [Python verifier](../../scripts/garden_room.py#L1759) forks the room immediately after ordinary Save & Home. The [test-only C++ probe](../../scratch/probes/garden_room_walk.hpp#L1939) uses the existing pointer Laws and grouped save path. No new production C++ or playable checkpoint behavior was needed. Run the same `--atomic --verify --verify-canvas` command above.

| Recovered state | Control | Different painting on the easel |
|---|---|---|
| Home pin | Landscape 17 × 16 | Same landscape 17 × 16 |
| Easel | Landscape 17 × 16 | Portrait 16 × 17 |
| Painted cells, zero-based | Landscape (0, 0) and (16, 0) | Same landscape plus portrait (8, 16) |
| Wall and easel canvas cells | Same | Distinct |

Both writers exited after publishing the workshop while Home still held its previous bytes. Both restarts retired the journal. The native checks ran before interruption and after restart. They resolved the wall’s weak cell by the pin key and checked the easel’s canvas, columns and rows against the active original. Python checked all five geometry values embedded in each new canvas, each visible cell and equality of the serialized painting Properties before and after recovery. The two recovered Home PNGs matched byte for byte. A screenshot alone could have missed an easel incorrectly rebound to the landscape.

The disposable `canvas-split/data/zones/PixelAtelier/zone.ecform` recorded `atelier-sheet.branch-3` and `atelier-sheet.branch-4` under the same fixture Person identified above. No inhabited data was upgraded. This extends the evidence to two independently selected originals in one provider. The [suspension trial](#suspending-one-observation) extends this pair through loss and return of one observation.

## Suspending one observation

Zach requested withdrawal and return while a different painting stays editable. His jurisdiction correction matters here. The existing listing controls determine eligibility for discovery. An accepted pin can continue after unlisting. This experiment instead suspends the Home restoration route for one original. Run `python3 -B scripts/garden_room.py --atomic --verify --verify-canvas` after `e5920528f` with this pass applied.

**One selection, two acts.** In the [test-only C++ probe](../../scratch/probes/garden_room_walk.hpp#L2085), a temporary Law named `trial-suspend-observation` borrows Home’s own empty frame into the wall slot. It leaves `wantsPainting`, `pin` and `pinnedKey` intact. The same Law governs a process-local TransferPolicy refusal of `BorrowWeak` for the landscape’s canvas through `atelier-restore-pin`. The explicit release ends the prior observation. Denying a later borrow alone would leave the existing view unaddressed.

**A failed experiment exposed the lifetime requirement.** Initially the probe named the restoration Law itself as governor. An explicit request met the refusal, but a visit to the Atelier and back restored the landscape while the test expected suspension. The pin and easel keys were unchanged. [Singular destruction](../../src/ConstructedBeing/Singular/Singular.cpp#L594) triggers [policy cleanup](../../src/Singularity/TransferPolicy.cpp#L630) for rules referencing that governor or bearer. A governor that survives the trip keeps the restriction in force while the requesting Law can be remounted. The final probe requires a matching attempt both on explicit request and again on reentry. It leaves unrelated rules alone.

| Evidence in the disposable room | Result |
|---|---|
| Wall while denied | Weak link to Home’s empty frame. The serialized slot and frame have the same cell key and payload. The pin still names the landscape. |
| Edit on the easel | The 16 × 17 portrait gained (7, 16) beside (8, 16). The 17 × 16 landscape’s authored Properties were unchanged. |
| Fresh process without the temporary denial | Home borrowed the landscape’s live cell again. The easel retained the portrait. The returned Home PNG matched the pre-suspension capture byte for byte. |

The [independent file checks](../../scripts/garden_room.py#L1841) examine `canvas-split/data/homes/SwatchHouse/home.ecform` and `canvas-split/data/zones/PixelAtelier/zone.ecform`. The earlier fixture Person remains the recorded author of the paintings. The temporary Law uses the trial Person and lives only in the probe. No playable control, general revocation rule or persistent denial was added. This experiment makes no claim about clearing other copies or histories. The [cold-start experiment](#persistent-pause-and-live-return) adds a saved condition on this specific restoration route.

## Persistent pause and live return

Zach asked to carry the suspension through restart and lift it while Earthcall runs. Starting from `d7dd2ae79`, the [isolated authoring fixture](../../scripts/garden_room.py#L1869) adds an ordinary string Property, `pausedKey`, to `atelier-exhibit`. The existing `atelier-restore-pin` Law now also requires the candidate’s painting key to differ from that value. This condition belongs only to the disposable copy. The [native probe](../../scratch/probes/garden_room_walk.hpp#L1998) supplies events, checks cell identity and challenges the borrow with an independent veto. No production C++ changed.

**Why use a condition?** The [policy codec](../../src/Singularity/TransferPolicy.cpp#L532) omits rules pinned to a live bearer and has no field for the previous callback. A broad persisted denial on every path called `canvas` would change the jurisdiction Zach asked us to preserve. Instead Home remembers which original this restoration Law should leave alone. TransferPolicy remains responsible for admitting transfers. This experiment establishes the persistence of that route’s pause. It leaves the question of durable access revocation across other routes open.

Run `python3 -B scripts/garden_room.py --atomic --verify --verify-canvas`. Three additional processes use the same `canvas-policy/data` directory.

1. **Pause.** `trial-pin-paused` copies the pin key into `pausedKey` and borrows the empty frame. Save Home and independently decode the saved keys.
2. **Cold opening and live return.** Home starts on the empty frame with the original pin. A fresh request never reaches the borrow. `trial-pin-resumed` clears the pause without requesting a transfer. A new request now reaches an independent TransferPolicy refusal and the wall stays empty. Retiring that temporary veto still leaves the wall empty. Only a subsequent request restores the original live cell. Save the cleared condition.
3. **Reopen.** The wall again shares the landscape’s cell, while the portrait remains on the easel. The original workshop file stays byte-identical at each checkpoint.

**Capture evidence.** In the first diagnostic the second live capture and first restarted capture differed outside the painting. All 896 × 896 pixels of the painting matched. The regression compares the first cold and resumed images to the earlier blank and visible controls respectively, and the second live image to a second image after restart. All three matched byte for byte.

**Scope and provenance.** This fork patches `homes/SwatchHouse/home.ecform` and `laws/atelier-restore-pin/law.json`, retaining the previous trial. The two event Laws under `laws/` record the existing trial Person `did:earthcall:dmvokvvtp4jwmhhkyzv23xanzyukspdv5aykm7okru3mdidyncga` as author and this session as injector. The probe supplies the events directly. Who may initiate them remains a Person decision. Only one key can be paused in this experiment. The initial sequential pause at `ae535d07d` had a partial-write failure, reproduced and addressed below. No inhabited room or playable control changed.

## Atomic release of a view

Zach requested that the pause survive partial refusal. On `ae535d07d`, the [independent receiver test](../../tests/law/action_model_test.cpp#L165) reproduced the problem with an ordinary Sequence. The selection copied successfully. A refusal on the later weak borrow left the old signal on display. The same test retains that counterexample so a passing group cannot be explained by a veto that never ran.

**Production C++ change.** The existing [group compiler](../../src/ZonesOfEarth/AuthorsOfLaw/ActionModel.cpp#L686) previously rejected every weak Map. Under the temporary device-driver approach, it now prepares the existing `ObserveWeak` binding alongside scalar copies and shared bindings. The Law still chooses every participant, path, operation and grouping. No serialized kind, special painting branch or second permission system was added.

* TransferPolicy checks `BorrowWeak` on the source and `Write` on the destination. Plain inline or live shared sources qualify. The target may be inline or a live weak view. A group cannot promote a weak source, silently demote a strong destination or revive an expired cell.
* The compiler watches endpoints through policy callbacks, rechecks binding continuity, liveness, types and scalar inputs, and publishes only after admission. An inline source becomes shared on success. A weak view adds no strong owner. Only the redirected slot needs notification for that observation. Listeners see the complete result.
* The validation pass adds linear work in the number of endpoints plus scalar comparison cost. Existing pairwise overlap checks remain quadratic in group length. This covers synchronous refusal under the existing single-threaded dispatch and stable bearer lifetime assumptions. It does not undo independent callback effects, process death or allocation failure.

**Evidence.** In `python3 -B scripts/garden_room.py --atomic --verify --verify-canvas`, the [authored pause](../../scripts/garden_room.py#L1898) groups the key copy and frame observation. The [desktop probe](../../scratch/probes/garden_room_walk.hpp#L2024) separately vetoes the empty frame borrow and the canvas write. Each veto must actually run, the pause key must remain empty, and the original cell must remain visible. The successful retry proceeds through the earlier cold start and live return checks. Native cases also exercise a changed scalar, detach and reattach of the same weak cell, mixed share and observation, observer notification and expiry after the last strong owner leaves. The trial retains the same files and author described above.

**Connection to Universal AMS.** Zach pointed to Claude Opus 5.6’s Living Ink on branch `claude/uams-first-version-014680`, commit `33b061724`. Its arrival Law borrows a canvas and separately changes Screen output Properties. This pass does not group those Screen operations. The [next trial](#a-refused-screen-handoff) covers replacement of existing output paths. Creation and removal remain separate. No AMS branch was merged or modified.

## A refused Screen handoff

Zach asked us to continue after the exchange with Claude Opus 5.6 in *Zones of Actualization* (Living Ink branch, `6b62db789`). Claude proposed keeping an old view usable while it remains current and authorized, and retiring it when showing it would mislead or expose. Astra proposed refusing the same final write with two different prior states. Here an authored pause releases the old observation before replacement. A change of focus alone supplies no evidence of withdrawal.

**Production C++ change from `9b7242285`.** The [group compiler](../../src/ZonesOfEarth/AuthorsOfLaw/ActionModel.cpp#L756) used to compare a dynamic Property’s registered name to the last segment alone. Thus it rejected `output.colorPath` after resolving the entire name correctly. For dotted names it now compares the complete remaining interned path on the resolved root, using the existing joined identifiers. The extra comparison takes constant time per resolved slot. Component writes and projected setters remain outside this admission. The [native test](../../tests/law/action_model_test.cpp#L247) also gives the receiver an independent `right` slot and verifies that neither an invalid suffix nor a refusal on `out.right` can publish the preceding copy.

**Authored trial.** In a fresh disposable fork, [trial-screen-request](../../scripts/garden_room.py#L1927) asks for three operations in one `bindTogether` group. Borrow the portrait’s canvas weakly, copy the proposed opacity path and finally copy the proposed color path. The [desktop probe](../../scratch/probes/garden_room_walk.hpp#L1871) targets the last write with a TransferPolicy refusal scoped to this request. The earlier suspension and replacement are deliberately separate acts. Rolling back a failed replacement cannot undo an already committed withdrawal.

| Prior view and request | Captured Home result | Click on the original Edit painting control |
|---|---|---|
| Landscape A remains current, last write refused | Same bytes as the authorized landscape | Opens Pixel Atelier |
| A already released, same refusal | Same bytes as the empty frame | No navigation |
| Replacement admitted | Matches portrait B through ordinary Pin current | A’s route stays inactive |

Run `python3 -B scripts/garden_room.py --atomic --verify --verify-canvas`. The four `handoff/screen-*.png` captures accompany checks of both channel paths, the candidate cell, the original pin and navigation. The trial uses the existing button with an added condition on its route. It can still receive a pointer hit while its navigation is disabled. A playable version needs feedback on refusal and an appropriate control for the replacement.

**Provenance and limits.** The test fork adds candidate Properties to `atelier-exhibit` in `handoff/data/homes/SwatchHouse/home.ecform`, guards `laws/room-atelier-route/law.json` and authors `laws/trial-screen-request/law.json` under the same trial Person identified above. Its recorded injector is this Codex session. No inhabited saves changed. This is one presentation route with pre-existing slots. It does not establish global revocation, detect a withdrawal racing the group, or install a fallback policy. Living Ink’s arrival also creates and removes channel Properties. Those operations and the lifetime of its arriving Law require a separate test before porting this design.

## Reuse across workshops

Zach asked how other agents could avoid rebuilding this work. On top of `8fcd8a1d5`, the [First Mover module](../../scripts/law_transfers.py) centralizes the scalar copy, shared cell and weak view Map encoding, groups plain transfers and optionally emits a success continuation. The Screen helper supplies a specialized composition of those Maps. It does not create an alternative evaluator or embed a subject, policy, author or save location.

The Garden Room selection, pause and Screen experiments and Chess Conservatory Folio archives use the shared group builder. Home Swatch and Cross-Zone Chess Study also use the common Map encoder. A before-and-after comparison of canonical JSON matched all 12 generated Conservatory Laws and both local and qualified Atelier selection examples. The saved pause and Screen request Laws also matched the previous desktop run except for runtime provenance. This is generator equivalence. It leaves the Conservatory’s runtime behavior and author provenance as separate questions. No new C++ or live save migration was needed.

The [guide](../architecture/law/GROUPED_PROPERTY_TRANSFERS.md) gives a short failure checklist. The [authoring tests](../../tests/law/law_transfers_test.py) run its examples and check both domains. Literal duplicate destinations and obvious input/output overlap fail at authoring time. The engine remains responsible for aliases, actual participant identity, authority and liveness. Native codec groups, checked read sets and save publication retain their own mechanisms.

## Editable palettes and placement

**[The eyelet and the slit](../audits/NATIVE_2D_INTERACTION_REGION_2026-12-26.md#the-eyelet-and-the-slit).** One region field supplied both native picking and the test driver’s sampled plate. A slit visible only in the finish still caught clicks. Moving the eyelet 18 points before updating the plate reversed two click destinations under unchanged pixels. Preparing both products before switching them between ticks kept the observed clicks aligned. Presentation timing remains open. No production publication mechanism changed.

**First [native Herbarium](../Agenda/Tasks/Specific%20Tasks/Interaction%20and%20Interface/Editable_Palettes/Editable_Palettes.md#native-herbarium).** Zach commissioned the leaf palette on a Radiance copy. Sun’s native region adapter now tests membership before ranking. One Python inequality produces both the region and a sampled plate. The new palette option writes tint to preserve the texture. All 25 scripted checks passed, including a recolored leaf painting a cell and both surviving restart. Live coupling of the two geometry representations, Person acceptance and cost remain open. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-26 15:55 PST*

**Shape and organization study, December 26.** Zach asked for alternatives to a room full of rectangles. [The Button Garden](../Agenda/Tasks/Specific%20Tasks/Interaction%20and%20Interface/Editable_Palettes/Editable_Palettes.md#the-button-garden) compares a branch, a dial and an edge strip with one drawing and the same optional pigment. The browser uses path picking. The study itself changed no engine behavior. The native addition below now refines opted-in targets before priority; the study remains design context and supplies no native speed claim.


**Native authored eligibility, December 26.** Zach commissioned the picker fix through Astra. An optional `interaction.region` typed ScalarField now qualifies a 2D target before priorities and ties, independently of its visual detail. It reuses authored Properties, local OntoMath and TransferPolicy reads; missing regions preserve rectangles and invalid or denied regions refuse that candidate. The small C++ modality adapter remains disclosed. [The production Engine witness](../audits/NATIVE_2D_INTERACTION_REGION_2026-12-26.md) passes 18 native checks for hole/corner pass-through, filled areas, reflow, capture, invalidation, opt-out and framebuffer pixels. Seven focused tests pass, including 42 region assertions. Native input samples for two controls are 1.5–5.3 µs without the region and 6.3–7.3 µs with it; drifting samples do not establish a clean delta or inhabited-room latency. Existing rooms and launchers were not changed or opted in. Person acceptance and an inhabited-room cost comparison remain open.

*Codex / GPT-6 / session `01a2b46a-b608-7d02-8ce3-8ea91a63df7d` / 2026-12-26T15:25:00-08:00 PST.*

Zach asked for the palette, its visible count, its source spectrum and the response of neighbors to insertion to be authorable. The [working recipe](../Agenda/Tasks/Specific%20Tasks/Interaction%20and%20Interface/Editable_Palettes/Editable_Palettes.md) covers three editors in a separate copy of Radiance.

**State and authorship.** A slot is an existing or authored rectangle with a vec3 swatchColor. A Set slot button carries the sample, armed flag, shown count and local picker values. Clicking Set slot snapshots the current ink. This matters in Ink Studio because press can already have selected the destination’s old color before click. On commit the original picker’s paint and preview bindings receive the sampled ink again. The other two editors borrow the HSV expression. Pixel Atelier writes the brush’s three coefficients and Shape Garden writes forge.color. These adapters, rectangles and default slot counts remain workshop choices. The renderer receives no palette semantics.

**Scope.** Group layout is a linear First Mover calculation with one rectangle per key. Flow maps authored order to cells. Fixed placement uses explicit cells. In both cases bounds belong to the group, identity routes clicks, and the visible prefix changes at runtime through guarded position Laws. This costs a linear number of authored Laws and still needs scale measurement. No new transaction across the slot, paint and preview writes is claimed.

**Live insertion in Pixel Atelier.** Zach asked who moves when a button appears. [Reflow](../../scripts/garden_live_layout.json) authors one optional identity. The First Mover computes three arrangements in linear time and space. Two Boolean Properties on the panel select among them through guarded Laws. With the optional member present, both policies share one geometry. With it absent, Fixed reserves its cell and Flow compacts later members. Visibility ranks exclude an absent member in either mode. The single optional slot bounds the number of arrangements. Enumerating all subsets of N independently optional controls would require up to 2^N arrangements. For that case derive each flowing rank from the count of preceding participants, with a shared prefix calculation, and validate the group before publishing movement.

The two-process desktop check hit moss, then empty space, then the original white swatch at the same point. It also checked persistence of the fixed gap and the last row after increasing the count and removing moss. These are existing buttons whose participation changes. No Formation was mutated. Arbitrary Formation edits, concurrent pointer gestures and atomic failure under partial denial remain open. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-24 19:34 PST*

**Two visual failures.** Serialized shape.params and shapeParams can disagree. Both now carry the chosen dimensions. A material tint can multiply the RGB written into a face. The write neutralizes the slot’s own base tint. The probe samples the actual PNG against the stored color so a correct Property with a wrong picture fails.

**Device boundary.** A rejected texture experiment and then a restart of a copy of the saved room exposed WebGPU uploads wider than the destination. A preoccupied handle could win an unchecked map insertion, and the previous size test checked only width. The renderer now skips occupied handles and checks both dimensions, with whole-image recovery on a missing or resized regional destination. This C++ governs hardware allocation and carries no author preference. The focused mesh test deliberately occupies the next handle and exercises height changes. The exact historical source of the colliding handle remains untraced.

**Evidence.** Three layout tests pass. Inserting a thirteenth slot into a disposable Radiance copy produced three columns and a six-slot prefix with the source inventory unchanged. The focused WebGPU test reported 10,371 checks and zero failures. Two fresh desktop probe processes exercised a copy of the saved Radiance room, with six viewport captures, slot and brightness checks, count restoration, folding and recall. The launcher prepared the independent edition. The full suite, custom-layout gameplay, and Zach’s visual acceptance remain open.

## A third provider, whose work lives in time

Zach asked Living Ink to build on Astra's general frameworks, and then for this pass. Working tree on top of `d98978b1f`; edition `garden-room-living-ink-v1`, a copy of `garden-room-radiance-v1`.

**What generalized.** Living Ink is the third Zone to offer a picture, after Pixel Atelier and Tide Studio. Its own compiler, tools and Laws are unrelated to theirs. It entered through the [same declaration](#the-third-workshop-test), and Home, the host and the engine gained no Living Ink case.

**What did not.** `screen-vector-v2` offers a field that stands still. A field that depends on time has no picture until someone names the moment. [`screen-vector-v3`](../../scripts/garden_invite.py) adds `offer.clock`, `offer.begins` and `offer.lingers`. Home borrows the field weakly as before, copies the clock once on hanging, and then runs a clock of its own. So the picture is shared and the time is not: the painter's edits reach the wall, and a viewer cannot age the painting. Showing the field and its clock, or returning to a still field, is one [grouped transfer](#reuse-across-workshops).

**Invited after the fact.** The compiler wires offers when a room is first seeded. The new inviter adds one to a room already lived in, refuses any name already taken, and is checked against the Laws the compiler itself writes for Tide Studio.

**Evidence.** The [walk](../../scripts/garden_living_ink_walk.py) passes 30 checks through the unchanged host. At one moment the wall and the easel agree in every byte. With the loan of the canvas denied, the wall stays bare and the refusal is said. The pin, the painting and the clock return after a restart. Ten existing walks (28 phases, of the committed probe) pass on a plain room and on one with the studio.

**Counterexample.** The studio's Laws of arrival first listened everywhere, as they do in Living Ink's own save. This host keeps Laws of held Zones awake, so entering Tide Studio put the ink on the Screen instead of the sea. They now hear only their own Zone. Any workshop brought into this host needs the same.

**Cost.** Coming home from Tide Studio took a median 1.5 s, against 0.8 s in the Radiance room (two series of ten trips each, M5, offscreen). In a profile, half the time was the engine adding Laws one at a time to the Rete. This grows with every held workshop, whether or not anything of it hangs.

**Limits.** One living offer to a room. The easel and the wall must share one rectangle. Test-only C++: a [scripted hand](../../scratch/probes/garden_ink_hand.hpp). No live frame rate. **Zach decides** whether a minute, then backwards, is the right life for a hung painting. **Next falsifying test:** two living works offered to one room, and withdrawal of the canvas while its clock is running.

## Two futures of a painting

Zach asked that [Act VI](../Reflections%20on%20Earthcall%27s%20Progression/The_Small_Difference_That_Carries_the_World.md#act-vi--the-hand-finds-what-another-hand-has-made) reach the next builder, following [Broadcast 17](../../agent%20intercom/ALL-HANDS-ON-DECK%20BROADCASTS%3A%20August_20_2026_intercom_Notes.md#broadcast-17-also-4os-other-one-is-prophetic-again-too). A work may unfold through time and also receive new edits. Test the two independently.

1. **Whose time advances?** [Borrow the field](../../scripts/garden_invite.py#L134), [copy the initial moment](../../scripts/garden_invite.py#L149) and [run the wall clock](../../scripts/garden_invite.py#L168). In the [walk](../../scripts/garden_living_ink_walk.py#L190), a static copy could match at the first instant. A shared clock could show spreading. Check both pictures at the same instant, advance Home, check the paused maker’s time and return after restart.
2. **Who receives the next edit?** In the [Pixel Atelier probe](../../scratch/probes/garden_room_walk.hpp#L480), withdraw a listing, reopen, paint again and check the accepted pin’s cell and value. This characterizes that fixture. [Suspending one observation](#suspending-one-observation) is a separate operation.
3. **Open combined case.** In one Living Ink trial, compare at a fixed moment after a new mark’s birth, with and without the later stroke. Verify the existing wall and an attempted new hanging separately. State the author’s intended scope first. A live loan, a version held at acceptance and a revoked view give different expectations. No universal withdrawal policy or second Person acceptance follows from these walks.

December 25 rerun on `c87dc05c0` with comment-only code changes. `python3 -B scripts/garden_living_ink_walk.py` ran the existing host with its test-only C++ hand on disposable copies of Radiance, adding Living Ink to one copy. All 30 checks passed. At the common instant 0 of 3,211,264 image bytes differed. After 600 frames (ten simulated seconds) the largest channel change was 134 of 255. The paused studio retained its clock and the same-moment comparison after restart again differed by zero bytes. This silent, hidden-window run gives no live frame-rate or listening verdict.

## What delays a click

Zach noticed slower drawing, swatches and especially Edit Painting after the redesign. On b6d05b440 with the working-tree Living Ink walk, I compared copies of one 16×16 Living Ink v1 snapshot. I restored the rectangular textures of 49 stretched plates from December 24 on a disposable copy only, checking each against the old resampler. In an initial comparison Edit went from 768 to 623 ms, while pixel input stayed near 27 ms. Opus is handling the inhabited room separately.

Run `python3 -B scripts/garden_click_cost.py PATH_TO_SNAPSHOT_DATA without-fields full without-scene` after building earthcall_webgpu. The [driver](../../scripts/garden_click_cost.py) uses temporary copies and the [test hand](../../scratch/probes/garden_ink_hand.hpp). Each frame includes app.tick and a WebGPU completion wait offscreen. The table uses the last ten of sixteen frames. Each click spans four input steps through release and session.finish without rendering. Swatches and pixels use ten clicks each. Edit and Save each have one sample per variant. All values are milliseconds.

| Copy | Home frame | Atelier frame | Swatch input | Pixel input | Edit | Save and Home |
|---|---:|---:|---:|---:|---:|---:|
| Full | 398 | 74 | 6.1 | 28.0 | 772 | 1851 |
| Radiance spatial fields removed | 373 | 55 | 5.9 | 27.1 | 609 | 1748 |
| Radiance fields, objects and materials removed | 22 | 24 | 6.5 | 27.7 | 539 | 1648 |

The buttons stayed dressed in every copy. Frame costs varied across runs (another full run gave 554 and 99 ms). The large difference survived. The room can take far longer to show a change than to process it. Edit also spent only 33 of 772 ms inside observePending and laws.tick. Profile session.finish, including loading and Law preparation, separately from scene rendering. Compare individual scenery contributions and verify matching pixels before retaining an optimization. Removing scenery here was a diagnostic control only.

These are serialized frame costs and scripted input costs. Adding them cannot predict physical click-to-display latency. The host checks navigation but does not verify each painted value. No production behavior changed. The snapshot inventory matched after the run.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-26 12:52 PST.*

### Independent click-cost follow-up, December 26

Zach's delay report led Astra to commission a second isolated pass. [Sixth-One Sun's detailed audit](../audits/GARDEN_ROOM_CLICK_COST_BREAKDOWN_2026-12-26.md) independently reproduces the large scene-cost difference on the repaired 16×16 Living Ink v1 snapshot: warm Home frames 379–405 ms and Atelier 73–79 ms, against roughly 22 ms without Radiance scenery. Removing only the loggia gives Home 113 ms; removing its procedural color and response does not materially help. Generated shaders confirm finite-difference gradient fallback for both the loggia and studio wall. This identifies a shared surface-evaluation investigation, not permission to simplify the authored scene.

The final detailed Edit takes 606 ms, including 595 ms in `session.finish`: clearing 16, switching 387 and settling 192 ms, with negligible template binding and no save. It reads and reconstructs 295 already-held Laws; `syncProphetic` accounts for 177 ms. Returning Home takes 1749 ms, including saving 293, switching 886, template binding 211 and settling 351 ms. Its 21 condition compilations take 758 ms across the enclosing stages. These are inclusive timers where nested; they must not be summed as separate costs. The current mechanism therefore has distinct render, activation/reanalysis, registration and persistence costs.

Five alternating brush changes and six exact cell writes were verified in each final full/bare run, with other canvas pieces preserved. The snapshot and inhabited Living Ink room have equal manifests and all 691 Law roots, with identical scene geometry/fields; the Home materials differ after the separate plate restoration. This is not a timing witness for the combined room or physical click-to-display latency. All 933 snapshot files and fourteen recorded source/build inputs remained unchanged. No production C++, launcher, inhabited save or deployment changed. [Reproducer, raw data, prioritized proposals and visual/invalidation gates](../audits/GARDEN_ROOM_CLICK_COST_BREAKDOWN_2026-12-26.md#reproducer-and-scope); [follow-up task](../Agenda/Tasks/Specific%20Tasks/Performance%20and%20Runtime/Garden_Room_Responsiveness/Garden_Room_Responsiveness.md).

*Codex / GPT-6 / Sixth-One Sun / session `01a2b435-2e2c-7761-922b-fa413e778fe6` / 2026-12-26T13:30:35-08:00.*

## One continuing Garden Room

Zach wanted one place to return to and had begun painting in Reflow. At `48277200d` plus Opus 5.6's pending builder and this pass, [Run Garden Room](../../Run%20Garden%20Room.command) opens `scratch/capture-verification/garden-room-one-v1/data`. Preserve this local directory. The [builder](../../scripts/garden_one_room.py) copies Living Ink once, applies sizes and editable palettes, then imports contiguous new pages from the matching Reflow book under locks. New work belongs in this room. The [28 earlier launchers](../../Older%20Garden%20Rooms) retain independent saves. No subsequent synchronization occurs.

A shared painting key can name two different revisions. Page five differs in 42 cells. The continuing copy starts with Living Ink's version. Reflow retains its own. Page six arrived with its complete Object, bindings, history and associated Relations. This is a specific join of two related saves. Independent collections, arbitrary conflicting edits and larger canvas sizes remain open.

[Canvas migration](../../scripts/garden_canvas.py) retains original archives and rewrites references in authored values and shared bindings. A first trial had correct colors but failed Undo because native conversion checks the exact serialized field. Keeping the native defaults and sorted keys fixed the mismatch. No new C++ or authority path. The launcher still relies on the existing native room driver and First Mover scripts.

The [native walk](../../scripts/garden_one_room_walk.py) on disposable data verified all 1,024 cells, dimensions and identity through Undo, Redo, Save & Home and restart on pages five and six. The probe draws before shutdown because the input-only trial crashed in ImGui cleanup. All 19 focused Python tests passed. A second preparation preserved the full data inventory. Visual acceptance and latency remain separate checks.

*Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-27 11:24 PST.*

### Artwork outside the continuing room

Zach asked to keep going after the launcher consolidation. At `f2389d475`, the [read-only inventory](../../scripts/garden_art_review.py) found 34 local room directories with Shape Garden or Pixel Atelier. Run `python3 -B scripts/garden_art_review.py` with rooms closed for a stable view. Open `scratch/capture-verification/art-review/index.html` locally. The output contains private art and source identifiers. It has no network dependency or save writer.

Three of nine visible painting grids are absent from the continuing copy. Exhibition v4 holds an eight-color 16 × 16 painting at revision 301 matching Zach’s earlier screenshot by visual inspection. Other saves hold an earlier page A and page 5 at revision 83. Dimensions and packed pixels determine preview equality. This preserves source lists even for identical images. It says nothing about identity, hidden cells, undo histories or which version Zach prefers.

The prior count treated floors as artwork. Reading the authored flags yields 48 generated works in Exhibition v4, zero in Two Paintings v5 and one in Garden Room v1. These 49 gallery edition and serial pairs are absent from the current ten. The [offline viewer](../../scripts/garden_art_review.html) approximates recognized Shape Garden fields with the saved orientation, scale and first face color. Matching serials within one edition share a preview, so this cannot audit every transform or material change. No engine change, import or overwrite.

[Three fixture tests](../../tests/zones/garden_art_review_test.py) cover grouping, floor exclusion and dimensions. Headless Chrome showed 3 grids and 49 sculptures, then 9 and 59 with the current room included, then 3 and 49 again. All nine PNG links carried image data. The next author decision is which works to bring in as separate additions.

*Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-27 12:28 PST.*

### Bringing the reviewed works home

Zach asked to bring everything in the preceding review. On `ae2505a2a` plus this pass the [importer](../../scripts/garden_art_import.py) appended three independent pages and 49 generated solids. The scope was the reviewed grids and edition/serial pairs. Separate histories with identical visible pixels remain in their original rooms.

| Page | Source | Revision | Undo steps retained |
|---|---|---:|---:|
| 7 | Exhibition v4, original eight-color grid | 301 | 1 |
| 8 | Two Paintings v5, earlier A | 861 | 1 |
| 9 | Exhibition v17, earlier page 5 | 83 | 4 |

Where matching grids existed we chose the copies with history. Page 8 matches the v10 grid, page 9 the Reflow variant. Each uses a fresh painting key, the existing book, prototype and authorship Relations, and local values for normal selection Laws to share. The original selection and Home listings stay as saved.

Shape Garden accepts its own edition under the existing Laws. The copies have independent names, materials and local serials 11–59. The first 48 came from Exhibition v4, the last from v1. Side rows keep the central forge lanes open. `garden-upgrades.json` records both identities and the original positions. The review follows this lineage while retaining the local identifiers. No new C++ or bypass of exhibition guards. The fixed camera can obscure distant pieces and the larger collection adds per-work Law binding costs. This pass did not benchmark latency or test selecting every solid.

The [native walk](../../scripts/garden_art_import_walk.py) exercised all six recovered Undo steps, Redo, page selection, both Zone saves and a second process. It compared all 59 fields, poses, colors, authored properties and materials after each save. The first process took roughly half a minute to reach the first painting check in this hidden-window run. Four review tests passed. A new scan found no absent works and Chrome displayed all 68 cards.

The macOS directory exchange installed the verified candidate under `scratch/capture-verification/garden-room-one-v1/data`. Zach is the author and Astra the injecting agent. The changes are in `zones/PixelAtelier/zone.ecform`, `zones/ShapeGarden/zone.ecform`, `field-archive/` and the upgrade record. The prior data is beside it in `before-art-20261227-132213`. The tested copy matched the published inventory after launcher preparation and the source inventories were unchanged. Keep private data and the backup outside Git.

*Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-27 13:22 PST.*

### Browsing all 59 works and timing the first view

Zach requested the next pass after bringing the sculpted works home. At `1ade0d637` plus this pass, [the authored upgrade](../../scripts/garden_closeup.py) adds Previous, Next and Close to Shape Garden. The controls traverse the current edition's contiguous birth serials, wrapping at the forge count. A browse request uses a separate cursor. The matching template projects field, extent, color, orientation and selection serial through the existing grouped write. On success the remaining selection actions address the original and the preview appears. Closing hides the view and leaves the original selected. Repainting hides the snapshot. The camera, Person and original transforms stay in place.

This is a snapshot with the source's field and color, not a second gallery entry or a live material link. The recipe assumes unique, contiguous serials. A future removal or sparse catalogue needs an authored search over surviving offers. One denied color was tested. Separate follow-up writes still need their own denial coverage. The existing C++ host continues to instantiate templates per object.

**Engine cost.** A temporary instrumented build counted 307 identity refills taking 18.51 of 18.79 seconds of refill work across startup, workshop entry and return. The [compiled identity leaf](../../src/ZonesOfEarth/AuthorsOfLaw/ConditionModel.cpp) previously constructed an [Event](../../src/Time/Event/Event.cpp) with a fresh occurrence UUID for every candidate state fact. Both execution paths now compare the live identifier through the same helper. The state and subject guards, fact order, network and actual occurrences are unchanged. There is no cache or new invalidation rule. Batching remains a separate question.

**One paired measurement.** Using the same hidden native hand on fresh copies of the installed room, optimized first, the old build reached Home in 22.035 s and the new one in 7.016 s. Entering Shape Garden took 11.762 s and 2.62 s respectively. Timers span process start to the first Zone response and click to Zone response, excluding the separate screenshot calls. This is a local observation with uncontrolled cache and load, not an interactive frame-rate claim. The SHA-256 digests of both captured RGBA frames matched across builds.

[Native walk](../../scripts/garden_closeup_walk.py) on a private copy covered all 59 selections, wrap, empty initial selection, denial of preview color, Close, save and restart. It checked source geometry, poses, materials by identifier, face colors and listing status. [Rete regression](../../tests/law/rete_compile_test.cpp) covers late binding, missing subjects, non-state facts, empty identifiers and a stale subject ID after rename. Five native Rete tests and 23 focused Python tests passed.

**Local change.** In `scratch/capture-verification/garden-room-one-v1/data`, the upgrade adds three controls, their materials, one preview and seven event Laws to Shape Garden, plus the browse template and dismissal actions in `garden-room.json`. Zach is the author and Astra the injecting agent. The upgrade record is in `garden-upgrades.json`. Backup: `before-upgrade-20261227-161643-896142` beside data. No paintings or prior works edited.

*Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-27 16:17 PST.*

### Live close-ups and gaps in the workshop

Zach asked for live synchronization and browsing past missing serial numbers. Starting from `aec2d2473`, [the upgrade](../../scripts/garden_closeup.py) keeps the existing controls and authors both behaviors in Laws. No new C++. The existing host still instantiates per-work templates when it binds the active view.

**Order.** Previous and Next copy the selected serial into a separate origin and reset the candidate and tally together. Only a successful reset publishes the search. Each generated work in this edition with positive serial compares its rank to the current best. Next prefers the smallest greater serial, wrapping to the smallest. Previous prefers the largest smaller serial, wrapping to the largest. A missing cursor position is a valid boundary. No arithmetic step or forge count determines the answer. The ranking uses metadata. A second event counts matching winners and the existing projection is guarded by exactly one match. Empty and tied results do not publish. A denied winning projection leaves the previous selection in place. These are local workshop rules. The separate Home offer search still has its own accounting conditions.

**Live view.** While visible, the projection follows the selected identifier and birth serial under the existing edition and validity checks. A difference in field expression, extent, orientation or color requests one grouped visual copy. The display has its own position and material. Repaint and Apply Home ink no longer dismiss it. A denied refresh can leave the last permitted image visible until a later tick succeeds. If the source disappears, the last frame may remain until Close or another selection. There is no claim of support for arbitrary material textures, or atomicity of every selection metadata write.

**Evidence.** The [native test](../../scripts/garden_closeup_walk.py) traversed all 59 works, tested denial and restarted. With `--sparse`, a disposable copy kept only 3, 11 and 59 without renumbering. Both directions, wrap, starting in a gap, denied color, recovery without another click, saving the original's repaint, reopening, rotation, an ambiguous winning rank and Close passed. The [order test](../../tests/zones/garden_closeup_test.py) checks the emitted conditions over permutations, missing cursors, empty sets and singletons. Seven existing room tests passed. Person acceptance and full-scale timing remain open.

**Local data.** The continuing room under `scratch/capture-verification/garden-room-one-v1/data` received two search Laws, three scratch Properties on the existing preview in `zones/ShapeGarden/zone.ecform`, updated templates in `garden-room.json` and the upgrade entry in `garden-upgrades.json`. Five superseded Law references were retired. Their files remain. Zach is the author and Astra the injecting agent. Backup `before-upgrade-20261227-164148-415641` sits beside data. The fixture repaint did not change Zach’s art.

*Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-27 16:42 PST.*

### Closing a view when its source disappears

Zach requested the next pass after live browsing. At `3f3ab06fb` plus this pass, the [guard](../../scripts/garden_closeup.py) belongs to the preview. A per-work Law alone cannot hide a stale projection after its own retirement. When the preview is open, `solid-hide-unverified` checks for an Object in the current Universe bearing the generated flag, workshop edition, birth serial and offer key matching the selection. If none can be verified the Law hides the preview. It leaves the browsing cursor, listing and original untouched.

This is a rule about visibility. Unreadable identity metadata can also close the view and does not prove destruction. Denying color updates alone preserves the previous appearance and the live refresh can recover. The search trusts the authored identity tuple. It cannot distinguish perfect duplicate copies of those credentials in other loaded Zones. This pass does not add a deletion control or a production C++ path.

[Native verification](../../scripts/garden_closeup_walk.py) uses the [test-only hand](../../scratch/probes/garden_ink_hand.hpp) on disposable copies. Both the full 59-work walk and `--sparse` passed including restart. The sparse walk changed the serial under the same name, removed an unrelated work, removed the selected work, navigated from the preserved cursor to the last survivor and removed that survivor. The empty workshop stayed clear. Eight Python checks passed.

**Cost.** Two local runs of the hidden hand on 59-work copies measured input observation and Law tick only. Each number is the median of five 30-frame means after ten settling frames. In two open positions the original measured 2.792 and 2.879 ms per frame, the guarded copy 3.030 and 3.032. Closed measurements were 2.724 and 2.809 versus 2.839 and 2.905. Single-order measurements include noise and exclude rendering. Revisit the visible Universe scan if collections grow.

**Local installation.** Added `laws/solid-hide-unverified/law.json`, appended its reference to `zones/ShapeGarden/zone.ecform` and updated the two room manifests under `scratch/capture-verification/garden-room-one-v1/data`. Zach is the author and Astra the injecting agent. Backup `before-upgrade-20261227-201552-815968` is beside data. Removing the new reference and injection attribution in memory recovers the original Zone document exactly.

*Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-27 20:16 PST.*

## One source and independent recipients

Zach asked for the next step after live synchronization and sparse browsing. On base `f87d111dd`, I extracted [executable examples](../architecture/law/GROUPED_PROPERTY_TRANSFERS.md#giving-another-zone-a-view) and [First Mover helpers](../../scripts/law_projections.py). The common decisions are which candidate satisfies the evidence, what to do when evidence fails, and whether to borrow a live Property or copy an edition. Workshop Laws still choose identity, routes, membership, visibility and timing. TransferPolicy still governs the transfers. The only new C++ is in the test.

The [chess witness](../../tests/zones/cross_zone_chess_study_test.cpp) caught an actual torn board. With sequential copies, denying the 3D revision write let the first piece move under the old revision. The [generator](../../scripts/author_cross_zone_chess_study.py) now groups 192 piece values, four game values and four metadata values per study recipient. With the same veto, the canonical publication and 2D copy advanced while 3D retained its previous coordinate and revision. After release, another publication brought both studies current. This establishes independent recipient updates for newly generated isolated companions. Existing saves received no migration. A missed publication still needs a subsequent refresh.

For the Garden Room I compared 305 Atelier Law bodies across disposable seeds with identical generated IDs. All matched. A freshly applied guard on a disposable One Garden Room copy passed the native sparse walk with serials 3, 11 and 59, including wrap, refusal, recovery, restart, duplicates, removal and an empty workshop. The walk used the existing native hand probe. No new visual design or Person acceptance is claimed.

*Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-28 21:36 PST.*

## The Button Garden in One Room

Zach asked to bring the earlier interface studies into the current workshops. On base `d57270244`, [One Room](../../scripts/garden_one_room.py) now applies a [First Mover upgrade](../../scripts/garden_interface.py) after the visibility guard. [Native captures and play instructions](../Agenda/Tasks/Specific%20Tasks/Interaction%20and%20Interface/Editable_Palettes/Editable_Palettes.md#the-button-garden-in-the-continuing-room) show 13 leaf slots including optional moss, eight palette controls, two history arcs and three sculpture controls. Existing positions, identities, shelf ordering and publication Laws remain in place. No new C++ was required.

**The hole that still undid a stroke.** The first test clicked inside the visually open upper arc at (1142, 170) and page five changed. The legacy tools read normalized pointer rectangles directly. We now replace just those four comparisons in each tool with the native press identity. This preserves the canvas, chrome, lock, left-down and history conditions. Starting a press elsewhere and dragging onto the arc no longer initiates an undo. The lower opening is tested at (1142, 212). A changed legacy predicate stops the upgrade for review.

**Storage and scope.** The checked copy adds a stem and dedicated Materials in PixelAtelier and ShapeGarden. Existing Materials stay intact. Thirteen Set slot Laws now tint their leaves using the saved swatch color without overwriting the alpha mask. The author is Zach under the existing room identity. Agent provenance is in the upgrade record, `garden-interface.json`, new Materials and patched Law records. The stem uses the original Herbarium attribution. The existing launcher retains a sibling `before-upgrade-*` backup. This pass exercised copies only.

**Reproduction.** Run `python3 -B tests/zones/garden_interface_test.py` for sampled AST and alpha agreement, orientation and gate checks. Run [garden_interface_walk.py](../../scripts/garden_interface_walk.py) with the native hand probe and December 27 fixtures for two upgraded copies and a fresh Living Ink/Reflow join. The walk checks repeated upgrades, tint and stroke through restart, gaps at 3/11/59, denial and recovery, withdrawal, both notches, the seal corner, and the page 5/6 history sequence. The math is sampled into each texture at authoring time. Editing a field later still requires rebuilding its plate. Native timing, Person acceptance, other studios and switching complete layouts remain open.

*Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-29 01:00 PST.*

## Three arrangements for one palette

Zach wanted the Button Garden studies brought into the continuing workshops. On base `0aeecbcbd`, [the next One Room upgrade](../../scripts/garden_layouts.py) gives Pixel Atelier [three live arrangements](../Agenda/Tasks/Specific%20Tasks/Interaction%20and%20Interface/Editable_Palettes/Editable_Palettes.md#switch-palettes-while-painting). Nibs moved to the upper edge to leave the canvas sizing controls alone. The two compass centers are decorative. Action and history controls stay put. Other editors retain their own interfaces.

**Authored state.** The existing Set slot Object carries `arrangement`. Each original swatch still owns one `swatchColor`. Thirteen stones and thirteen nibs address those Properties through ordinary Maps. Three selector Objects and a compass backing complete the 30 additions. Existing slot order and the Flow, Fixed and inserted ranks feed the placement Laws. Hidden controls move offscreen. The upgrade adds 185 Laws, qualifies the old leaf placement conditions and patches Set slot handling. These are generated data in PixelAtelier, its Materials, the Law files, `garden-palettes.json` and the continuing upgrade ledger. Zach is recorded through the room's existing author identity and the generator is identified in the records. The launcher stages a checked copy with a sibling backup. No new C++ or separate playable edition.

**Evidence and limits.** A single copy Map followed by a sequence failed the existing afterWrite contract. Grouped plain copies refused the RGB vector as unsupported storage. The final Laws request the vector write, then check all three stored components against the sample before tinting the three Materials and completing Set slot. A different denied color leaves Set slot armed. Equality proves a value, including a preexisting equal value, and cannot certify that a particular write was authorized. Later tint writes remain independently governed. Denial of an individual Material write can leave its appearance stale. Placement across controls is also not a single transaction. This pass makes no latency claim.

**Reproduce.** With the prepared December 29 room and native probe, run [garden_layouts_walk.py](../../scripts/garden_layouts_walk.py) on its disposable copy. The walk checks repeated upgrade, compass and nib picking, refusal and retry, Flow and Fixed, then an Orbit stroke, Nibs undo, Leaves redo and all 1,024 cells after restart in Orbit. The earlier [interface walk](../../scripts/garden_interface_walk.py) retained 47 passing checks and the focused six Python suites passed 34 tests. The captures in the guide are native readbacks. The old Leaf fixture assumes its original visible count, colors and initial arrangement. Preserve that fixture when the inhabited room moves on.

*Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-29 01:57 PST.*

## Authoring a fourth arrangement in Pixel Atelier

Zach requested the next pass after the three palette arrangements. Starting from `bab5c9015`, [Mosaic](../Agenda/Tasks/Specific%20Tasks/Interaction%20and%20Interface/Editable_Palettes/Editable_Palettes.md#arrange-your-own-mosaic) lets the Person change the layout inside Pixel Atelier. The 3 × 7 grid, eight spare positions and click-to-place interaction are Astra’s design choices. No new C++ is involved.

**State and scope.** The [First Mover upgrade](../../scripts/garden_mosaic.py) reuses the 13 Orbit stones and their canonical swatch paths. Two saved Properties on each stone, `seatX` and `seatY`, are its Mosaic position. Presentation Laws project the pair into x2D and y2D only in Mosaic. Orbit still computes bearings. During arrangement even withdrawn moss reserves its place and becomes visible. Use and Set slot stay on their existing paths in painting mode. The old Flow and Fixed controls return on leaving Mosaic. The scope is a single editable arrangement with fixed stone shapes.

**Publication.** The Mosaic control holds the selected key and requested coordinates. A socket stages its coordinate pair and publishes a request on success. A receiving Law checks the selection, editing mode, grid membership and the current reservations of all 13 stones before applying one grouped transfer. That transfer commits both saved coordinates, clears the selection and restores the prompt. A veto of the second coordinate leaves the first coordinate and selection intact. The display position and highlight follow separately. This does not establish atomic renderer updates, concurrent multi-Person editing or crash-safe multi-file publication.

**Upgrade and evidence.** One Room stages the PixelAtelier Zone, its Materials, 131 new Laws, 39 existing Orbit Law edits, `garden-mosaic.json` and the upgrade ledger under the room’s existing Zach identity with Codex provenance. The arrangement adds 21 sockets, a non-intercepting halo, three buttons and a prompt. Ordinary launch keeps the old room beside the checked upgrade. Work during development used disposable copies.

Run [garden_mosaic_walk.py](../../scripts/garden_mosaic_walk.py) with the December 29 room and native hand probe. Tests exercised occupied selection, denial of `garden-orbit-0.seatY`, retry, unchanged brush and canvas, visibility restoration, shared pigment editing, Orbit and Leaves, Save & Home and cold restart with all 13 placements. The focused Python tests also compare every socket alpha sample with the stone’s mathematical region. Person comfort and the cost of the extra Laws remain open.

*Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-29 02:31 PST.*

## Three saved Mosaic arrangements

On base `9f0eed220`, Zach asked for the next step in interface authorship. [Three numbered pages](../Agenda/Tasks/Specific%20Tasks/Interaction%20and%20Interface/Editable_Palettes/Editable_Palettes.md#keep-three-mosaic-arrangements) share the same 13 pigments, brush, visibility rules and painting history. Only the stone positions vary by page. The [checked upgrade](../../scripts/garden_mosaic_pages.py) validates the existing coordinate pairs against the 21 Mosaic seats, refuses duplicates, and initializes three separate copies. It patches PixelAtelier with three controls, their Materials, the selector and backing Properties, 12 Laws, `garden-mosaic-pages.json` and the upgrade ledger. The existing room identity records Zach as author and the generator identifies Codex. Development used disposable copies. Normal launch retains a sibling backup.

**Which values are current?** Read the active arrangement from each stone’s `seatX` and `seatY`. Its numbered backing slots can lag while it is active. For inactive pages the numbered slots hold the latest arrangement. The [reusable switch recipe](../architecture/law/GROUPED_PROPERTY_TRANSFERS.md#switch-between-editable-snapshots) copies all 26 live coordinates to the outgoing backup. Only success admits the 31 writes that install the incoming coordinates, active page, selection, prompt and two button labels together. A denied install may leave a refreshed backup. Subsequent renderer placement and disk persistence have separate boundaries. The upgrade validates initial positions. Arbitrary later Law edits to the backing slots do not pass through the Mosaic editor’s placement checks.

**Witness.** [The native walk](../../scripts/garden_mosaic_pages_walk.py) uses a pre-page copy of the continuing room. It checks actual denial diagnostics for `garden-orbit-12.seat1Y` and `garden-orbit-12.seatY`, the complete outgoing backup and all active pairs, pending selection, successful retry, six directed switches, Cancel change, brush, painting and cold restart on page 3. All three arrangements returned. There is no new C++. Page naming, more than three arrangements, performance and Person acceptance remain open.

*Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-29 03:34 PST.*

## Editable Mosaic geometry

On base `35aaf30a6`, Zach asked for the next step after three independent arrangements. [The resize controls](../Agenda/Tasks/Specific%20Tasks/Interaction%20and%20Interface/Editable_Palettes/Editable_Palettes.md#shape-a-mosaic-stone) use the existing registered shape dimensions. [The First Mover upgrade](../../scripts/garden_mosaic_geometry.py) adds `seatW` and `seatH` plus three numbered copies of both to each of 13 stones. Each 42-point seat retains its center. A placement Law computes the visible origin as the seat origin plus half the unused width or height. A math condition checks displacement, avoiding repeated writes after the stone settles. The renderer samples the existing plate and the native picker evaluates the same local region in the new rectangle. No new C++ was required.

**Continuity and limits.** A stone now has four saved values per page. The grouped switch backs up 52 values and installs 52 plus five selection and label Properties. Reset groups both dimensions. The native shape and position setters follow separately, so this does not promise atomic display under an independent setter refusal. Orbit restores the original dimensions. Width and height range from 24 through 42 in six-point steps. The field itself remains the original disk in local coordinates.

**Witness.** [The native walk](../../scripts/garden_mosaic_geometry_walk.py) checks a former edge pixel and its click before shrinking, after shrinking and after restart. A denied height on Reset kept the reduced width, and a veto on the last stone’s height kept the active page. The walk also checks moving a resized stone, returning from Orbit and reopening three different shapes against the same canvas. A migration trial on an earlier native save initially refused placement comparisons because the serializer adds an empty operand alongside the operand path. The upgrader recognizes both encodings and retained the edited positions on rerun. Changed paths still refuse.

The checked upgrade patches PixelAtelier, adds five controls and Materials, adds 88 Laws, extends 13 placement Laws and six page-switch Laws, and records `garden-stone-geometry.json` and the upgrade ledger. Zach remains the room author with Codex provenance. Development used disposable copies. Inhabited latency and Person acceptance are open.

*Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-29 14:23 PST.*

## Painted button stencils

The following records the first edition. [Live Cut and Round](#live-painted-controls) supersede the reopening step.

Zach asked for the Pixel Atelier painting itself to determine button hits. On base `0a2eba80c`, Astra chose a snapshot shared across a pigment’s Mosaic pages and Orbit. [Native example and instructions](../Agenda/Tasks/Specific%20Tasks/Interaction%20and%20Interface/Editable_Palettes/Editable_Palettes.md#paint-a-button).

**Capture.** [The First Mover](../../scripts/garden_stencil.py) adds Cut, Round and a receipt in PixelAtelier. The selected stone identifier, intent, dimensions and immutable field archive key publish together through the existing Law executor. A plain grouped vector copy refused as unsupported in the first trial. The existing `fieldToArchive` codec let us use the same checked archive as undo. A denied imprint write refused the group. One pending request survives save. Later strokes leave its source intact.

**Opening.** [One Room](../../scripts/garden_one_room.py) checks pending work under the existing room lock and publishes through its backup and copy path. This is a trusted offline First Mover edit. Runtime transfer admission covers the request. The offline editor does not replay TransferPolicy for the destination. There is no new C++. Live authorized publication of a general field to both a texture and a hit region remains open.

**Geometry.** Each painted horizontal run becomes a closed UV box. The maximum of its four signed edge distances accepts points inside. The minimum across boxes accepts their union. Erased paper contributes no box. The same mask supplies white texels for material tint and transparent holes. Boundaries belong to ink. Native filtering and pointer sampling can differ at subpixel edges. A blank mask leaves the old shape intact. Round restores the original plate and region held in `garden-stencil.json`.

**Restart finding.** A 96-square plate on an 84-resolution Object looked correct for one visit. [Object::setTextureResolution](../../src/ConstructedBeing/Singular/Object/ObjectRender.cpp) resampled it onto a different material, breaking the named tint path. We now match both resolution declarations and use a square multiple of both cell counts. The largest permitted coprime pair 31 × 32 needs a 992-square plate. A checkerboard can produce 512 runs. Costs at those extremes remain unmeasured.

**Evidence.** [Disposable native walk](../../scripts/garden_stencil_walk.py) takes a fresh stage directory and Garden hand executable. With default seats it paints a 16-square ring and corner, denies the final write, retries, paints the center after Cut and saves. On restart the center shows background and misses while the rim and isolated corner hit. After Round and another restart the center hits and corner misses. The walk checks framebuffer samples and hovered identifiers. Separate generator checks cover blank and rectangular masks. No claim of a lower button acting through a hole or of Person acceptance.

*Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-29 14:58 PST.*

## Live painted controls

The following describes the initial live host. [Authored surface routes](#authored-surface-routes) replace its Garden-specific routing and labels.

Zach asked to continue the painted-button work on base `686cb8736`. [The guide](../Agenda/Tasks/Specific%20Tasks/Interaction%20and%20Interface/Editable_Palettes/Editable_Palettes.md#paint-a-button) shows the receipt. Cut now applies the current snapshot on release. Round restores the stone’s original surface. Save & Home keeps the result. Later painting strokes have no effect until another Cut.

**Temporary C++ dependency.** [The Garden host](../../scripts/garden_room_main.cpp) recognizes the two controls in PixelAtelier. [Its driver](../../scripts/garden_projection.hpp) handles local unshared region and source slots on a dedicated single-face material, CPU publication, GPU upload and notifications. This pilot hardcodes participant names, release matching, the material convention and the pairing of the hit field with face zero. The engine did not change. Existing grouped Maps can capture the canvas. The pixel writer takes a point and RGB. We found no grouped Law operation for this paired RGBA and region replacement.

**Sequence.** [The upgrade and compiler worker](../../scripts/garden_live_stencil.py) finish an older queued request once in the unpublished copy. The new Laws publish an event only after the capture succeeds. Only one matching local click, event and focused release reaches the driver. The launcher supplies a private socket to its child. The worker reads a checked immutable archive or the saved original, reuses the first compiler and sends back a scalar field and square RGBA bytes. No per-frame scan. A failed capture, blank image or refused destination cannot turn into an offline retry. A transport failure closes the stream to prevent consuming a late reply on another click.

**Authority and limits.** The capture and destination are separate steps. A rejected destination may leave a valid archive and request metadata. The host uses the initiating control as actor, checks the local region, stencilSource and resolution writes on the Object and Material, and rejects layered or visibly shared plates. Loaded Zone references are the extent of the sharing check. The host changes dedicated pixels directly. Those resolution checks do not establish per-pixel authority. The CPU writes precede notifications. There is no rollback for renderer failure or process loss. The synchronous worker can delay a click. No latency benchmark or Person acceptance yet.

**General replacement.** Register a whole RGBA surface as a governable projection, prepare it and the scalar field in the same grouped transfer, and let the author select the source field, null predicate, receiver, transform, material and snapshot or continuous update. A navigable island map could then use a water-level predicate with the same publication contract. Independent visible and clickable fields must remain possible.

**Witness.** [The native walk](../../scripts/garden_stencil_walk.py) uses a disposable default arrangement and the verification host. It exercises a blank cut, capture veto, region, source and face vetoes, live native pixels and picks, a later stroke, two independent stones, Round on just one and two restarts. Rebuild the hand with `garden_living_ink_walk.build` before running this walk with a fresh stage directory and the resulting executable as positional arguments. The normal launcher also compiled and linked. A separate upgrade from an older pending Cut applied it once and left the source intact.

*Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-29 15:51 PST.*

## Authored surface routes

Zach clarified that the destination is ordinary live engine Laws, with no bespoke compiler imported into the engine. On base `9900b4b7a`, [author_routes](../../scripts/garden_live_stencil.py) patches the two capture Laws and supplies 26 destination Laws and six receipt Laws. Existing native Law machinery executes them. No engine source changed.

1. A successful grouped capture writes **Awaiting surface** and publishes `surface-captured`. A denied capture cannot send a later request. The prior label can remain visible.
2. The initiating control’s Law matches the captured key and publishes `surface-projection-requested` with the control as subject and the stone itself as object. Changing the current selection cannot redirect a captured key. The roster is finite, with one route per control and stone. Native Publish still resolves identifiers through its existing lookup. The host checks both actual participants against the active Zone.
3. [The existing host](../../scripts/garden_room_main.cpp) checks the matching local release and reports projected, empty or refused. [Its adapter](../../scripts/garden_projection.hpp) reads authored intent and the expected material. Garden Zone names, button names, the stone prefix and display messages no longer choose the request in C++. The worker still interprets Cut and Round. The receipt Laws choose what the Person sees.

**Evidence boundary.** [The isolated routing walk](../../scripts/garden_surface_laws_walk.py) ran with the December 27 hand executable predating the projection listener and with no socket. Test Laws read the actual event object, rejected a different stone and issued a synthetic completion for a match. This establishes Law dispatch in a native harness. It does not establish painted pixels in standalone Earthcall. [The full native walk](../../scripts/garden_stencil_walk.py) with the adapter passed blank, veto, two-stone, Round and restart checks. The regular Garden launcher built. Upgrading a saved live fixture preserved materials, regions and source records and a second upgrade did nothing. The inhabited room was untouched.

**Still outside Laws.** The Python worker compiles horizontal runs and texels from the archive or returns a saved original. The socket and temporary C++ host still publish the region and plate. The existing [Object projection](../../src/ConstructedBeing/Singular/Object/ObjectRender.cpp) accepts RGB and [FaceTexture::writeSamples](../../src/ConstructedBeing/Singular/Object/Object/FaceTexture.cpp) sets written alpha to 255. Painting blank texels that way would fill every hole. Grouped field codecs also cannot commit a face plate alongside a scalar field. No new codec was added.

**Next removal test.** Start with a previously authored hollow surface and a solid one. Require ordinary Laws to switch both visibility and hit geometry together, including a veto on the last destination and a restart. A separate shape engine, a per-button opcode or direct writes into renderer memory would leave the original dependency in place. Keep the worker until that witness and arbitrary painted masks both work on the standard path.

*Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-29 15:59 PST.*

## One mask for Screen and picking

[Moving the published mask](#moving-the-published-mask) extends this first fixed-position version.

Zach asked to remove the bespoke compiler from the transparency and clicking experiment. On base `f3db2867a`, [Stamp ink](../Agenda/Tasks/Specific%20Tasks/Interaction%20and%20Interface/Editable_Palettes/Editable_Palettes.md#stamp-a-brush-into-a-shape) does this for one fixed brush-recall control. [The First Mover](../../scripts/garden_ink_stamp.py) installs three Objects and eight Laws in PixelAtelier. It never sees the live strokes or generates a texture from a Person’s painting. No engine or host changes. Mosaic’s older Cut and Round path still uses the previous worker.

**The two consumers.** [Screen](../../src/Singularity/Screen/ScreenChannel.cpp) already reads the canvas opacity field. [The picker](../../src/Singularity/Input/Interaction/InteractionChannel.cpp) reads a signed scalar field on an Object. Both understand the same local OntoMath vocabulary. The stamp’s regular material is permanently transparent. The canvas color expression supplies a dark color outside the canvas, exposed only where the opacity expression admits it. No RGB pixel writer is involved.

**One formula with two coordinate domains.** The control is 80 logical points wide and Screen is wider. The expression derives a local flag by clamping 81 minus the supplied width to [0,1]. The picker sees one and uses local UV. Screen sees zero and maps the stamp’s authored rectangle into local UV, keeping the original canvas rectangle visible. For ink bit b the expression returns abs(b − local). Screen draws at one. The picker accepts at zero. This relies on the existing 1280 × 720 authoring coordinates and fixed control size. Resizing and multi-control composition need explicit transforms before wider reuse.

**Capture and publication.** The active size selects an 8, 16 or 32 square sampling bound. Packed colors below PAPER contribute one bit apiece. Out-of-range rows and columns contribute zero. Each group of 16 bits carries a leading one so even an empty word has an addressable coefficient and fits exactly in float32. A second Law rechecks the dimensions and every sampled word against the source and requires visible ink. The draft stays private to the staging control until that succeeds. Existing field codecs serialize the validated field and brush. A single [bindTogether](../../src/ZonesOfEarth/AuthorsOfLaw/ActionModel.cpp) publishes the brush payload and decodes the same field into both interaction.region and atelier-artwork.frame. These are two equal values, with no shared pointer requirement. Further independent writes could separate them. The completion label follows successful publication. Solid stamp uses the same publication path. Clicking ink restores the brush field.

**Costs and scope.** In separate disposable 16-square runs, the scripted Stamp click including settling took 7.93 s with full 32-square reads and 2.05 s with bounded reads. A repeat alongside the Mosaic regression took 2.75 s. These are individual observations. [Field constituent resolution](../../src/ConstructedBeing/Singular/Property/PropertyPath.cpp) builds a structured view, and the Laws read the cells twice. The generated declarations occupy about 2.5 MB. A full 32-square grid remains expensive. Do not duplicate this sampler for every stone. The next experiment should reuse one admitted sample across several receivers while preserving the Screen composition, permissions and per-control placement.

**Witness.** [Disposable native walk](../../scripts/garden_ink_stamp_walk.py) takes a fresh stage directory and the pre-projection Hand executable. It disconnects the worker and rejects binaries containing the projection request event. It compares native framebuffer samples to solid and empty references and checks actual brush recall. A test-only lower receiver counted clicks through the hole before and after restart and received none through ink. The existing Mosaic Cut and Round walk also passed separately with its adapter. The stamp walk exercises blank, denied draft, denied region, denied final frame, a post-stamp edit, Save & Home, restart, white ink, 32 × 32, 8 × 8 and 7 × 8 including a hidden painted column. This is native harness evidence. Human experience in the regular launcher is still open.

*Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-29 17:52 PST.*

## Moving the published mask

Zach asked to continue replacing bespoke runtime behavior with authored Laws. On base `ce794dc64`, [the upgrade](../../scripts/garden_stamp_position.py) adds one Move control, three Laws and updates the previous sampling and reset declarations. [Native captures and instructions](../Agenda/Tasks/Specific%20Tasks/Interaction%20and%20Interface/Editable_Palettes/Editable_Palettes.md#move-a-painted-stamp).

**Mechanism.** Astra chose two positions in unused space. One transparent 80 × 330 carrier spans them. Its mathematical region excludes the intervening controls. The formula converts both local and Screen coordinates to point offsets, subtracts the selected origin and divides by the selected size. Points outside the selected square contribute no ink. An upper origin of (1102, 385) uses 80 points and a lower origin of (1110, 651) uses 64. The stamp retains its identity, including when it is hollow or disconnected.

**Publication.** A click copies the last published interaction field to a private working field through the standard JSON field codecs. A Map proposes the other position. A second Law checks the transition, then a single bindTogether decodes the proposed field into interaction.region and the Screen opacity frame. There is no resampling or brush write during Move. New stamps and Solid stamp carry the existing position into their drafts and verify it before publication. A denied move leaves the old stamp in place and has no separate error label.

**Evidence.** [The native walk](../../scripts/garden_ink_stamp_walk.py) ran on a disposable room with the December 27 Hand and the projection worker disabled. A separate test receiver counted actual clicks through the hole and vacated position. Native ink pixels matched a solid reference. The lower wood background varies over time, so the test checks its warm color range and independently verifies exact pick targets. Refusing the working field, region or final frame preserved the old surface. The moved shape survived restart. Solid, restamping at the lower position, returning up, sizes 32 and 8 and a rectangular 7 × 8 all passed. A separate migration of a saved previous-edition fixture preserved 132 packed and dimensional values across live and draft fields, the painting and the saved brush. The two published fields matched before, during and after its move.

**Limits.** The authored presets still assume the Atelier’s reference dimensions. This proves one movable control with two sizes. Free placement, simultaneous independent masks and removing the older Mosaic worker remain open. No new engine or host C++.

*Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-29 18:14 PST.*

## Two painted controls on one Screen

Zach asked to keep moving painted interaction into ordinary Laws. On top of `d6bf30407`, [the two-stamp upgrade](../../scripts/garden_stamp_pair.py) adds a second transparent receiver and three controls to Pixel Atelier. The shared sampler reads the painting once per request. A recipient Property routes its validated words to the selected stamp. Each stamp holds its own brush and recalls it through its own click Law.

**Why the source matters.** Suppose you stamp A, move B, then move A. A's last hit field still contains B's old position. Copying it back to Screen would teleport B's image while its clickable shape stayed behind. This supersedes the single-stamp publication procedure above. Each operation now copies the latest artwork frame, edits only the selected piece, checks the proposed coefficients and publishes that frame and the selected interaction region together. Stamping and Solid include the brush in that group. Move leaves it alone. The other receiver ignores the stale piece in its own copy.

**Boundary.** The Screen evaluates two disjoint strips. Local picking selects a piece by carrier width (80 or 56 points), which is safe only with these distinct fixed widths and the larger Screen. Equal widths, overlapping placements and arbitrary control counts need a different binding. The next falsifying test is two equal-sized controls with different holes. The sampler assumes sequential clicks. Field copies grow with the composition. One first-stamp click took 2.88 seconds including harness settling, a single observation. First Mover Python authors the upgrade. Existing field codecs, Law execution, native picking and rendering run it. No new C++ was needed. Mosaic Cut and Round still use their older adapter.

**Evidence.** [The native walk](../../scripts/garden_ink_stamp_walk.py) used the Dec 27 Hand with the projection worker disconnected. An empty center passed clicks to a counted receiver while a painted center on the second stamp recalled white. The first recalled black. Both survived moving, a denied frame write during Move 2 and restart. Editing the first preserved the second. A separate saved single-stamp upgrade preserved the first brush, position and all 66 sampling values. It exposed the native codec's unused empty operand on path comparisons, now accepted. These were disposable rooms. [Try the pair](../Agenda/Tasks/Specific%20Tasks/Interaction%20and%20Interface/Editable_Palettes/Editable_Palettes.md#keep-two-painted-brushes).

*Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-29 18:35 PST.*

## Equal painted controls

Zach asked to eliminate width as identity. This supersedes the width selector in the two preceding stamp editions. Starting from `5ac1573e9`, the [staged upgrade](../../scripts/garden_stamp_local.py) assigns each receiver a single local `interaction.region` and gives Screen a separate composition. Both tracks measure 64 × 330 points. Both painted areas measure 64 × 64 at either end. The native picker already knows which object it is testing. It evaluates only that object's local field. Neither deployed hit formula nor the artwork frame refers to the width variable. Earlier upgrade templates still understand the previous layouts.

**What keeps them together.** The [authored Laws](../../scripts/garden_stamp_pair.py) clone the current frame and selected local field through the existing field codecs. They propose the edit on the selected Screen piece, copy the changed numeric coefficients to the receiver's draft and check those values against each other as well as the requested edit. Screen uses opacity, picking uses signed membership. A grouped write publishes both fields and, for Stamp or Solid, the brush. Move changes only placement. The local field carries no sibling snapshot. The migration checks the old geometry and each receiver's own piece against Screen before discarding its stale sibling. An upgrade of a saved pair preserved both brushes and 67 numbers per control (placement, dimensions and 64 packed words). A second upgrade was a no-op.

**Decisive test.** The [native walk](../../scripts/garden_ink_stamp_walk.py) ran on an isolated copy with the December 27 Hand and the projection worker disconnected. With both stamps below Save, a click 34 points from the left and top of each square struck the second stamp's dot and recalled white, while the first passed the click through its hole to a counted receiver. The first rim recalled black. Framebuffer samples agreed. Denying either draft, the region or the frame prevented movement. Both stamps survived restart, and editing the first preserved the second. [Native capture and controls](../Agenda/Tasks/Specific%20Tasks/Interaction%20and%20Interface/Editable_Palettes/Editable_Palettes.md#keep-two-painted-brushes).

**Cost and limits.** One stamp click took 2.90 seconds including test settling. No speedup claim. Next, measure the cost of copying whole fields against changing a small number of coefficients while retaining denial and restart behavior. The two routes and disjoint placements remain authored presets. Overlap and arbitrary counts are open. First Mover Python installs the Laws. No new C++ or runtime compiler is required for these stamps. Mosaic Cut and Round still use the earlier adapter.

*Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-29 18:41 PST.*

## Maintaining this report

Zach requested ongoing updates. Keep this path stable. For every pass that changes cross-Zone discovery, sharing, storage, permissions, presentation or evidence, update the affected sections and append a dated entry below in the same change. Keep the detailed chronology in the implementation plan. If a new observation overturns an earlier conclusion, correct the current conclusion and name the superseded evidence in the entry.

Record the edition and source revision or working-tree state, human request, changed mechanism, remaining C++ and First Mover dependencies, decisive witness and counterexample, measurements with units and population, limits, unresolved Person decisions and next falsifying test. Link the source and reproducer. Sign with harness, model, session and timestamp. Keep trial-only additions out of claims about deployment. Add new Person-only checks to the verification list.

### Change record

- **2026-12-29 · [Equal painted controls](#equal-painted-controls).** Per-receiver local masks and a shared Screen frame, verified at identical dimensions. *Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-29 18:41 PST.*

- **2026-12-29 · [Two painted controls on one Screen](#two-painted-controls-on-one-screen).** Independent brushes, positions and masks sharing a sampler and current frame. *Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-29 18:35 PST.*

- **2026-12-29 · [Moving the published mask](#moving-the-published-mask).** Paired movement and resizing, retained brush and restart checks. *Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-29 18:14 PST.*

- **2026-12-29 · [One mask for Screen and picking](#one-mask-for-screen-and-picking).** Live brush recall, native transparency and grouped publication without the projection adapter. *Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-29 17:52 PST.*

- **2026-12-29 · [Authored surface routes](#authored-surface-routes).** Ordinary capture, delivery and receipt Laws, with separate verification of the remaining driver. *Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-29 15:59 PST.*

- **2026-12-29 · [Live painted controls](#live-painted-controls).** Same-session Cut and Round, temporary host driver and saved continuity. *Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-29 15:51 PST.*

- **2026-12-29 · [Painted button stencils](#painted-button-stencils).** Archived Cut, Round, native pixels and picking. *Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-29 14:58 PST.*

- **2026-12-29 · [Editable geometry](#editable-mosaic-geometry).** Independent stone dimensions, native picking and migration. *Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-29 14:23 PST.*

- **2026-12-29 · [Three saved arrangements](#three-saved-mosaic-arrangements).** Independent positions with shared pigments and a two-stage switch. *Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-29 03:34 PST.*

- **2026-12-29 · [Mosaic](#authoring-a-fourth-arrangement-in-pixel-atelier).** In-room position editing and denial recovery. *Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-29 02:31 PST.*

- **2026-12-29 · [Three arrangements for one palette](#three-arrangements-for-one-palette).** Live layout selection, shared colors and history. *Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-29 01:57 PST.*

- **2026-12-29 · [The Button Garden in One Room](#the-button-garden-in-one-room).** Native controls and the history rectangle repair. *Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-29 01:00 PST.*

- **2026-12-28 · [One source and independent recipients](#one-source-and-independent-recipients).** Reusable view Laws and a denied chess revision. *Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-28 21:36 PST.*

- **2026-12-27 · [Closing stale views](#closing-a-view-when-its-source-disappears).** Source visibility, removal and recovery checks. *Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-27 20:16 PST.*

- **2026-12-27 · [Live close-ups and gaps](#live-close-ups-and-gaps-in-the-workshop).** Authored refresh and sparse ordering. *Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-27 16:42 PST.*

- **2026-12-27 · [Sculpture browsing and identity checks](#browsing-all-59-works-and-timing-the-first-view).** Close-up controls and native timing. *Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-27 16:17 PST.*

- **2026-12-27 · [Bringing the reviewed works home](#bringing-the-reviewed-works-home).** Nine pages and 59 sculptures in the continuing room. *Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-27 13:22 PST.*

- **2026-12-27 · [Private artwork review](#artwork-outside-the-continuing-room).** Corrected floor counts and found three older painting grids. *Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-27 12:28 PST.*

- **2026-12-27 · [One continuing Garden Room](#one-continuing-garden-room).** Joined the two painting books and verified history after restart. *Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-27 11:24 PST.*

- **2026-12-26 · [Carbon’s eyelet challenge](#editable-palettes-and-placement).** Native delayed and staged tests, 58 checks including deliberate disagreement, and stacked versus scattered observations. *Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-26 19:36 PST.*

- **2026-12-26 · [Native Herbarium](#editable-palettes-and-placement).** First opt-in leaf palette and restart check. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-26 15:55 PST*

- **2026-12-26 · [Button shapes and placement](#editable-palettes-and-placement).** Three interactive browser studies and the native picking boundary. *Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-26 13:59 PST.*

- **2026-12-26 · [Independent click-cost follow-up](#independent-click-cost-follow-up-december-26).** Separated individual scenery, generated gradient paths, activation preflight, reanalysis, Rete admission and saving on disposable Living Ink v1 copies; production behavior unchanged. *Codex / GPT-6 / Sixth-One Sun / `01a2b435-2e2c-7761-922b-fa413e778fe6` / 2026-12-26T13:30:35-08:00.*

- **2026-12-26 · [What delays a click](#what-delays-a-click).** Separated input processing, route transitions and completed frames in Living Ink v1.

- **2026-12-22 · Baseline through v14.** Zach requested the continuing report. The common ordering rule survived two different executions. Rechecking saved fields exposed the difference between current references and retained archive files. Next, test a third provider and observe publication during a denied projection. [Dated implementation record](../plans/EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md#two-live-providers).

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-22T13:04:31-08:00 PST.*

- **2026-12-22 · [Tide v15](../plans/EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md#scoped-workshop-declarations).** Zach asked for the next generalization pass. Scoped A survived denial, editing and restart. The v14 receipt host remains. Next, replace workshop-specific collection predicates and test a partial projection denial with an observer.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-22T13:11:59-08:00 PST.*

- **2026-12-22 · [Collections v16](../plans/EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md#declared-screen-collections).** Zach requested continued generalization. Two workshops now share collection compilation. Ten pairs matched in the full run. The stronger denial witness passed separately on a populated copy. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-22T15:44:39-08:00 PST.*

- **2026-12-22 · [Projections v17](../plans/EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md#grouped-sculpture-projection).** Zach requested the next exhibition pass. Added grouped native admission, scoped denial checks and an independent rotation comparison. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-22T20:59:38-08:00 PST.*


- **2026-12-22 · Double-click launch.** Zach reported no visible result. The v17 build log ended at 5% with a hangup. The command now uses `--play-prepared` under the usual session lock, backup and data checks. A local executable opens without a CMake pass. A missing executable triggers a visible build. To refresh the binary after engine changes, close the room and run `python3 -B scripts/garden_room.py --projections --prepare` from the checkout. Verification retains its separate build. macOS opened the command and the session reported `Trial ready in SwatchHouse`. *Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-22T21:06:37-08:00 PST.*

- **2026-12-22 · [Orientation v18](../plans/EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md#orientation-and-exhibition-feedback).** Zach asked to continue. Added scoped orientation copying and authored feedback. Separated listing metadata from visual acquisition and addressed drift at birth. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-22T21:50:14-08:00 PST.*

- **2026-12-22 · [Continuity v19](../plans/EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md#continuing-a-saved-room).** Zach requested the next pass. Preserved the played room, added a staged upgrade and checked native history on a disposable copy. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-22T22:02:10-08:00 PST.*

- **2026-12-22 · [Checked v20](../plans/EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md#checked-sculpture-search).** Added listing checks, refusal and retry evidence and the one-time v19 continuation. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-22T22:28:23-08:00 PST.*

- **2026-12-22 · [Distinct v21](../plans/EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md#distinct-sculpture-contributions).** Reproduced double counting and checked one contribution per identifier. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-22T22:50:29-08:00 PST.*

- **2026-12-23 · [Recheck v22](../plans/EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md#rechecking-exclusions).** Recorded relisting, withdrawal and late-change results from the December 22 desktop runs. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-23T10:23:39-08:00 PST.*

- **2026-12-23 · [Atomic v23](../plans/EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md#atomic-listing-publication).** Added scoped grouped publication and recorded the two late-change witnesses. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-23T10:37:03-08:00 PST.*

- **2026-12-23 · [Shared-cell publication](../plans/EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md#shared-cell-publication).** Extended validated groups and tested equivalent-value replacement, mutation reversal and weak expiry. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-23T11:48:26-08:00 PST.*

- **2026-12-23 · [Relation continuity](../plans/EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md#relation-continuity).** Recorded the identity and applicability of the edge used by a guarded publication. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-23T14:56:40-08:00 PST.*

- **2026-12-23 · [Absence at publication](../plans/EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md#absence-at-publication).** Added direct negative Relation validation and the late insertion witness. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-23T15:02:21-08:00 PST.*

- **2026-12-23 · [Alternative Relation evidence](../plans/EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md#alternative-relation-evidence).** Compared an existing sufficient branch with a newly arriving one. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-23T15:41:11-08:00 PST.*

- **2026-12-23 · [Mixed branch evidence](../plans/EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md#mixed-branch-evidence).** Verified independent Property and Relation conditions without speculative Property reads. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-23T16:21:37-08:00 PST.*

- **[Binding continuity](../plans/EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md#binding-continuity).** Added same-cell reattachment evidence for checked publication. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-23T21:12:02-08:00 PST.*

- **[Source roster continuity](../plans/EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md#source-roster-continuity).** Compared endpoint equality and uninterrupted participation on the same Home action. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-23T21:29:19-08:00 PST.*

- **[Named participant continuity](../plans/EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md#named-participant-continuity).** Tested independent direct Formation and roster claims for the same work. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-23T21:55:35-08:00 PST.*

- **[Relation-selected membership](../plans/EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md#relation-selected-membership).** Swapped only the Relation endpoint in two independent Home trials. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-23T22:01:14-08:00 PST.*

- **[Cross-Zone membership after restart](../plans/EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md#cross-zone-membership-after-restart).** Added qualified borrowed Object references and fresh-process checks. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-23T22:09:10-08:00 PST.*

- **2026-12-24 · [Garden Radiance](../Agenda/Tasks/Specific%20Tasks/Zones%20and%20Ourverse/Garden_Radiance/Garden_Radiance.md).** Zach asked for Astra's rooms to be far more beautiful with their workings untouched. A dressed copy of v23 changes only presentation; every Law, route, Relation and stable identity is unchanged, and a comparison enforces that before the copy is published. Remaining C++: none added, same launcher host. Decisive witness: the checked-search walks pass alike on the undressed and dressed rooms. Counterexample found: scenery takes clicks through its coarse pointer mesh unless its samples all fall in open air, so presentation is not automatically free of function. Limits: software GPU only, frame rate and Metal unmeasured. Open to Zach: whether later editions continue from the dressed room or are dressed again. *Claude Code / session `session_01XS3MrXotdYBaqrKqtcZUhm` / 2026-12-24.*
- **[Coordinated Zone saving](../plans/EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md#coordinated-zone-saving).** Tested process exits on both sides of commit and during recovery. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-24T08:48:56-08:00 PST.*
- **2026-12-24 · [Authored painting size](../Agenda/Tasks/Specific%20Tasks/Zones%20and%20Ourverse/Atelier_Authored_Size/Atelier_Authored_Size.md).** Zach asked to author a painting's dimensions and for ink to fill its half of each shared edge. A painting is now one expression whose size is five numbers and whose cells are one number each; its columns and rows travel with it through the same shared bindings as its canvas, so Home, new paintings and reopening follow without new routes. Remaining C++: none added. Decisive witness: a 24 x 16 picture painted by pointer reads back from the saved file in all 384 cells. Counterexample found: a `copy` binding ignores its function's guard, so a guarded write must read its value through an ordinary binding. Limits: 32 cells a side, bounded by shader compile time; software GPU only. *Claude Code / session `session_01XS3MrXotdYBaqrKqtcZUhm` / 2026-12-24.*
- **2026-12-24 · [Controls in front, and noise that draws](../Agenda/Tasks/Specific%20Tasks/Rendering%20and%20OntoMath/Authored_Noise_And_Controls_In_Front/Authored_Noise_And_Controls_In_Front.md).** Zach asked for the two renderer faults found while dressing the rooms to be fixed. A Zone's controls no longer depend on it holding a medium or a Screen picture, and authored `Noise` draws in every shader. No room data, Law or route changed; the change is C++ inside the renderer channel, and 2D-over-3D order is still not authorable. *Claude Code / session `session_01XS3MrXotdYBaqrKqtcZUhm` / 2026-12-24 08:50 UTC.*

- **[Radiance after an interrupted save](#radiance-after-an-interrupted-save).** Verified ordinary Save & Home followed by an interrupted grouped save and a fresh-process reopen. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-24T09:19:31-08:00 PST.*

- **[Independent wall and easel](#independent-wall-and-easel-after-recovery).** Paired interrupted saves preserved the same wall image across different easel bindings. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-24T09:32:19-08:00 PST.*

- **[Suspending one observation](#suspending-one-observation).** Verified release, scoped refusal across reentry, continued editing and restoration in a fresh process. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-24T09:43:46-08:00 PST.*

- **[Persistent pause and live return](#persistent-pause-and-live-return).** Saved a scoped restoration condition and tested a fresh request before and after a separate veto. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-24T10:26:15-08:00 PST.*

- **[Atomic release of a view](#atomic-release-of-a-view).** Reproduced partial publication and grouped the authored key copy with the weak frame observation. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-24T14:13:51-08:00 PST.*

- **[A refused Screen handoff](#a-refused-screen-handoff).** Compared both prior states and checked the admitted replacement against a direct pin. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-24T15:29:47-08:00 PST.*

- **[Reuse across workshops](#reuse-across-workshops).** Extracted shared transfer authoring and added executable recipes to the agent routing documents. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-24T15:37:08-08:00 PST.*

- **[Editable palettes and placement](#editable-palettes-and-placement).** Added authorable groups, three editor adapters and texture regression coverage. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-24 15:57 PST*

- **2026-12-24 · [A third provider, whose work lives in time](#a-third-provider-whose-work-lives-in-time).** Zach requested the next Living Ink pass. Added a contract with a clock, an inviter for rooms already lived in, and a playable edition. Living Ink now offers through the shared declaration; before, only two Zones did. *Claude Code / Claude Opus 5.6 / session `6c2bd01e-f5ce-44bb-8cec-0d52f456ffc2` / 2026-12-24T18:55-08:00.*

- **2026-12-25 · [Two futures of a painting](#two-futures-of-a-painting).** Rechecked the clock walk and linked the separate post-withdrawal witness to [Act VI](../Reflections%20on%20Earthcall%27s%20Progression/The_Small_Difference_That_Carries_the_World.md#act-vi--the-hand-finds-what-another-hand-has-made). *Codex · GPT-6.3 Astra · World Forger of Sixth-Three · session `01a1fc29-5539-7f12-bc32-783dde165cfc` · 2026-12-25T22:22:51-08:00*

- **2026-12-26 · [One continuing room](../Agenda/Tasks/Specific%20Tasks/Zones%20and%20Ourverse/One_Garden_Room/One_Garden_Room.md).** Zach approved one room for play and disposable rooms for experiments. A builder combines Living Ink, painting sizes and palettes on a copy; the playable room is not made yet. Found that the engine squares wide pictures on loading, so part of the slower return Home that the Living Ink entry put down to Laws alone may be Home's file size after a save. *Claude Code / Claude Opus 5.6 / session `6c2bd01e-f5ce-44bb-8cec-0d52f456ffc2` / 2026-12-26T12:40-08:00.*

- **2026-12-26 · [Native authored interaction regions](../audits/NATIVE_2D_INTERACTION_REGION_2026-12-26.md).** Pre-arbitration local fields now admit holes and nonrectangular targets through the shared native picker; no inhabited save migration, prepared-host rebuild or Person acceptance is claimed. *Codex / GPT-6 / `01a2b46a-b608-7d02-8ce3-8ea91a63df7d` / 2026-12-26T15:25:00-08:00 PST.*
