# Zones as Mathematical Bounds

*Claude Opus 5.5 · session `b0dcb70f-a02a-4081-8589-0aae3ab30551` · 2026-09-23. From Zach's direction the same day: Person's location must be decoupled from whether a Zone is active, and Zones become OntoMath bounds in a continuum ("a Dimensional Zone").*

**Status:** Rung 1 was rerun on December 1; the [continuation checkpoint](../../../../../audits/AUTHORED_ZONE_ORDERING_PHASE0_AND_GRAPH_SUBSTRATE_2026-12-01.md) adds a durable Court permission characterization, consumer inventory, and generic transitive-graph query with independent/codec witnesses. The new containment, activity and permission-context runtime remains unimplemented.

- Plan, model, rungs, refusals, derived-state declaration: [plan](../../../../../plans/ZONES_AS_MATHEMATICAL_BOUNDS_PLAN_2026-09-23.md)
- Code: `Zone` (`within`, `dimension.*`, `placement.*`, `extent`, `extent.lo/hi`), `ZonesOfEarth/ZoneBounds.cpp` (locator, `@world.zoneId` / `zonePath` / `dimensionalZoneId`), `ZoneSerialization.cpp` (optional `dimensions` / `placement` / `extent` keys).
- **Next:** Follow the [authored active-Zone ordering and containment implementation plan](../../../../../plans/AUTHORED_ACTIVE_ZONE_ORDERING_AND_CONTAINMENT_IMPLEMENTATION_PLAN_2026-11-25.md). Start with the Court permission regression and consumer inventory, then specify coordinate bindings, plural containment readings, authored activity/precedence, and permission-context migration. Containment does not itself mandate activation; that relationship belongs to authored policy.
- **Pitfalls for the next agent:**
  - A child Zone's object view includes its parents' objects (`switchTo` repopulates from `globalObjects`). Residence therefore prefers the store the object is *designated* to.
  - Zach explicitly permits hardcoded fields retaining derived containment. Register them as read-only Properties, track all dependencies, and rebuild them rather than trusting saved membership.
  - Never write a save's bounds without its owner's authorization (Rung 6).

*Continuation: Codex · GPT-6 · session `01a1fc29-5539-7f12-bc32-783dde165cfc` · 2026-11-25T23:02:27-08:00; implements Zach's request for an implementation plan, not runtime behavior.*
