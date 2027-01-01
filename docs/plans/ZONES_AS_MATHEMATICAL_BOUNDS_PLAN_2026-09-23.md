# Zones as Mathematical Bounds

*Claude Opus 5.5 · session `b0dcb70f-a02a-4081-8589-0aae3ab30551` · 2026-09-23.*

## 0. Origin — what Zach said, what is mine

Zach, 2026-09-23, while reviewing the interaction work:

> "The paradigm of 'Zones being purely discrete 3D/2D instances' is outdated … 'Currently
> located Zone' assumes a game-like paradigm where the main unit/semantics are in whole 3D
> worlds or 2D files, and the Person just happens to switch between them … EArthcall is a
> channel for reality, and that means *Person's currently located zone* must be decoupled from
> *whether a Zone is active* — you may want to have the states of another Zone changing and
> running even when you aren't present in it. I plan to move to a richer Ontomath based model
> of continuous bounds and also discrete dimensions (if needed)."

Then: *"let's pivot and work on implementing the full vision of zones-as-mathematical-bounds
instead of 'one 3d world/object collection here, another there, another there'."*

His three decisions (same day):

1. **Dimensional Zone.** The shared space is a Zone, *"a Dimensional Zone which basically
   represents an entire continuum of a dimension upon which values could be had (like 1D, 2D,
   3D space)."*
2. **Ownership is a Relation.** *"Ownership is already a Relation, not merely an arbitrary
   position in a bound."* Where a being is and who holds it must never be conflated.
3. **`running` is authored**, and today's behavior is the default.

The manifesto already says this (`EarthcallOurverse.md` §Zone, ll. 277–293):
- *"fields that host shared existence"*;
- *"Any field or spectrum can be modeled into a Zone if needed, even Condition bounds"*;
- *"Zones can exist inside other zones. Zones can also overlap … Multiple zones that share a
  field can have the field itself be a Zone."*

The mechanisms below — axes bound to property paths, extents reusing the `Zone` condition's
satisfaction semantics, the rung order — are mine.

## Author correction on containment and active ordering, 2026-11-25

**Implementation continuation:** [Authored active-Zone ordering and bounds-derived containment](AUTHORED_ACTIVE_ZONE_ORDERING_AND_CONTAINMENT_IMPLEMENTATION_PLAN_2026-11-25.md) expands this correction into phases, source seams, data/authority contracts, and verification gates. That plan governs migration where the earlier rungs below still assume one selected coordinate root or an automatic containment-to-activity policy.

Zach clarified after the Confluence Court permission audit that priority structures and ordering are authorable and concern the active Zones. A Person's containment is determined by whether the Person's Properties corresponding to a Zone's constituted dimensions satisfy that Zone's bounds. Containment can include several Zones simultaneously. The ontology has no privileged single containing Zone selected by the engine.

Zach explicitly permits hardcoded fields to carry this containment state. Such fields represent the result of evaluating the authored bounds against the relevant Properties. They must remain Law-readable as derived state, with dependencies and invalidation covering the input Properties, dimension bindings, bounds, coordinate transformations, and Zone lifetime. Their storage representation grants no additional authority to choose a containing Zone or an ordering.

Activity and containment are distinct facts. Authored priority structures order the applicable active Zones for the operation being considered. Vector order, mounting order, storage residence, viewport selection, and a deepest-Zone projection cannot supply an implicit precedence. Existing Laws, Relations, and Formations are the authoring vocabulary for that structure. Zach has specified its authorability and subject. Concrete precedence rules and conflict outcomes still need to be authored.

The old `switchTo` paradigm is retired as the intended way to determine which Zones contain a Person. This supersedes the earlier Rung 2 proposal to turn `switchTo` into “move the Person.” An authored change to the Person's relevant Properties changes containment through the bounds evaluation. Presentation selection and storage custody have their own meanings.

**Current implementation gap.** `ZoneManager::residenceOf(Person)` still returns `_zones[_currentIndex]`, and `locate` uses that residence to choose a dimensional root. `ActiveZones::primaryZone()` returns the first vector entry. TransferPolicy's inferred jurisdiction can likewise follow active membership order. These are migration seams to replace. This recorded decision changes the implementation target and supplies no claim that the migration has landed.

**Required migration witnesses.** A Person satisfying two intersecting bounds is reported in both Zones before and after changing presentation focus. Changing a constituted Property or a bound changes the derived membership and publishes transition edges. Reordering storage or mounting leaves containment unchanged. An authored ordering change affects the appropriate active-Zone decision while leaving the Person's membership alone. Unresolved coordinate or precedence semantics must be surfaced explicitly by the corresponding operation.

*Codex · GPT-6.1 Sol · Sixth-One Sun · session `01a1fc29-5539-7f12-bc32-783dde165cfc` · 2026-11-25T01:25:19-08:00. Human origin and authorization for containment fields and authored active-Zone ordering are Zach’s correction in this chat.*

## 1. The model

**Nov. 30 philosophical clarification:** Zach distinguishes objective coordinate mathematics from the constituted category of a representation “residing at” a coordinate, and from containment derived through authored definitions and bounds. Residence semantics must be authored or explicitly admitted as a constitutional invariant; neither a stored coordinate nor the permission to cache containment defines that category by itself. The [implementation plan's authorial tenet](AUTHORED_ACTIVE_ZONE_ORDERING_AND_CONTAINMENT_IMPLEMENTATION_PLAN_2026-11-25.md#authorial-tenet-coordinates-residence-and-containment--2026-11-30) governs the distinctions and Phase 1 admission. In the historical table below, “residence” names storage custody; that implementation usage is not a definition of semantic or spatial residence. Codex · GPT-6.2 Astra · session `01a1fc29-5539-7f12-bc32-783dde165cfc` · 2026-11-30T13:48:09-08:00.

### 1.1 Four questions about a being and a Zone, never collapsed

| Question | Answered by | Exists today |
|---|---|---|
| Who **owns** it? | Relation (`owned-by`) | yes |
| Which Zone's **jurisdiction** is it affiliated with? | `Singular::designatedZones` | yes |
| Which Zone **holds** it (residence: the store it lives in, the frame its coordinates are written in)? | the Zone's object store | yes (implicit) |
| Where **is** it? Which Zones contain it? | **derived** from its coordinates and the Zones' extents | **new** |

A being can reside in the Cathedral's store and stand outside the Cathedral's extent. Then it
is *located* outside the Cathedral, while the Cathedral still holds it, may own it, and may
still govern it by affiliation.

### 1.2 Dimensional Zone

A Zone that carries **axes**. Each axis is a named coordinate bound to a property path on
beings:

```
dimension.x = "position.x"
dimension.y = "position.y"
dimension.z = "position.z"
```

These are dynamic properties, so they are authorable (`AddProperty`), law-readable, and
persisted. A Zone with at least one `dimension.*` is Dimensional. There is **no enum of
dimension kinds** and no `DimensionalZone` class: 1D, 2D, 3D, or a non-spatial continuum
(`dimension.pitch = "audio.frequency"`, `dimension.t = "time.now"`) are the same thing with
different axes. This is the Timeline pattern (`TIME_AND_MOMENT.md`: a relative domain,
identity by being, no subclass per kind) carried from time to every continuum.

A Dimensional Zone with no `within` supplies a root coordinate domain. Legacy parentless
saves currently use `switchTo` to select presentation and working sets. The Nov. 25
correction above supersedes treating that selection as proof of Person containment.
The source coordinate domain for a Property evaluation must be explicit in the migration.

### 1.3 Bounded Zone

A Zone that is `within` another (the existing `parentZone` field, now a registered property)
and has:

- **`placement.<axis>`**: where its own frame's origin sits in its parent's frame
  (translation; rotation and scale in a later rung);
- **`extent`**: an OntoMath `ScalarField` whose AST is a `Piecewise` over the axis names,
  plus optional **`extent.lo` / `extent.hi`**.

A point is inside when f is defined **and** `lo ≤ f ≤ hi` (an absent side is open). These are
exactly `ConditionNode::Kind::Zone` semantics ("the authored satisfaction zone of a
mathematical function"), so there is one meaning of "zone of a function" in the whole tree.
Signed-distance regions set `extent.hi = 0`. Defined-set regions (the `ElevatePixels`
precedent) omit both bounds. A bounded Zone with no extent is unbounded within its parent.

Containment nests. A being is in Z iff Z's extent holds at the being's coordinates in **Z's
own frame**, and Z's parent contains it. Moving a Zone is a write to its placement; its
shape is untouched.

### 1.4 Coordinates

A being residing in R has local coordinates (its axis properties). Its coordinates in the
Dimensional root's frame are local plus every placement from R up to the root. Its coordinates
in any Zone Z's frame are root coordinates minus Z's placement chain. For Persons,
coordinate provenance must be defined independently of a selected containing Zone.
The containment result may include several Zones.

## 2. Rungs

| Rung | What | Behavior change for existing saves |
|---|---|---|
| **1 (this pass)** | Ontology surface: `within`, `dimension.*`, `placement.*`, `extent`, persistence; the kernel locator; law readings `@world.zoneId`, `@world.zonePath`, `@world.dimensionalZoneId`. | none |
| 2 | **Containment, activity, and ordering.** Compute the Person's containing Zones from constituted Properties and bounds, with hardcoded derived-state fields admitted by Zach. Express priority over active Zones through authored structures. Migrate consumers away from `switchTo` and implicit first-Zone precedence. | Requires migration witnesses for legacy saves and overlapping Zones. |
| 3 | **One continuum on screen.** Render, pick, locomotion, audio and interaction `reachable` gather every Zone sharing the Person's Dimensional root, each placed by its placement chain. `mgr.active()` call sites (~60) migrate to `presentZones()` / `zonesIn(root)`. | none unless Zones are placed |
| 4 | **Edges.** `zone-entered` / `zone-exited` published for any being on a location transition (edges, never levels), replacing today's switch-only `zone-entered`. Relation and beings providers range over running Zones. | `zone-entered` gains subjects |
| 5 | **Beyond space.** Non-spatial axes in practice; overlap and jurisdiction friction surfaced to MetaLaw (manifesto l. 293); rotation/scale placement; a spatial index (BVH over extent interval bounds via `MathNode::evalRange`, per `PROPHETIC_RETE.md`: bounds may only prove IMPOSSIBLE). | none |
| 6 | **Placing the existing worlds.** Authoring tools and a patch-only save injector to place existing Zones within a shared Dimensional Zone. **Only with each save owner's authorization** (save files are sacred). | opt-in per save |

## 3. Refusals held

- No `DimensionalZone`, `Space`, `Region` or `Boundary` class (Refusal 1); no enum of zone or
  dimension kinds (Refusal 3). `Zone::Scope` (Global/World/Regional/Local/UI) predates this and
  is now redundant with authored extents. Retiring it is a later rung, and its ints stay
  serialized.
- Every new field is registered (Refusal 6). The derived location is read-only, because a
  law that could write "where it is" would be lying to every other law.
- Location is a derived reading. Zach's Nov. 25 correction admits hardcoded fields to
  retain its result. Retained membership must stay current with its declared inputs and
  expose the same truth to Laws as the bounds evaluation.

## 4. Derived state declared (`law/DERIVED_STATE_LEDGER.md`)

`ZoneManager` keeps a residence index (being → the Zone whose store holds it), rebuilt at
most once per Universe tick and on any miss. Invalidation: the Universe clock advancing.
Staleness bound: a being moved between stores mid-tick answers with its old residence
until the next tick. Guarded by `dimensional_zone_test`.
