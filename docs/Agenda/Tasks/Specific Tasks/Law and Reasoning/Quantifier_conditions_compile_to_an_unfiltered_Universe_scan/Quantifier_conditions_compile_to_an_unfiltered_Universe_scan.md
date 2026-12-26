# `ForAny` / `ForAll` compile to an unfiltered Universe scan

**Status:** open, **read but not yet measured**. Found 2026-09-08 by Claude Opus 5, session
`01Jf1mZyMWX69HHkG43qMv3F`. Architecture context:
[FORMATION_RETE.md](../../../../../architecture/law/FORMATION_RETE.md) §1.2(b), §8 step 1.

## The finding

`ForAny`/`ForAll` compile to a closure that loops `Universe::instance().beings()`
(`ConditionModel.cpp:424`) — a vector the provider **rebuilds on every call**.

In `compileToRete`, quantifiers are neither `All` nor `Any`, so they fall through to the
leaf path, where `targetAttr` is set only for `Compare` and `Related`. A quantified
condition therefore becomes **an alpha node with no attribute filter whose predicate scans
the entire Universe** — woken by every property-state fact of every being. The network
believes it is holding a cheap filter; it is holding a full scan.

On the sweep path the cost is cleaner to state: `collectPaths` correctly returns early for
quantifiers, so a law whose only condition is a `ForAny` has **empty `requiredProperties`**
→ `sweepSubjects` returns *every* being ("no stated requirements = no filter") →
**O(N) subjects × O(N) inner scan = O(N²) per tick.**

## What must NOT be "fixed"

Two things the tree gets right, and which look like bugs if skimmed:

- `collectPaths` returning early for quantifiers — the inner condition is about the
  instances, not the subject.
- `PropheticRete::walkCondition` filing a quantifier's inner demands as instance reads that
  do **not** propagate to the parent, while still recording their `readNames`
  (`PropheticRete.cpp:496–506`). Demands narrow; read-names widen. Each goes the sound
  direction, and the reactive path stays reachable *because* read-names propagate.

## Next step

**Measure before fixing** — this finding is from reading the source, not from running
anything. `cmake --build build --target lag` with a world holding a purely quantified
`WhileTrue` law would witness it.

Then give quantifiers a real index. Formation Rete's Layer 0 (Categories as authored
Formations replacing the implicit `couldApplyTo` vocabulary filter) is the intended home:
a quantifier ranging over a `BeingKind` is a Category query wearing a loop.


## Preserved Agenda entry 618

The original entry below is preserved verbatim from the Agenda snapshot; its relative paths use the `docs/Agenda/Tasks/` base. Historical status and evidence are as originally recorded.

```text
- ✅ **`ForAny`/`ForAll` compile to an unfiltered Universe scan** — measured 2026-09-09 (Formation Rete rung 1): real but not dominant (~5.5x an equivalent `Compare` at 320 beings), and **not removable by indexing** since the cost is in the per-subject re-evaluation `applyTo` must do for safety; the memo that would fix it is blocked on incomplete property-write coverage. → [full task](Specific%20Tasks/Law%20and%20Reasoning/Quantifier_conditions_compile_to_an_unfiltered_Universe_scan/Quantifier_conditions_compile_to_an_unfiltered_Universe_scan.md)
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
