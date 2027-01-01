# Derived-state history — volume 1

[Ledger](../DERIVED_STATE_LEDGER.md) · [Byte-preserved original](../DERIVED_STATE_LEDGER_ORIGINAL.md)

## 2026-09-19 — Law-Direct derived execution and A/B witness

A current single positive conjunctive Slow Adapter road may crystallize into concrete bearer pointers plus
a residual predicate in which only that exact proved `Related(kind, other)` conjunct is discharged.
Dynamic values remain live. `Any`, `Not`, quantifiers, multiple-road ambiguity, opaque condition
closures, or stale currency fall downward.

`LawManager::setUseLawDirect(false)` is an explicit derived-execution A/B switch. With Slow Adapter
still enabled it reproduces the immediately-pre-Direct terminal ladder in the same executable. It is
used by `law_direct_stress_test` and by the real authored-world perf probe; it is not authored world
state.

The stress witness is intentionally Chess-shaped and adversarial: 32 category members, 128 Laws,
128 irrelevant category edges per member, and equal-width vocabulary/category candidate sets.
Pre-Direct repeatedly re-proves membership; Direct proves once and evaluates the residual. The test
requires semantic parity, >=98% graph-query/fan-out elimination, >=2x wall-time speedup, and rapid
amortization of the one-time promotion cost.


## Direct Screen pipeline cache (2026-10-04)

`WebGpuRenderer::_screenPipes` stores Kernel driver objects keyed by the complete emitted
WGSL for a direct OntoMath Screen expression. Operator/coordinate/piece/selector changes
select a different key; numeric coefficients and bounds remain storage-buffer values.
`drawScreenForm` traverses current expression contents and uploads current parameters on
every submission, so pointer identity is never an invalidation proof. Failed bindings,
unsupported expressions, and source removal never draw a prior cached expression.
Resources are released on renderer shutdown. CPU traversal and parameter uploads
remain optimization work; future memoization must preserve this content-sensitive
contract. The production-object witness is
`scratch/probes/direct_screen_form_probe.py` (independent CPU evaluation plus native
readback, structural/numeric edits and refusal/withdrawal).

Codex / GPT-6.1 Sol / session `01a10a2b-a247-7c11-9d5f-7a8b89df6cfc` /
2026-10-04 21:10 PDT; Zach requested the direct medium under Refusals 1, 3 and 7.


*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
