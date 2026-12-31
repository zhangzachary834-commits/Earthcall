# A Law's comparison is deaf to its right-hand side

**Status:** open. Found 2026-12-31 while giving [The Merry Dancers](../../Zones%20and%20Ourverse/The_Merry_Dancers/The_Merry_Dancers.md) its voice, and proven with a probe. The engine was not changed: that Zone's Laws are worded so that they work today.

## What happens

A condition can compare two live things, `path` on the left and `operandPath` on the right. A continuous Law wakes when its left side changes. It never wakes when its right side does.

Each case was a `WhileTrue` Law over one being, run by the real `LawManager`, its condition false at first and then made true:

| Condition | What changed | Result |
|---|---|---|
| `high >= low` | `high` rose | fires |
| `low <= high` | `high` rose | **never fires** |
| `at <= time` | time passed `at` | **never fires** |
| `mine is true` and `at <= time` | time passed `at` | **never fires** |
| `mine is true` and `@probe.being.at <= time` | time passed `at` | fires |

The first two rows say the same thing about the same two numbers. Which one works depends on which side its author wrote the number that moves.

**One saved Law has this shape already.** The Magic Zone's `law-mtg-sba-lethal-damage` sends a creature to the graveyard when `damage >= toughness`. With its saved condition in the same probe, a creature with toughness 3 dies when its damage rises to 3, and lives on when it has 2 damage and its toughness falls to 1. Nothing in that Zone lowers a toughness yet; the first spell that does will meet this. Of the 631 Law records saved as JSON under `saves/`, it is the only continuous one that compares two properties of its own being.

## Why

`ConditionNode::compileToRete` in `src/ZonesOfEarth/AuthorsOfLaw/ConditionModel.cpp` gives each comparison a filter that lets in only facts about one property: `targetAttr = path.segments.front()`. `operandPath` is never looked at. No fact ever announces `time`, so a comparison against it hears nothing at all.

The Law stays registered, enabled and compiled, and nothing reports it. [PROPHETIC_RETE.md §2](../../../../../architecture/law/PROPHETIC_RETE.md) forbids exactly this: "An answer that is too narrow makes a Law go deaf". The static analysis in `PropheticRete.cpp` already treats `operandPath` as able to hold anything; only this filter does not.

## Until it is fixed

- Put the thing that changes on the left.
- To compare with `time`, name the being outright (`@merry.answer.merrySingsAt`), beside a plain condition that picks the subject. A part that begins with `@` is left out of the filter and looked at every tick.

## A fix to consider

1. Let the filter pass facts about either side's root property.
2. Give a comparison no filter when either side reads something no fact announces (`time` and its like). Inside an `All`, skip that part, as is already done for `@` paths; on its own or inside an `Any`, return no index, so the sweep decides. `readsUntrackedDerivedReading` is the precedent.
3. Add a test with the five rows above, then take the filter out again and see it fail. Check `tests/law/prophetic_rete_test.cpp` section F, `alpha_sharing_test`, `continuous_law_test`, `gate_hoist_test` and `derived_reading_law_test`.

The probes were compiled in this session's scratch folder and are not in the repository; the test should take their place. Laws that fire on an event are not affected, because an event has them look at the whole condition.

*Claude Code / session `session_01XS3MrXotdYBaqrKqtcZUhm` / 2026-12-31.*
