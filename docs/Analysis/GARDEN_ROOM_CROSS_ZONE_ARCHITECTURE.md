# What generalizes across Earthcall’s workshops?

**Living technical report · Garden Room through Collections v16 · 22 December 2026**

**Finding.** Pixel Atelier and Shape Garden can both supply newly created works to one Home. They share a rule for *which work comes next*. They still use different means to find works, verify a change and display the result. Pixel Atelier and Tide Studio now use one compiler for two independently ordered collections. Both use A and B. Home can restore the correct A even after the workshop unlists it. Integrating an unfamiliar kind of work still requires someone who knows the workshop’s vocabulary to write the connection.

**Consequence for a painter.** Unlisting a painting stops new selections through the rotation. A wall already following that painting can still show the very next stroke, even after a restart. This is the most important observable difference between the trial’s behavior and a possible human understanding of “withdraw.”

Zach commissioned a digital Home where people can create, exhibit, return and continue across existing Zones while authority relations develop. He asked that earlier work survive, that new C++ dependencies be disclosed, and that this analysis continue across passes. His distinction between authored jurisdiction and mere identity of a referent governs the conclusions below. The implementation choices and proposed tests are the contributors’ work. The trial makes no permanent decision for a Person about who may keep looking.

[Mechanisms](#what-home-actually-receives) · [Selection](#one-ordering-rule-two-executions) · [Authority](#who-may-keep-looking) · [Storage and cost](#what-history-costs) · [Evidence](#evidence-and-reproduction) · [Declared collections](#declaring-collections) · [Update procedure](#maintaining-this-report)

| Scope | Current boundary |
|---|---|
| Source | Main checkout on `sync-from-earthcall-main`. v14 through v16 inspected as working changes over `c2cabd665`. Earlier checkpoints include `3d2d49705` and `fdb453ed3`. |
| Runtime | Separate macOS WebGPU trial via [Run Garden Room Collections.command](../../Run%20Garden%20Room%20Collections.command). No inference about an installed app, a shared network session or a Person’s acceptance. |
| Data | The launcher seeds `scratch/capture-verification/garden-room-exhibition-v16/data`. The prepared room imported earlier v5 artwork. Reopening an edition preserves it. Later work in other rooms does not automatically follow. |
| C++ | v14 through v16 added walkthrough code only. It still depends on earlier engine extensions and the temporary C++ trial host. The First Mover writes workshop-specific data in Python. |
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

A Singular participating in several Zones, two Singulars sharing a Property cell, and two values that currently compare equal are three different facts. The [Zone removal regression](../../tests/law/zone_switch_invalidation_test.cpp) concerns participation. The [nested field regression](../../tests/singularity/property_memory_access_test.cpp) concerns whether a write reaches the underlying mathematical value. The [two-provider walkthrough](../../scratch/probes/garden_room_walk.hpp#L328) checks both identity and representation. None alone establishes all three facts.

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

The [weak Map resolver](../../src/ZonesOfEarth/AuthorsOfLaw/ActionModel.cpp#L1442) interprets the special source spelling. The first directed role supplies one Zone. The workshop’s own Formation must then supply an unambiguous current member. The final segment names a whole dynamic Property. The Map asks to borrow the source and write the destination. The role’s spelling carries no permission. This mechanism needs neither a canvas stored on the Relation nor an inherited Relation kind. It also does not make arbitrary Property paths into graph queries. See the [two-role restrictions](../plans/RELATION_BOUND_LAW_PARTICIPANTS_SPEC_2026-12-14.md#the-workshop-chooses-the-original).

Three kinds of discovery now coexist.

1. **At first seed**, [screen_offers](../../scripts/garden_room.py) reads explicit declarations on invited Relations. It validates the contract, role, key, member and field tag, then generates controls and Laws. The seven-choice limit belongs to this layout. The mechanism has no ambient search over everyone’s saves.
2. **During a session**, newly created paintings inherit a listing Property. A collection Law finds candidates by book, status, key and page. No new per-painting Law is required.
3. **For generated solids**, the [trial host](../../scripts/garden_room_main.cpp#L196) binds templates to unambiguous generated identifiers for the foreground view. Each solid can then enter or leave rotation. The host already knows which workshop supplies those templates.

This distinction is observable in the prepared v14 manifest. Its `offerProviders` contains DawnStudy and PixelAtelier. ShapeGarden enters through `source`, `predicate` and `templates`. Counting that array would miss one live provider and count one static provider as live.

### Presentation and containment

[Session::open](../../scripts/garden_room_main.cpp#L279) holds designated Zone closures and calls `switchTo` to present the start view. The v15 manifest holds atelier-presentation, PixelAtelier, DawnStudy and TideStudio. The host still uses the foreground Zone for click routing, target lookup and template binding. Active participation, foreground input, availability of a loaded source and Person containment must be recorded separately.

Zach’s [containment and ordering decision](../plans/ZONES_AS_MATHEMATICAL_BOUNDS_PLAN_2026-09-23.md#author-correction-on-containment-and-active-ordering-2026-11-25) makes the distinction precise. A coordinate can be measured in a frame. Which Property represents a Person’s location and which bounds constitute membership are authored or constitutional choices. A view change supplies no proof that a Person crossed such a bound. The room demonstrates cooperation despite the remaining foreground dependency. It does not close the active-Zone ordering project.

## One ordering rule, two executions

Let $E$ be the eligible works for one route, $r(x)$ a stable numeric rank and $c$ its cursor. Choose the lexicographic minimum

$$
    \operatorname*{arg\,min}_{x\in E}
    \left(\mathbf{1}[r(x) \le c],\ r(x)\right).
$$

A rank above the cursor wins over any rank at or below it. Within either group the lowest rank wins. With ranks 2, 4, 6 and cursor 4, the answer is 6. With cursor 6 the answer is 2. Remove 4 and the cycle becomes 6, 2, 6.

**Why order independence holds.** After one successful comparison the accumulator contains the best candidate seen so far. At each subsequent step retaining it or replacing it with a smaller pair preserves that invariant. With fixed eligibility, unique ranks, stable reads and admitted writes the final result is independent of visitation order. Equal ranks leave identity unresolved by this proof. A policy change during traversal, denied improvement or concurrent mutation also falls outside it. The test covers all 24 permutations of four ranks at 12 cursor positions. These are 288 predicate cases, not 288 desktop runs.

| Input to [rotation_candidate](../../scripts/garden_room.py#L34) | Painting | Sculpture |
|---|---|---|
| Eligible members | Originals of the selected book with a nonempty key and listing | Generated works of the correct edition with a field, matching identifier, listing and validated serial |
| Rank | Page | Plain `offerOrder` checked against `gallery.serial` |
| Cursor | Last confirmed live page | Existing exhibit serial copied into the search origin |
| How the search runs | An event triggers an Everyone sweep when the painting frame is empty | **Next solid** triggers candidate Laws bound by the host |
| Improvement | Group page and key into a candidate for later borrowing | Group best rank, serial, identifier and listing into the selection |
| Empty result | No candidate for **Hang next** | Preserve the current exhibit, including an empty plinth |

**A consequential asymmetry.** Painting discovery stages a proposal. The actual click rechecks listing before a new borrow. Once confirmed, the pin can restore by its own key. The sculpture sweep writes each improvement into selection state. A later Law projects the visual fields. A group protects one improvement. It supplies no general guarantee of one publication for the entire sweep. Another observer could distinguish these algorithms by observing intermediate changes. Test this before attaching expensive or irreversible effects to candidate changes.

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

The [listings walkthrough](../../scratch/probes/garden_room_walk.hpp#L384) observes the first outcome, including equality with the original’s cell and the new mathematical color. The easel reports “Home follows this painting” from authored intent and selection. It cannot certify that a particular human is looking. Whether to let a painter choose among all three outcomes remains open. Authorship, permission to observe a Property and consent to actuate a Person’s body remain separate.

## Where a successful action can still fail

**Selection.** In the earlier denial experiment, blocking B’s third undo slot while switching from A let the remaining transfers proceed. The picture could look correct while undo targeted the wrong original. In the inspected v14 seed, `atelier-choose-A` groups 22 transfers. Nineteen shared slots cover canvas, revision, eight undo/redo steps, their eight availability flags and listing state. The other three copy key, page and caption.

[compileTogether](../../src/ZonesOfEarth/AuthorsOfLaw/ActionModel.cpp#L622) resolves supported whole slots, checks access, validates overlap and types, stages conversions and checks the access policy revision. In the single-threaded tick it commits before notifying observers. The grouped path excludes weak Map sources and the special Relation source syntax. It covers synchronous admission failures for supported transfers. A whole creation sequence, event cascade, disk checkpoint or four-field display is a larger operation.

**Confirmation.** [afterWrite](../../src/ZonesOfEarth/AuthorsOfLaw/ActionModel.cpp#L774) lets a guarded continuation depend on an actual write. The [host receipt](../../scripts/garden_room_main.cpp#L373) correlates the click’s arrival, issuing Law, request occurrence, confirming Law and actor. For a source-side receipt it also checks a unique selected actor and the resulting cell. Schema 4 compares the candidate occurrence with the accepted marker. A repeated event name, an unrelated successful writer, a matching final value or a Law reaching its action would each be weaker evidence.

**Durability.** A workshop save, navigation and Home save happen in stages. A successful first save can coexist with a failed second save. Preserve retry information and check which request survived reopening. The [rename experiments](../plans/RELATION_BOUND_LAW_PARTICIPANTS_SPEC_2026-12-14.md#which-request-crossed-the-rename) distinguish interruptions around publication. They establish neither a transaction across all roots nor recovery of every outstanding intent. The sculpture route has no equivalent per-borrow painting receipt.

**Regression to keep.** Denying the second sculpture’s serial write produced an access-denied trace, preserved the first sculpture’s identifier, serial and four displayed Properties, and left the painting pinned. Retrying after removal of the denial selected the second sculpture. A separate denial of a visual component *after* selection would test a different boundary. Treat that as open.

## What history costs

Zach’s request for many paintings exposed two distinct costs. A blank history slot could consume the same representation as a populated painting. Later, even saved history that nobody viewed could require constructing a mathematical expression tree at load.

- **v10** allocated a compact placeholder for an unused step.
- **v10.1** retained populated history as tagged field JSON. In the [bounded decoder experiment](../plans/EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md#on-demand-history-decoding), the median for 1,000 cumulative records fell from 14.496 s to 3.005 s. The process decoded ten at a time from pre-parsed JSON. That experiment says nothing directly about 1,000 concurrently resident originals or interactive latency. Escaped strings increased the ten-painting Zone file by 187,620 bytes.
- **v10.2 onward** stores compressed payloads separately. A populated slot holds the 73 ASCII bytes of `field-z1:` and a lowercase SHA-256 digest, before serialization overhead. The four-byte length and zlib stream live under `data/field-archive`. The [storage driver](../../src/Singularity/Storage/SaveSystem.cpp#L691) limits decoded fields to 16 MiB, publishes without overwriting an existing name and verifies the bytes before handing back the reference. Identical content can share a file. The digest checks content. It grants no access and conceals no plaintext from someone with file access.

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
| [Ordering and seed checks](../../tests/zones/garden_room_offers_test.py) | Seven tests passed through v16, including permutation checks and malformed offer cases. | The Python predicate evaluator is a separate implementation of a small condition subset. |
| [Tide v15 walkthrough](../../scripts/garden_room.py#L1255) | The full run matched ten Home view pairs. A focused follow-up denied the tide borrow and changed the field after unlisting across three processes. | This tests live continuation for one invited field. No new GPU backend or universal permission claim. |
| [Full v14 walkthrough](../../scripts/garden_room.py#L1263) | Ten pairs of Home views matched byte for byte. The run included history faults, restart, pinning, listing, navigation and checkpoint interruptions. | It does not run every older trial branch. In particular, the listings branch replaces the v12-only live branch. |
| [Focused provider check](../../scratch/probes/garden_room_walk.hpp#L328) | The later three-process denial check passed on blank and populated copies. Both logs contain the denied serial write. | The two workshops use separate routes. No cross-provider transaction was attempted. |
| [Withdrawal and subsequent edit](../../scratch/probes/garden_room_walk.hpp#L384) | The original and wall shared the cell after restart. The later painted square appeared at Home. | This is evidence of behavior. The Person still decides which behavior is appropriate. |

From a configured main checkout on macOS, follow the [build guide](../BUILD_AND_ENVIRONMENT.md). These commands use disposable verification roots. The native ones require a desktop session. Use the directories printed by each run, never an inhabited data home, for fault injection.

```sh
python3 -B tests/zones/garden_room_offers_test.py
python3 -B scripts/garden_room.py --providers --verify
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

The screen-vector-v2 declaration provides field, caption, key, Boolean availability Property, workshop label, return control and continuation. Only live continuation is supported. The First Mover still invites the workshop explicitly. The Python compiler gained a contract branch, while the C++ host and engine gained no Tide dispatch. Current layout permits three workshop doors and seven named choices, with one scoped offer per workshop. A provider supplies a vector field in the shared frame. This establishes reuse across differently named fields and controls within one medium. It does not demonstrate arbitrary presentation types or discovery of new Zones after launch.

Availability gates the choice and acquisition request. A retained pin can attempt a fresh borrow without relisting. The [native test](../../scratch/probes/garden_room_walk.hpp#L296) denied the Tide borrow while Pixel Atelier A remained selectable, then hung Tide, unlisted it and changed the sea. Home changed and the new image matched byte for byte on reopen. After removal, the unlisted route stayed unavailable. Relisting restored it. The six Python tests include provider reordering, token collisions and unsupported declarations. These observations do not prove revocation or atomicity if eligibility changes during dispatch.

**Experiment proposed at v15.** Introduce a provider with different local names, an overlapping key and an alternate representation. Let it declare the source Relation, eligibility, scoped identity, ranking, presentation operation and lifetime of its offer. Home supplies compatible display capabilities and an authored ordering preference. Keep the artist’s choice about continuing observation separate from the representation format.

1. Use two workshops with the same local key. Reorder enumeration and change focus without changing the intended participants. A valid scoped choice should survive. A genuinely ambiguous choice should refuse.
2. Withdraw after discovery but before acquisition. Then withdraw after acceptance, change the original and restart. Record the behavior for each authored continuation policy.
3. Deny a component after candidate selection. Observe intermediate publications and verify whether Home can expose a mixed work or an incorrect success marker.
4. Add the third provider without editing Home’s dispatch or teaching the engine a domain noun. A new modality may still require a disclosed hardware channel. Record exactly what changed.

Living Instrument is a useful first pressure test because color can inform a musical gesture without transferring permission to sound. A chess study is a second test because a published position, annotations and authority to advance a game have distinct lifetimes. See the [expansion plan](../plans/EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md#expand-the-connected-set). Neither integration is established by v14.

## Declaring collections

The decisive question for v16 was whether Home could choose a second workshop’s next work without a second selection algorithm. The [seed reader](../../scripts/garden_room.py#L715) follows a directed `offers-collection` Relation from an invited Zone to its local selector. The [compiler](../../scripts/garden_room.py#L766) substitutes the declared Property names into selection, acquisition, confirmation and restoration Laws.

| Role | Pixel Atelier | Tide Studio |
|---|---|---|
| Selector | `atelier-artwork` | `tide-almanac` |
| Scope and membership | `book`, `isPainting` | `series`, `isStudy` |
| Availability | `listedAtHome` | `published` |
| Local key and rank | `paintingKey`, `page` | `plate`, `sequence` |
| Live field | `canvas` | `horizon` |
| Home action | Hang next | Next tide |

Each workshop has its own cursor. The wall stores one local key together with a pin mode that identifies the route. Pixel retains its earlier spelling. Tide uses a Zone suffix. Dusk (A, 20) precedes Frost (B, 10) in the file. Frost wins the first selection. After displaying painting A, the next tide is Dusk. The older Hang tide control still selects the separate Ebb/Flow work.

**Failure witness.** The [three-launch walkthrough](../../scratch/probes/garden_room_walk.hpp#L237) checks actual Property cell identity. On a populated copy it denied the Tide pin Law a weak borrow of Dusk’s horizon. The wall cell, Home file modification time and both cursors (10 and 1) stayed unchanged. Painting A could still hang. After removing the denial, Dusk could hang. Unlisting it left the accepted pin able to borrow again on restart. Taking it down made the next selection skip it. A file timestamp alone cannot establish crash safety.

**Boundary.** Each invited Zone can declare one `ascending-live-vector-v1` collection. The seed checks distinct scopes, typed selector slots, positive finite unique ranks, unique local keys, Boolean listing and a vector field. The provider authors the ranks. The compiler fixes the ordering algorithm, selector slots, single-field operation and continuation behavior. Invitation and control placement remain in Python. Runtime additions to known collections can participate. Arbitrary new providers and duplicate ranks introduced after seeding need further work. With P independent sweeps over S subjects an empty wall can require O(P × S) visits. No timing gain was measured.

**Next experiment.** Shape Garden currently projects four fields through its own templates. Deny one field after selecting a work and observe every publication, the cursor and the saved pin. Require either the complete previous projection or the complete new one before sharing this mechanism with more Zones.

## Maintaining this report

Zach requested ongoing updates. Keep this path stable. For every pass that changes cross-Zone discovery, sharing, storage, permissions, presentation or evidence, update the affected sections and append a dated entry below in the same change. Keep the detailed chronology in the implementation plan. If a new observation overturns an earlier conclusion, correct the current conclusion and name the superseded evidence in the entry.

Record the edition and source revision or working-tree state, human request, changed mechanism, remaining C++ and First Mover dependencies, decisive witness and counterexample, measurements with units and population, limits, unresolved Person decisions and next falsifying test. Link the source and reproducer. Sign with harness, model, session and timestamp. Keep trial-only additions out of claims about deployment. Add new Person-only checks to the verification list.

### Change record

- **2026-12-22 · Baseline through v14.** Zach requested the continuing report. The common ordering rule survived two different executions. Rechecking saved fields exposed the difference between current references and retained archive files. Next, test a third provider and observe publication during a denied projection. [Dated implementation record](../plans/EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md#two-live-providers).

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-22T13:04:31-08:00 PST.*

- **2026-12-22 · [Tide v15](../plans/EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md#scoped-workshop-declarations).** Zach asked for the next generalization pass. Scoped A survived denial, editing and restart. The v14 receipt host remains. Next, replace workshop-specific collection predicates and test a partial projection denial with an observer.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-22T13:11:59-08:00 PST.*

- **2026-12-22 · [Collections v16](../plans/EARLY_DIGITAL_HOME_ACROSS_COOPERATING_ZONES_2026-12-11.md#declared-screen-collections).** Zach requested continued generalization. Two workshops now share collection compilation. Ten pairs matched in the full run. The stronger denial witness passed separately on a populated copy. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-22T15:44:39-08:00 PST.*
