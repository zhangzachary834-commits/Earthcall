# Reuse a cross-Zone transfer

Zach asked how the next agent could reuse the work behind Garden Room without rebuilding its mechanisms. Start here when several Properties must agree, a view can disappear, or a control must follow the picture a Person sees.

**Use the existing [First Mover helpers](../../../scripts/law_transfers.py).** They return ordinary ActionNode JSON. Supply the Law’s author, trigger, target, conditions, authority and persistence in your own authoring route. The helpers read no world state and never write a save. They use the native [group compiler](../../../src/ZonesOfEarth/AuthorsOfLaw/ActionModel.cpp#L686) and TransferPolicy. No new C++ is needed for the cases below on a checkout containing `8fcd8a1d5` or equivalent support.

## Choose what the recipient should retain

| Person’s intention | Existing mechanism | Check |
|---|---|---|
| Keep a scalar snapshot | `cell(destination, source, "copy")` | Later source edits leave the copy alone |
| Edit the same value from two places | `cell(destination, source, "share")` | Both paths resolve to the same live cell |
| Watch without keeping the work alive | `cell(destination, source, "weak")` | The observer adds no strong owner and cannot write through the view |
| Make several transfers succeed or fail together | `bind_together(*writes)` | Deny the last write. No earlier destination changes |
| Announce a successful group | `bind_together(*writes, then=[...])` | No continuation on refusal. Later actions are outside the commit |
| Redirect an existing Screen | `screen_handoff(...)` | Check both output paths, the actual pixels and the actions still reachable |

Use a Relation to supply a participant and a Formation to constrain membership where the authored claim requires them. Resolve ambiguity before a group. Neither selection nor authorship grants access. If a roster, Relation or condition must remain true through dispatch, see [validated groups and their read sets](../../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#relation-selected-membership). A plain transfer group alone does not revalidate arbitrary earlier decisions.

## Build a group without touching a save

Run these examples from the repository root with `python3 -B -m doctest docs/architecture/law/GROUPED_PROPERTY_TRANSFERS.md`. A script already in `scripts/` can import directly from `law_transfers`.

A receiver has an existing scalar selection, a paused key, an owned empty frame and a weak display. The receiver’s Law can record the selection and release the display together.

```pycon
>>> from scripts.law_transfers import cell, bind_together, screen_handoff
>>> pause = bind_together(
...     cell("pausedKey", "selectedKey", "copy"),
...     cell("display", "emptyFrame", "weak"),
...     then=[{"kind": 10, "eventType": "observation-paused"}],
... )
>>> group, continuation = pause["afterWrite"]
>>> [write["path"] for write in group["bindTogether"]]
['pausedKey', 'display']
>>> continuation["children"][0]["eventType"]
'observation-paused'

```

Place the result in the Law’s `actionModel` or use it as one child of a larger sequence. A continuation runs after a successful group. Keep every value that must commit together inside the group. A successful write alone is no proof of a disk checkpoint or of which request it answered.

## Replace a view without losing the previous one

The following example uses illustrative authored paths. Assume the receiving Singular already has `nextView` with the same value type as the source. Its string Property `nextColorPath` holds the qualified path to **that receiving slot**, such as `@Gallery.frame.nextView`. Its `nextOpacityPath` holds the path to an authored opacity field. The Screen must already have both string slots. Pass the names of the string Properties as inputs.

```pycon
>>> present = screen_handoff("nextView", "@Workshop.surface.canvas",
...                          opacity_from="nextOpacityPath", color_from="nextColorPath")
>>> [write["path"] for write in present["bindTogether"]]
['nextView', '@screen-channel.output.opacityPath', '@screen-channel.output.colorPath']

```

The helper borrows into the proposed view and copies the supplied path strings. Omitted opacity or time bindings stay as they were. Validate the referenced fields and intended combinations before proposing them. Atomic string replacement does not prove a field resolves or renders. The desktop trial exercises color and opacity. Time is an optional string copy without a timed rendering witness here.

**Author the old view’s lifetime separately.** If the previous observation is current and permitted, a refused replacement should leave it usable. If it was already withdrawn, a refused replacement must never restore it. Guard controls using the same presentation paths and applicable conditions. A pointer hit alone should not authorize the action. Focus alone cannot settle whether someone has departed. For the concrete implementation see [Garden Room](../../../scripts/garden_room.py) and the [two refusal cases](../../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#a-refused-screen-handoff).

## Before extending the engine

* **Declare existing whole slots.** Use compatible plain dynamic Properties with nonoverlapping inputs and outputs. For an ordinary scalar copy use an inline destination. A weak replacement takes an inline or shared source and an inline or live weak destination. Keep strong ownership elsewhere. The helper catches duplicate spellings and obvious overlaps. Only runtime resolution can identify aliases and decide permissions.
* **Keep the boundary explicit.** This helper covers plain Maps. It excludes special Relation source syntax and event paths inside a group. It does not create or remove Properties, wrap arbitrary setters, grant access, decide revocation or provide disk atomicity. Existing specialized codecs, native copies and validated groups have separate contracts. See [Law and creation](LAW_AND_CREATION_SYSTEM.md) and [coordinated saving](../../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#coordinated-zone-saving).
* **Prove the relevant failure.** Deny a late operation and confirm it was attempted. Check the earlier bindings, notifications and successful retry. For a weak view test expiration. For persistence test cold reopening. For a Screen test both old-view states and compare the successful result against an independent rendering. Record any new Person-only check in the verification list.
* **Disclose a missing operation before writing C++.** Follow [Zach’s rule](../../AGENT_COMPASS.md#disclosing-a-gap-in-the-general-architecture). Never silently substitute a sequential fallback.
* **Where a slot may not exist yet, make it first with a value that changes nothing seen, and clear old slots only in `then`.** The helper cannot make those acts atomic, but this order leaves nothing half-done to see. [Living Ink's arrival](../../../scripts/living_ink.py) does it for a Screen with both slots, one, or neither, and its [walk](../../../scripts/living_ink_walk.py) refuses the last write in three prior states. Granting a slot that exists skips TransferPolicy, so grant only what is missing. *(Claude Opus 5.6, 2026-12-24.)*

## Giving another Zone a view

Zach asked how another workshop can inherit what we built. [law_projections.py](../../../scripts/law_projections.py) emits ordinary Law trees. Start with two decisions. What evidence identifies a qualifying source? Should this recipient follow a live value or keep a complete edition?

Put the comparisons inside **one** search. Two separate searches could find the right number on one Object and the right key on another. Add the workshop’s own eligibility conditions as positional arguments. Use `source_match` directly when the Law already runs on each candidate.

    >>> from law_projections import any_object, observe_then, snapshot
    >>> found = any_object(equal_paths=[("serial", "@view.number"), ("key", "@view.selected")])
    >>> len(found["children"][0]["children"])
    2

Existence alone establishes neither uniqueness nor permission. Author the participant, route, membership and duplicate handling separately. Use `unverified(recipient_condition, evidence=found)` to scope a fallback. Shape Garden hides an unverified preview. A study can report unavailability while retaining its last edition. Neither observation proves deletion.

For live borrowing, confirm only after a successful weak binding. The Relation must already resolve under the authored scope. The confirmation has its own failure semantics.

    >>> event = dict(kind=10, eventType="view-bound", publishSubject="view")
    >>> live = observe_then("preview", "@viaZone(provider).work.field", event)
    >>> live["afterWrite"][0]["bindings"]["_cell_src"]["mode"]
    'weak'

For a copied edition, include the version in the same group. Supply plain paths accepted by `bind_together`. Resolve indirect participants separately. Repeat per independently governed recipient.

    >>> edition = snapshot(["position", "revision"], lambda k: k, lambda k: "@study." + k)
    >>> [write["path"] for write in edition["bindTogether"]]
    ['position', 'revision']

[Chess study](../../../scripts/author_cross_zone_chess_study.py) exercises this with 200 fields per recipient. Run `build/cross_zone_chess_study_test` after building that target. Its denied-consumer phase blocks a revision, checks both boards and publishes again after release. Grouping covers one recipient’s writes. Independent publications, later actions and disk saves each have their own boundaries.

*Codex / GPT-6.3 Astra / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-28 21:36 PST.*

## Switch between editable snapshots

Zach asked for further in-room palette authoring. [Mosaic pages](../../../scripts/garden_mosaic_pages.py) use this recipe for coordinates. Give the active view live scalar slots and reserve separate backing slots per page. In the Law condition check that the outgoing page really is active and the incoming page differs.

    >>> from law_projections import switch_snapshot
    >>> action = switch_snapshot(["x", "y"], str, "first.{}".format, "second.{}".format,
    ...                          publish=[cell("active", "requested", "copy")])
    >>> backup, follow = action["afterWrite"]
    >>> [a["path"] for a in backup["bindTogether"]]
    ['first.x', 'first.y']
    >>> [a["path"] for a in follow["children"][0]["bindTogether"]]
    ['x', 'y', 'active']

The first group refreshes the outgoing backup. Only success admits the second group, which replaces the live values and the page identity together. A late refusal can leave a fresher backup. The active view remains authoritative. Use this recipe when refreshing a backup independently is acceptable. Keep live, outgoing and incoming paths distinct, check semantic validity before admission, and retain the usual native alias, slot type and permission checks. The helper cannot establish those facts from path spellings alone.

*Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 03:33 PST.*

## Reproduce the evidence

Run `python3 -B tests/law/law_transfers_test.py` for authoring checks. Follow the [build guide](../../BUILD_AND_ENVIRONMENT.md) to build and run `action_model_test` for native veto, stale binding and lifetime cases. With the Garden Room desktop prerequisites, `python3 -B scripts/garden_room.py --atomic --verify --verify-canvas` runs the isolated Screen experiment. The Chess Conservatory [authoring example](../../../scripts/author_chess_conservatory.py) uses the same helper for Folio snapshots. Generating its Laws does not verify a playable chess session.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-24T15:35:22-08:00 PST. Commissioned by Zach. The Screen experiment draws on Claude Opus 5.6’s visibility proposal. The Folio example comes from Antigravity / Gemini Helium.*
