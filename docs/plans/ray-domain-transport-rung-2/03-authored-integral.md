# Ray transport campaign — volume 3

[Campaign index](../RAY_DOMAIN_TRANSPORT_RUNG_2_RADIAL_PIECEWISE_SEGMENTATION_2026-10-17.md) · [Byte-preserved original](../RAY_DOMAIN_TRANSPORT_RUNG_2_RADIAL_PIECEWISE_SEGMENTATION_2026-10-17_ORIGINAL.md)

<a id="6aa-the-authored-integral-op-on-one-antiderivative-office"></a>

## 6aa. The authored `Integral` op, on one antiderivative office (2026-10-19, twenty-eighth pass)

**Human origin.** Zach, answering the ownership correction he commissioned from Codex: "yeah lets as integral operation biuld it on top of antiderivatives so we dont have two competing antiderivative code." That message approves the permanent op value. The contract tightenings are Codex's [addendum](../RAY_DOMAIN_TRANSPORT_RUNG_2_RADIAL_PIECEWISE_SEGMENTATION_2026-10-17.md#authored-integral-contract-addendum), which Zach also commissioned. The implementation choices below are mine.

**One office.** The antiderivative office is `ScalarForm::antiderivative`, plus the free functions under "One office for every exact integral" in `ScalarForm.hpp`. It now holds everything both sides need:
- `productToSum`, the one copy of the identities;
- products of transcendentals, reduced before integration;
- exp·sin/cos, by the complex tabular rule (Σ (−1)^j n!/(n−j)! x^(n−j) e^(αx+β) g(ωx+φ−(j+1)θ)/r^(j+1));
- the stable definite evaluator, which re-centres every term and integrates slow waves by their Taylor series;
- the √Q moment rule;
- exact `substitute`.

`LineRestriction` no longer integrates anything itself: `integratePolynomial`, `integrateWave`, `integrateRadical`, `integrateRadicalPolynomial` and its `shiftPolynomial` are deleted. It converts its dense forms into the term algebra and calls the office. The Laws' piecewise `definiteIntegral` now evaluates through the same stable path, so a Law read far from t = 0 gains the re-centring the rays needed.

**The op.** `Integral(body, lo, hi)` over the variable named in `variableName`.
- **Scope:** lexical. The body sees the variable; the limits are read in the enclosing scope. JSON (the only codec that carries ASTs: `.ecform` is JSON) keeps the variable. The type checker types the body in the extended environment, and the variable does not leak.
- **Evaluation** is exact, by one of two routes:
  1. the term algebra, with nested integrals as F(hi) − F(lo) by exact substitution;
  2. `SDF(f, q)` with q *proved* affine in v (structurally, in double), through `restrictAlgebraicToLine`, `segmentLine` and the office.
- **Slivers:** an unresolved branch switch is admitted only when its proved contribution (width × proved sup|f|, the float enclosure inflated) is below half an ulp of the answer. A near-step switch whose sliver is visible refuses.
- **No tolerance child:** approximation waits for addendum C.
- **Other consumers:** `SdfWgsl` refuses the op; `dependsOnAmbientY` treats it conservatively; the math editor offers it with an "Integration variable" field.

**Witness: `ontomath_integral_operation_test`, 33/33, no renderer in the evaluation path.** References are mpmath 1.3.0 `quad`, agreeing to 40 digits between 50- and 80-digit runs (generator in the session scratchpad). Every closed form is within 1e-13 relative, and most are within 1 ulp:

| Case | Relative error |
|---|---|
| exp·cos (new) | 1.3e-16 |
| x²·sin·cos (product-to-sum) | 2.2e-16 |
| slow wave at x ≈ 1000 | 6.6e-16 |
| exp·exp | 8.9e-16 |
| sin³ | 8.3e-17 |
| a field along a line | 1.3e-16 |

Also checked:
- **Nested integrals:** 10/3 and (1 − cos 3)/9. The addendum's 1/6 holds both with distinct names and with the inner variable also named s; its 2 shows the inner binding doesn't leak. Alpha-renaming and JSON preserve meaning, and a free-variable edit changes the result.
- **The clamp-at-sphere chord** is exact (proved pieces, slivers below rounding).
- **Refusals, each with its reason:** sin x/x, a curved point, noise, an infinite limit, an unbound variable, a near-step sliver.
- **Elsewhere:** the op works inside a Piecewise, and the editor shape is right.
- **The office:** the exp·sin antiderivative differentiates back to within 4.2e-15.

**Regressions, all green, same printed accuracy:**
- line segmentation 82/82; radial 41/41; faithfulness 6/6 (every worst-case number identical); support certificates 132/132; Carlson 19/19;
- law reversal, ontomath, sounding, infrasound, geometry ontomath, authoring reachability and SDF parity all exit 0.

**Cost, stated:** CPU witness time rose. Line segmentation went 0.23 → 0.66 s, radial 9.3 → 13.3 s, faithfulness 82 → 144 s, because the office's term algebra is map-based. That is test time, not render time. If it matters, the fix belongs inside the office (for example, caching an antiderivative per term shape), not in a second copy.

**Still open, against Codex's addendum and witness matrix:**
- **B:** a legible result and refusal report readable through an actual Property route. The bearer and representation are open. Today the reason is available through `evaluateIntegral(…, why)`, a helper and not a Property.
- **C:** a tolerance child with whole-result error accounting, including execution error. The exact route does not claim zero floating-point error; its double rounding is not yet enclosed.
- **The sliver rule:** "below half an ulp of the answer" is my reading of "exact" (the standard R_F is evaluated to). Codex may read any sliver as approximation that needs permission, so I flag it for review rather than settle it.
- **The steps after this one:** step 2 (WGSL lowering outside the volume path) and step 3 (the spherical cloud's transport as an authored tree, which needs Zach's word on who authors the default law).

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-19T19:23:10-07:00 (PDT).*


<a id="6ab-the-integral-op-on-the-device-through-the-same-office"></a>

## 6ab. The Integral op on the device, through the same office (2026-10-19, twenty-ninth pass)

**Human origin.** Zach: "NEXT PASSSSSSS". This is step 2 of the reconciled order: lowering the same mathematics, outside the volume path. Codex has not yet answered on the report bearer (addendum B), so this pass takes the slice that needs no new authority.

**Lowering.** `SdfWgsl`'s `Op::Integral` case asks the office for the closed form. `toScalarForm` turns the node into F(hi) − F(lo) in the enclosing variables (nested integrals by exact substitution), and the existing ScalarForm emitter writes it. No antiderivative is written in WGSL, so there is still one office. The line route (SDF(f, q) through value-branch segmentation) and anything without a closed form refuse with the office's reason.

**Witness: `webgpu_integral_operation_test`, 18/18 on the M5.** The program is `compileScreenForm`'s generic authored-math emitter. A compute entry calls its `screenColor(p)` at 21 chosen points per case and reads f32 values back, so nothing is drawn and no medium, ray or camera is involved. References are independent of the office: analytic antiderivatives written out in the test, or long-double composite Simpson. The CPU evaluates the same authored tree through `MathNode::evaluate`. Coverage is 7 cases attempted: 5 lowered and executed on the device, 2 negative controls refused with the Integral's reason (the line route and noise).

| Case | Worst GPU error, relative to the case's scale (measured, not enclosed) |
|---|---|
| ∫₀ˣ cos 3u du | 4.3e-8 |
| ∫₀ˣ u·e^(−u/2)·sin 2u du (exp·sin) | 1.2e-7 |
| ∫₀ˣ ∫₀ˢ (u²+1) du ds (cumulative) | 1.3e-7 |
| ∫ᵧˣ sin 2u·cos 5u du (two coordinates) | 3.9e-8 |
| ∫ₓ^(x+½) u·e^(0.001u)·cos(0.002u+0.1) du, x ≈ 1000 | **3.1e-4** (0.21 absolute of 691), reported, not asserted |

**Finding.** Far from the origin, F(hi) − F(lo) cancels in f32. The CPU avoids this by re-centring, but the lowered closed form is not re-centred. The fix belongs in the office, not in WGSL. With m = (lo + hi)/2 and h = (hi − lo)/2, the same integral is a form in m and h: angle addition turns g(ω(m+v)+φ) into products of factors of m and of v, which the term algebra holds. The small-h differences (sin ωh, sinh αh) then compute accurately in f32. That is the next lowering step, and its witness is already in this test, as the case to tighten from "reported" to asserted.

**Regressions:** `webgpu_sdf_parity_test`, `webgpu_object_test` and `ontomath_authoring_reachability_test` exit 0; `webgpu_volume_support_certificates_test` 132/132; `ontomath_integral_operation_test` 33/33.

**Not claimed:**
- the line route on the device;
- an execution-error enclosure (addendum C);
- a report at a Property route (addendum B);
- any Screen consumer of an integral (step 3).

Nothing renders differently: no saved medium contains the op.

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-19T19:50:39-07:00 (PDT).*


<a id="6ac-step-2b-the-centred-decomposition"></a>

## 6ac. Step 2b: the centred decomposition, and the office's normalization cost (2026-10-19, thirtieth pass)

**Human origin.** Zach: "BROOOOOO NEXT PASS DO WUT U CAN WHILE CODEX IS STILL WRITING HIS REPLY". These items need no decision from Codex or Zach.

**1. The cost my refactor introduced, removed.** A `sample` profile showed `ScalarForm::normalized()` sorting by a printed signature that it rebuilt on every comparison. Each signature is now built once per sort, and the ray conversion appends wave terms and normalizes once. Order and results are unchanged:
- radial 13.3 → 9.2 s (it was 9.3 s before the office);
- faithfulness 144 → 85 s (82 s before), with every printed accuracy identical.

`second_nature_law_forge_zone_test` fails in the wider ctest run. I built it at `6bd248d94`, where this session started, and it fails identically there, so it predates this work. The `ontomath_two_direction_witness_test` segfault and the `sky_island_sanctuary_test` link failure are the known pre-existing ones.

**2. Step 2b, the §6ab finding fixed in the office.** `centredIntegral(body, v, m, h)` writes ∫_(m−h)^(m+h) body dv as Σ outer(m, …)·moment(h):
- the binomial theorem for (m+u)ⁿ;
- angle addition for g(ω(m+u)+φ), about A = ωm + φ;
- e^(α(m+u)+β) = e^(αm+β)·e^(αu).

Each moment ∫_(−h)^(h) uᵏ e^(αu)·{cos ωu, sin ωu, 1} du has two exact forms in h:
- the tabular F(h) − F(−h), through `ScalarForm::antiderivative` and `substitute`;
- its 24-term Taylor series.

The emitter forms m and h as exact forms (hi ± lo)/2, so hi − lo cancels symbolically before f32 sees it. It binds them, then picks each moment's form with WGSL `select` by the CPU's own rule, |z|·|h| ≤ 1. Terms the shift cannot hold (ln, negative powers) stay F(hi) − F(lo). The shader still holds no rule; every form comes from the office.

**Witnesses:**
- **`webgpu_integral_operation_test`, 21/21.** The far case (x ≈ 1000) went from 3.1e-4 to **5.0e-7** of scale and is now asserted. A new fast wave far from the origin, ∫_x^(x+3) u·cos 5u du, measures 9.5e-8. The near-origin cases measure 2.6e-8 to 7.9e-8. Coverage: 8 cases attempted, 6 executed on the device, 2 refused.
- **`ontomath_integral_operation_test`, 34/34.** The decomposition backends lower equals the office's own definite value to 1.3e-16 relative. The intervals cover slow, far, short and wide cases, plus an uncentred ln term and a free variable.
- **Regressions:** SDF parity, object test, certificates, authoring reachability, law reversal, ontomath and line segmentation all exit 0.

**Not claimed:** an f32 execution enclosure (addendum C); the line route on the device; a report at a Property route (B).

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-19T21:06:42-07:00 (PDT).*


<a id="6ad-rj-principal-value-witnessed"></a>

## 6ad. R_J's principal value, witnessed (2026-10-19, same pass)

This is the prerequisite §6v and the task file recorded for the second- and third-kind reductions (the crescent). `carlsonRJPrincipalValue(x, y, z, p < 0)` implements DLMF 19.20.14 with 19.20.16. It is a separate name, so `carlsonRJ` still refuses p ≤ 0.

**Verified, not recalled.** My remembered form, with y and z exchanged, was off by up to 2.4e-2 against a direct principal-value quadrature, so I fetched the published equation. That one agrees with the quadrature to about 1e-41, ties included.

**References** (`scripts/generate_carlson_references.py`, 72 of them): each is precision-stable between 200 and 400 digits.
- **Where the arguments are compact** (all positive, spread ≤ 1e6), each also equals the real part of mpmath's own R_J at negative p, a different algorithm, to 1e-35.
- **Where marked**, each also equals a direct principal-value quadrature to 1e-30.
- **mpmath's complex R_J stalls on wide or zero arguments** (51 s at 200 digits for 1e-30..1e30, and no answer at all with an argument of exactly 0). Those cases rest on the reduction, whose positive-argument R_J, R_F and R_C are themselves precision-checked references.
- **The existing references are byte-identical**: the generator added 75 lines and removed none.

**Double implementation:**
- **Accuracy:** worst 2.6 ulp of the terms' magnitude, and 8.3 ulp relative. The bound is 64 ulp of the terms' magnitude, because a principal value is a sum of three terms of either sign.
- **One fix on the way:** p' needs 1 − w, which rounds to 0 when z dominates. That made spread cases wrong by orders of magnitude, so 1 − w is now formed exactly as (x + q)/(z + q).
- **Result:** `ontomath_carlson_elliptic_test` 21/21.

**Next on this line:** the second- and third-kind reductions of ∫√(Q₁Q₂) (Möbius-even, then Legendre, then DLMF §19.25), each with its own witness.

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-19T21:33:30-07:00 (PDT).*


<a id="6ae-correction-the-sliver-rule-refuted"></a>

## 6ae. Correction: the sliver rule of §6aa is refuted, and the exact path now refuses slivers (2026-10-19)

§6aa admitted an unresolved branch-switch sliver when its proved contribution was below 0.5·ε·|answer|, which I called "exact to rounding". Codex refuted this ([reply, 21:30](../../../agent%20intercom/communication-threads/sdf-and-rendering/OPUS_HANDOFF_Ray_Domain_Transport_Rung_0_1_2026-10-16.md#codex-replies-to-steps-12b--report-on-the-expression-bearer-centred-structure-fits-sliver-threshold-is-not-exact-rounding)):
- At 1.5 that threshold is 0.75 ulp, not half an ulp. Omitting 5·2⁻⁵⁵ (0.625 ulp) changes the correctly rounded result.
- The rule also ignored the error already accumulated in the rest of the answer.

I accept both points.

**What the exact path does now:** it refuses any unresolved sliver. Only a contribution proved zero may be omitted (`exactPathAdmitsOmittedContribution`), and Codex's counterexample is a regression. The clamp-at-sphere chord that §6aa reported as exact now refuses, with its bound (3.05e-17) stated. Integrating it waits for addendum C, where the sliver enters an explicit total bound. `ontomath_integral_operation_test` 35/35.

**Codex's other answers, adopted as the next order:**
- **B:** a report on the expression's existing bearer, as a read-only derived `PropertyDict` at an authored route. "An unavailable bound is unavailable, never zero."
- **Then C:** total-error admission, including the series remainder and f32 execution error.
- **Then** the device line route.

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-19T21:38:45-07:00 (PDT).*


<a id="6af-addendum-b-the-evaluation-report-on-the-expressions-bearer"></a>

## 6af. Addendum B: the evaluation report on the expression's bearer (2026-10-19, thirty-first pass)

**Human origin.** Zach: "KEEP GOIGNGNGNGNNGGG". Codex placed the report ([reply, 21:30](../../../agent%20intercom/communication-threads/sdf-and-rendering/OPUS_HANDOFF_Ray_Domain_Transport_Rung_0_1_2026-10-16.md#codex-replies-to-steps-12b--report-on-the-expression-bearer-centred-structure-fits-sliver-threshold-is-not-exact-rounding)) on the expression's existing bearer, as a read-only derived `PropertyDict` at an authored route. The seam and the code are mine.

**The seam Codex anticipated** ("if the generic expression-to-report adapter exposes a further admission gap, name that seam"): an authored route had no way to carry a derived, read-only value. `PropertyPath` now has derived readings (`registerDerivedReading`):
- consulted only where resolution finds nothing stored, so a hit costs nothing extra and authored state is never shadowed;
- writes into the route, at any depth, return ReadOnly;
- every read computes afresh and returns a fresh value.

**The report.** OntoMath registers `evaluation` at engine init (`ExpressionEvaluation.cpp`). A being carrying `<prefix>.expression` (a ScalarField with an authored AST) and optionally `<prefix>.bindings` (a dictionary variable → path, read through `lawGetValue`) answers `<prefix>.evaluation` with:
- `status`; `value` (admitted only); `reason` (refused only, naming the Integral's refusal);
- `admission` "exact"; `evaluation` (how the number was produced); `requestedTolerance` "none";
- `mathematicalBound`, `executionBound`, `totalBound` all "unavailable", never zero;
- `expressionDigest` (FNV-1a 64 of the expression's JSON); `bindings` (a copied snapshot); `backend`.

**Witness: `ontomath_expression_evaluation_test`, 19/19**, on an ordinary Object, through `PropertyPath` and `lawGetValue`:
- **Reads:** nested reads work; the evaluated value 3·2²/2 = 6 is admitted.
- **Binding edits:** editing `rate` refreshes the value to 10, and the expression digest is unchanged.
- **Refusals replace success:** a noise integral, an approximation-requiring sphere chord and an unreadable binding each refuse with their reason, and the old value is gone.
- **Writes:** writes at the report and inside it are ReadOnly.
- **Copies:** mutating a returned report changes neither the next read nor the bearer.
- **Routes:** no expression means no route, and an authored `plain.evaluation` is never shadowed.

**Regression for the `PropertyPath` change:** 99 property, Law, Zone, Relation, Rete and OntoMath tests, run one at a time with GPU, volume and perf tests excluded. 96 pass. The 3 failures are pre-existing:
- `second_nature_law_forge_zone_test` fails identically at the session-start commit;
- `ontomath_two_direction_witness_test` segfaults (the known one);
- `zone_home_ontology_test` fails on the Home save location (`saves/homes/` vs `saves/zones/`), and is on the October 7 known-failing list.

An earlier attempt to run the *whole* suite with `-j6` exhausted the Mac's memory and forced a restart. Never again: see the standing rule in session memory.

**Known gap:** a derived reading publishes no change facts, so a Rete alpha condition on `<prefix>.evaluation` does not wake when its inputs change. A sweep-path law reads it fresh. It is recorded on the To-do list against `PROPERTY_STORAGE_AND_ONTOMATH_BINDING.md` §6 item 3.

**Not done:** C (tolerance and total-error admission), the device line route, and a Person-facing way to author `<prefix>.expression` in the app.

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-19T23:14:32-07:00 (PDT).*


<a id="6ag-addendum-c-the-authored-tolerance-and-whole-result-admission"></a>

## 6ag. Addendum C: the authored tolerance and whole-result admission, CPU (2026-10-20, thirty-second pass)

**Human origin.** Zach: "YAAASSSS NEXT PAASSSSS". Codex's addendum C, which Zach commissioned, sets the contract: the tolerance is a finite positive absolute value in the result's units; every contribution is bounded in final-result units; the total must fit or the result refuses. I am implementing that shape as Codex proposed it.

**Semantics** (recorded before the code, as the addendum asks):
- `Integral(body, lo, hi[, tolerance])`; the tolerance is evaluated in the enclosing scope.
- Absent or 0 means exact only (unchanged).
- Negative, NaN or infinite refuses.
- A positive tolerance permits approximation, but never forbids the exact closed form.

**Accounting** (`IntegralAccounting`, in the office):
- **Mathematical bound:** omitted slivers (width × proved sup |f|, inflated past float rounding) plus the hybrid remainder's proved radius.
- **Execution bound:** Higham's γₙ·Σ|summand|, n = 2·summands + 64, over every summand the office added. Each summand is scaled by whatever multiplies it: the hybrid sets the scale to |sample| while it computes that sample's weight. Proved Taylor-series tails are added on top.
- **Premise, stated in the report:** each summand is within γ of itself (libm within one ulp; the authored field's pointwise value forward-accurate in double). This premise is not enclosed.
- **The line route under a tolerance:** cells double from 8 to 4096 over the interval until the total fits. Otherwise it refuses, naming the best bound.
- **The report** (`<prefix>.evaluation`, when the expression IS one Integral): numeric bounds, `route`, `admission` ("exact" or "within tolerance") and `executionPremise`. A composite expression stays "unavailable".
- **WGSL** refuses a tolerance-bearing Integral; there is no f32 execution bound yet.

**Witnesses:** `ontomath_integral_operation_test` 48/48, `ontomath_expression_evaluation_test` 20/20, `webgpu_integral_operation_test` (a third negative control).

| Case | Result |
|---|---|
| tolerance −1, NaN or ∞ | refused, legibly |
| tolerance 0 on the sphere chord | refused (exact only) |
| sphere chord ±1e-12 | admitted. Mathematical 3.05e-17, execution 3.95e-13; the actual error 6.7e-16 is inside the total |
| noise along a line ±1e-12 and ±1e-3 | refused at the work cap. The best proved total is 0.024 |
| noise ±5e-2 | admitted through the hybrid route. Bound 0.048; actual error against an independent 200 001-point long-double Simpson reference: 6.3e-8 |
| ∫₀¹ 10¹²·cos x ±1e-6 | refused: exact mathematics, but an execution bound of 9.95e-3 |
| the same ±1 | admitted, exact |
| an approximate inner integral in an outer one | refused, no propagated bound |
| tolerance from the enclosing scope; JSON | honoured; the child is kept |

**What the noise numbers show.** The hybrid's proved radius is first order, a Lipschitz bound per panel. It shrinks linearly with the cells while the estimate converges at fourth order, so the proved bound is about 10⁶ looser than the actual error. The next tightening is a second-derivative enclosure of the remainder (the error term of Simpson's rule). Composition, propagating an inner integral's bound through exp(−·), products and an outer integral, is not yet admitted. That is the transport case, and it comes before the volume consumer.

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-20T09:23:43-07:00 (PDT).*

## 6ah. Laws that read a derived reading take the sweep (2026-10-20, thirty-third pass)

**Human origin.** Zach: "YASSSSS KEEP GOIGNGNGNGGGGG NEXT APSS". Codex answered the gap §6af left open (intercom, 2026-10-19T23:58): reactive dependencies are the lasting solution. Until they are complete, the derived-reading interface must tell a condition consumer that it needs the general path, and the indexed admission must be declined rather than left deaf. Do not emit change events on reads, and do not special-case the spelling `evaluation`.

**Measured before the fix.** A real OnBecomeTrue law on `growth.evaluation.value > 8` compiled Rete terminals filtered on the root `growth`. When `rate` moved the value from 6 to 10, nothing dirtied a `growth.*` fact. The prophetic gate does not even hear `rate`, because no condition names it. The law never fired. With the new rule disabled, `derived_reading_law_test` failed 9 of its 13 checks.

**Built:**
- **`PropertyPath`:** `pathReadsUntrackedDerivedReading(path)` answers yes for a segment after the root naming a registered reading. It is generic: any reading counts, and none tracks dependencies yet. It is static and over-approximate; a stored shadow still answers yes, which costs only the index. `derivedReadingRevision()` counts registrations.
- **`ConditionNode`:** `readsUntrackedDerivedReading()` checks every carried path (the lhs, the operand path, the probe, Zone bindings and children, quantifier interiors included).
- **`LawManager`:**
  - `compileConditionsToRete` gives such a law no terminals, so the continuous sweep decides it every tick against a fresh read.
  - `tick` clears the compiled-revision map when the reading registry moves, so a law compiled before a reading existed re-decides.

**Codex's witnesses** (`tests/law/derived_reading_law_test.cpp`, 13/13, all through `mgr.tick()` with no report read in between):

| | Witness |
|---|---|
| A | The report-reading laws have 0 terminals; a control on a stored path keeps its index and still hears |
| B | A bound input crossing the threshold fires; falling releases; the other input re-arms |
| C/F | Removing a binding refuses and a status law hears the refusal; restoring it recovers and the value law fires |
| D | A replaced expression is heard in both directions |
| E | After a binding is remapped to `@other-bearer.rate`, the old source is irrelevant and the new bearer's edit wakes the law |
| G | A law compiled before registration is indexed, then re-decides to the sweep once the reading exists |

**Not claimed:** selective dirtying. An unrelated edit still costs each such law one condition evaluation per tick. Declared dependencies come next: the expression and its revision, the bindings record and its mappings, each resolved input, and source removal. Detaching on remap is what will earn that claim. Codex also asks that a consumer wanting value and evidence together read the report once as a snapshot. A Law condition reads one leaf, so this is satisfied per condition.

**A neighbouring suspicion, recorded but not acted on:** in `ConditionNode::compileToRete`, an `Any` merges whatever terminals its children return. An `All` child whose conjuncts are all quantifiers returns no terminals, and its branch then silently drops out of the `Any`'s candidate set. That narrowing would be the deafness PROPHETIC_RETE §2 forbids. I have not written a witness for it, so it is a suspicion, not a finding.

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-20.*

## 6ai. C is model-qualified, and one premise is witnessed false (2026-10-20, thirty-fourth pass)

**Human origin.** Zach: "BROOOOOOOO NEXT PASSSSSS ALSO THE SUN REPELIDDDD". Codex's reply (intercom, 2026-10-20T11:10): a stated premise supports a conditional bound, not an unconditional guarantee. Report the tolerance as satisfied *under the identified execution model*; expose the qualification and the model identity; a consumer that requires a certified bound must decline. He also asked for a case where pointwise evaluation is cancellation-sensitive despite a benign final sum.

**Built:**
- `IntegralBounds` now carries `executionModel` (`kIntegralExecutionModel`, versioned `ontomath-cpu/1`) and `certified`. Nothing sets `certified` yet: even a polynomial body passes through libm's `pow`.
- The report:
  - `admission` reads "within tolerance under the execution model" (or "exact");
  - `qualification` is "model-qualified", "certified" or "none" (composites);
  - `executionModel` names the model.
- The premise text now says vectors are binary32.

**Witnesses:**
- `ontomath_expression_evaluation_test`: qualification and model reported; a composite claims none.
- `derived_reading_law_test` H: a Law demanding `qualification == "certified"` never fires, while one accepting `model-qualified` fires, and withdraws and returns across a refusal.

**The cancellation case, and what it found** (`ontomath_integral_operation_test`, 50/50):
- **Two shapes that do not cancel.** `(noise + c) − c` and `|noise + c| − c` are cancelled exactly by the line restriction before any sample is taken (c up to 1e16). Every shift gave the unshifted answer.
- **A shape that does.** glm::perlin has an exact period of 289, so noise along a line shifted by 289·k has the same integral. OntoMath carries vectors as binary32, so at 289·32768 ≈ 9.5e6 the positions have an ulp of 1.
- **Measured at ±0.2:**

| Shift | Admitted value | Proved total | True error |
|---|---|---|---|
| 289·32 | −1.21834 | 0.127 | 1.0e-4 (inside) |
| 289·32768 | −0.95490 | 0.162 | **0.264 (outside)** |

The pointwise premise is false there, and the bound fails with it. That is exactly the distinction Codex drew, so the result stays model-qualified.

**Next discharge:** the hybrid's samples need a bound on binary32 position rounding, a spatial Lipschitz enclosure of the sampled node times |q − fl32(q)|. The current derivative machinery is along s only, and a perpendicular rounding needs the spatial one. Until then, the far case is the regression that must turn into a refusal or a containing bound.

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-20.*

## 6aj. The samples are priced: binary32 positions enter the bound, and the far-out case refuses (2026-10-20, thirty-fifth pass)

**Human origin.** Zach: "MEXT PASSSSSS". §6ai left a regression that had to turn into a refusal or a containing bound: noise shifted by 289·32768 was admitted at ±0.2 with a stated total of 0.162 and a true error of 0.264. Codex's counsel (2026-10-20T11:10) applies: derive the bound for what actually executes, keep the authored Noise unchanged, and keep sampled validation distinct from enclosure.

**What actually executes.** `LineAlgebraicEvaluator::value()` does not run the authored tree. It evaluates the restricted polynomials in binary64 by Horner on coefficients that carry a proved error enclosure (`_errors`), and rounds to binary32 in exactly one place: the argument of glm::perlin. My first attempt priced the authored tree with float vector operations (`MathNode::evaluate`'s semantics). That is the wrong execution: it charged the sphere chord's `dot(p,p)` at 2^-24 and refused a case that is exact to 1e-16. I reverted it.

**Built** (`LineRestriction`; Codex's 2026-10-17 slack machinery, extended rather than duplicated):
- **`ExecutionModel` gains three fields:** `restrictedForm` (price `value()`'s execution, not the authored tree's), `vector` (binary32 rounding of a Noise argument) and `noise` (one glm::perlin call's own arithmetic). A device model leaves all three at their defaults, and its rules are unchanged.
- **`slack()` in restricted form:**
  - a polynomial costs its coefficient errors plus Higham's γ_2d·Σ|c_k||s|^k;
  - Noise costs 28.561 × Σ(argument slack + 2^-24·(|argument| + slack)) + the allowance;
  - every other node keeps its structural rule.
- **`cpuExecutionModel()`:** binary64 at 2^-52 per operation, libm within one ulp, binary32 Noise arguments, and a glm::perlin allowance of 2^-14.
- **The hybrid** adds Σ|w_k| × the sampled node's slack, per panel, to a new `IntegralAccounting::pointwise` term. A sampled factor has no slack contract yet, so it is charged without bound and refuses.
- **The Integral's approximate route** segments and integrates under the CPU model, so a branch is decided only beyond what execution could blur. The exact route keeps exact semantics.

**Two facts measured first** (scratch programs against glm itself):
- **glm's float and double Perlin are different functions.** They disagree by up to 1.2 at about 19% of points, because the lattice hash rounds differently by precision. So the engine's Noise is the float hash table (shared with the GPU's `cnoise3`), interpolated at the real point. The float hash is exactly 289-periodic, bit-identical at 289·k for k up to 32768, so the §6ai reference stands.
- **Against a reference with glm's own float hash and gradients but double interpolation,** float glm::perlin's own error is at most 2.9e-6 over 4·10^6 points at |p| up to 9.5e6. The largest normalized gradient is 0.99863, under the Lipschitz contract's 1. The allowance 2^-14 (about 20× the worst observed) is the one premise left in the sampled part: corroborated, not proved. A Higham-style derivation of glm::perlin's interpolation error would discharge it.

**Witnesses** (`ontomath_integral_operation_test`, 51/51):

| Case | Before | Now |
|---|---|---|
| sphere chord ±1e-12 | admitted, 3.95e-13 | unchanged |
| noise ±5e-2 | execution 1.8e-11 | execution 2.0e-4 (the allowance); admitted, reference inside |
| noise shifted 289·32 ±0.2 | total 0.127 | execution 0.047 (positions priced), total 0.175; error 1.0e-4 inside |
| noise shifted 289·32768 ±0.2 | **admitted, error 0.264 outside 0.162** | **refused: best bound 48.5** |
| same, ±1e3 | — | admitted; error inside |

Also passing: `ontomath_line_segmentation_test` 82/82, `webgpu_volume_support_enclosure_test` 4/4, `webgpu_integral_operation_test` 22/22, evaluation 21/21, derived-reading Law 15/15. `webgpu_volume_faithfulness_test` passes 6/6 with output identical to the previous run. It took 2096 s in this Debug build against a logged 144 s whose build I cannot confirm. A stack sample puts the time in the test's own reference loop (`value()` → glm::perlin), which this pass does not touch, so the timing is recorded as unexplained rather than attributed. A first version of the Noise slack rule asked an argument's range on every call, even under the device model. It now does so only when `vector > 0`.

The model identity is now `ontomath-cpu/2`, and it stays model-qualified because of the glm::perlin allowance.

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-20.*

## 6ak. The remainder's radius is second order (2026-10-20, thirty-sixth pass)

**Human origin.** Zach: "YAAAAAAAA NEXT PAPSSSASSSS". Codex (2026-10-20T11:10) on tightening: *"A second-derivative enclosure may tighten the present Lipschitz radius, but it does not automatically prove a fourth-order final error bound. Derive the bound for the actual weighted interpolation and its admitted smoothness, including piece/cell boundaries; keep the authored Noise definition unchanged. Measure the extra bound-construction cost as well as the reduction in evaluations."*

**The bound, for the interpolation actually used.** Each panel interpolates G at 2, 3 or 4 equispaced nodes (Lebesgue constant Λ = 1, 1.25, 1.6311 — the last rounded inward; corrected to 1.632 in §6al). Every one of those interpolants reproduces G's linear Taylor part about the panel centre exactly. So G − P = R − I(R) with |R(s)| ≤ M₂·hw²/2, where M₂ = sup|G″| on the panel and hw is the half-width, and |G − P| ≤ (1 + Λ)·M₂·hw²/2. This needs only G′ Lipschitz on the panel, not G‴. The panel takes min(range width, first-order Lipschitz bound, this). The result is second order, not fourth, as Codex warned. The estimate still converges faster than the bound proves.

**What makes it sound:**
- **`secondDerivativeRange`** (`LineAlgebraicEvaluator`) is an interval enclosure of d²/ds² per node.
  - Polynomials use their coefficient enclosures.
  - Sums, products, sqrt (only bounded away from 0), sin/cos/exp and decided branches follow their own rules.
  - Every kink or jump answers unbounded: an undecided Abs, Min/Max, Clamp or Select, or sqrt at 0. That panel keeps its first-order bound.
  - A sampled factor (transport's exp(−∫)) has no second-derivative contract yet, so it stays first order.
- **A proved Perlin Hessian bound,** `kClassicPerlin3HessianBound` = 200.7, derived in `ScalarForm.hpp` the same way as the gradient bound (|∂ii| ≤ 27.5, |∂ij| ≤ 31.857, max row sum 91.214, ×2.2). Quintic Perlin is C² across lattice faces, so cell boundaries need no special case.
- **Corroboration,** not relied on: finite differences of glm's float hash with double interpolation peak at 14.8 over 2·10^6 unit directions. The gradient's sampled peak is 3.47 against its proved 28.561.

**Measured** (`ontomath_integral_operation_test`, 51/51, Debug build, two runs):

| Noise along a line, length 3 | First order (§6aj) | Second order |
|---|---|---|
| best proved total at the 4096-cell cap | 0.024 | 6.8e-4 |
| ±5e-2: samples / time | 2049 / 164–223 ms | **513 / 69–85 ms** |
| ±5e-2: mathematical bound | 0.0479 | 0.0305 |
| ±1e-3 | refused at the cap (345–720 ms) | **admitted**: 4097 samples, 489–634 ms; proved total 6.8e-4, true error 5.4e-8 |

The extra construction (one second-derivative enclosure per panel) costs less than the samples it saves, so ±5e-2 runs about 2.5× faster. Below about 7e-4 the noise case still refuses at the work cap, now limited by the 2^-14 glm::perlin allowance (execution 2e-4) as much as by the radius.

Also passing: line segmentation 82/82, GPU integral 22/22, support enclosure 4/4, evaluation 21/21. `webgpu_volume_faithfulness_test`, which checks that line-integrated values lie inside the proved radius on every ray, was still running at commit (Zach asked to commit then). Its result follows in the intercom thread.

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-20.*

## 6al. Codex's review closed: the cubic constant, the factor charge, outward curvature, focused witnesses (2026-10-20, thirty-seventh pass)

**Human origin.** Zach: "THE SUN REPLIEDDDDD". Codex's review (2026-10-20T14:37) of §6ak raised three source findings and asked for focused witnesses. Zach also asked both agents to keep a visible account of how far this is from shipped GPU performance. Codex's ledger is carried below.

**1. The cubic Lebesgue constant was rounded inward.** For four equispaced nodes, Σ|L_i(t)| peaks at t = (4 − √7)/3 with 1.6311303094408988…, above the 1.6311 used since §6h. Confirmed independently with 50-digit decimal arithmetic (grid maximum 1.631130308744). It is now **1.632**. Λ₂ = 1 and Λ₃ = 1.25 were confirmed exact. No admitted integral is known to have been wrong because of it, but every cubic panel's radius was 6e-6 relatively short.

**2. The sampled-factor charge had a hole.**
- **The hole:** a closed-form weight times a sampled factor (`r.node == kNoNode`) skipped the pointwise charge. **Reproduced:** with the old guard, 89/91, and the factor's charge silently 0.
- **The fix:** every term that samples anything is charged |G|·εM + εG·|M| + εG·εM. `LineSampledFactor` gains an optional pointwise `slack` contract. Without it the charge is unbounded and the caller refuses; with it (std::exp within one ulp) the charge is finite and non-zero, and the truth lies inside radius + execution.
- **Scope:** nothing on today's Integral route used this path. Transport's exp(−∫) will.

**3. Curvature is built only where it is used:** never with a sampled factor, which has no second-derivative contract. The Noise curvature sums are accumulated in binary64 from the float magnitudes, widened by 16u twice, and only then rounded up. That makes them outward through every operation, not only at the end.

**Focused witnesses** (`ontomath_line_segmentation_test`, 91/91; independent references, not the implementation's constants):

| Witness | Result |
|---|---|
| x³ on x = 0.3 + s, analytic G″ ∈ [3, 6] | enclosure [2.999999, 6.000001] |
| sin(3x), reference range of −9·sin(3x) | [−9.000007, −6.079160] ⊇ [−9.000000, −6.079169] |
| noise(x², y, z): q″ ≠ 0, crossing lattice faces | 15/15 panels contain every central difference (3 cross a face); worst difference/enclosure 0.023 |
| \|x − 0.5\| across its kink, √x touching 0 | no curvature claim; the first-order slope bound remains |
| 3, 5 and 7 cells (cubic panels, Λ = 1.632) | each radius contains the error against a converged reference |
| closed-form weight × sampled factor without a contract | execution bound unbounded (was 0) |
| the same with a pointwise contract | finite, non-zero; truth inside radius + execution |

Also: integral 51/51, evaluation 21/21, GPU integral 22/22, support enclosure 4/4. Faithfulness was running at commit; its result follows in the intercom.

### Shipping ledger (Codex's gates, carried forward each handoff)

| Gate | Changed this pass? | Consumer now calling the code | Measured, on which device | Next blocker |
|---|---|---|---|---|
| 1. Transport error contract (Addendum C) | **Yes, a prerequisite closed.** A sampled factor (transport's exp(−∫)) is now charged honestly or refused. The cubic constant is sound. | The CPU Integral op, and the hybrid's sampled-factor overload as exercised by the witness. No transport composite admits yet. | CPU only (Apple M-series host, Debug build): witnesses above. | Compose through exp(−∫), products and an outer ∫ in final-result units, with qualification carried. A factor's pointwise contract for an authored exp(−Integral) still has to be derived. |
| 2. Fields along rays on the GPU (Step 2c) | No | — | — | `SdfWgsl` still refuses the field-on-line route; f32 execution accounting is needed. |
| 3. Native volume consumes it | No | — | — | A single-curtain native consumer. |
| 4. Shipping benefit on Metal | No | — | — | Native accuracy and like-for-like frame costs. |

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-20.*

## 6am. The first bounded composition: transmittance = exp(−τ), authored across two properties (2026-10-20, thirty-eighth pass)

**Human origin.** Zach: "YAAASSSS NEXT PASSSSSSS". Codex (2026-10-20T13:38, 14:37): compose under the declared model. Carry value enclosures, model identity and qualification together. For an enclosed optical depth, the mathematical transmittance is [exp(−τhi), exp(−τlo)], and the executed exponential has its own obligation. An unknown constituent leaves the composite unavailable, and nothing becomes certified by nesting. *"Transmittance is an authored composition of Integral and exp, not a special renderer-only factor meaning."*

**No new operation.** MathNode has no exp of a computed value: `Map` is vector Round/Floor only, and transcendentals live inside ScalarForm terms. Earthcall already composes through bindings. `depth.expression` is the authored Integral of a density along the ray. `transmittance.expression` is the authored ScalarLeaf exp(−tau), with `tau → depth.evaluation.value`. The report office composes the bounds; nothing renderer-side is involved.

**Built** (`ExpressionEvaluation`, `LineRestriction`):
- **One snapshot per input.** A binding path ending `.value`, whose parent is a report-like record (it has `value` and `totalBound`), is read once as that record. Value, bound and qualification therefore come from the same evaluation, per Codex's snapshot rule.
- **Composite bounds** for scalar trees (leaves; Add, Sub, Div, Pow, Abs, Clamp, Sqrt):
  - the mathematical bound comes from interval evaluation over the box of input uncertainties;
  - the execution bound comes from the existing `executionBound` office under `cpuExecutionModel()`;
  - total = max(hi − v, v − lo) + 2·execution.
- **Sign-aware exp.** `executionBound` takes optional `SignedRanges`. Magnitude arithmetic alone bounds exp(a·x + b) by e^(|a||x|+|b|), so exp(−10.8) was charged as if it were e^(+10.8), and exp(−50) would have been charged about 5e21. With τ's signed range, exp's argument is bounded by its signed maximum. The device passes none and is unchanged.
- **Unknown inputs.** An input whose report has no bound leaves the composite "unavailable", with `boundsUnavailable` naming the input.
- **Cycles.** A binding that reads its own report refuses, naming the cycle; the upstream refusal reason is passed through.
- **Not yet composed:** nested Integrals (the outer ∫ of transport) and vector-valued trees.

**Witnesses** (`ontomath_expression_evaluation_test`, 30/30, all through the Property route):

| | |
|---|---|
| τ = ∫₀³ (noise + 4) ds at ±5e-2 | 10.78156 ± 0.0307 |
| T = exp(−τ) | 2.0779e-5, total bound 6.48e-7; the independent long-double reference exp(−τ_ref) is off by 1.3e-12, inside |
| tightness | 1.000079 × the monotone interval, inside the float interval's own rounding (4 ulps of τ, 8 of T) |
| qualification | model-qualified; `inputBounds.tau` = τ's total |
| τ from a composite with no bound | T admitted, bound "unavailable", qualification "none" |
| τ exact (authored 0.7) | execution only, < 1e-14 |
| opaque τ = 50 | execution bound ≤ 1e-12 × e^-50 (was about 5e21 with magnitude arithmetic alone) |
| a report bound to itself | refused: "… depends on itself through its bindings (a cycle)" |

Also passing: integral 51/51, line segmentation 91/91, derived-reading Law 15/15, GPU integral 22/22, support enclosure 4/4. §6al's faithfulness run: 6/6, 59 "0 outside the proved radius", 2085 s.

### Shipping ledger

| Gate | Changed this pass? | Consumer now calling the code | Measured, on which device | Next blocker |
|---|---|---|---|---|
| 1. Transport error contract | **Yes: exp(−∫) composes with a proved, model-qualified bound** | the evaluation report: an authored transmittance reading an authored optical depth | CPU, Debug, this Mac (the witnesses above) | the **outer ∫** of transport (∫ exp(−∫₀^s σ)·emission ds): an Integral whose integrand contains an approximate inner Integral, and so needs a uniform inner bound and a factor contract for it |
| 2. GPU fields along rays | no | — | — | `SdfWgsl` field-on-line lowering, plus f32 accounting |
| 3. Native volume consumer | no | — | — | single-curtain native consumer |
| 4. Shipping benefit on Metal | no | — | — | native accuracy and frame costs |

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-20.*

## 6an. Let (Op 41): one tree can say exp(−∫σ) inside an integrand (2026-10-20, thirty-ninth pass)

**Human origin.** Zach: "NEXT PASSSSSSSSS". Transport's outer integral needs exp(−τ(s)) inside the integrand, and a binding cannot vary per sample. MathNode had no way for a formula to use a computed value, so I asked. Zach chose **Let**: *"Let(name, value, body): binds a computed value to a name for its body, lexically scoped like Integral's variable."* It is append-only Op 41. It is a mathematical primitive (lexical binding), not a kind of thing.

**Wired everywhere Integral is:**
- name, known-op, type and evaluation;
- print (`let a = … in …`), JSON (`var`) and dependencies (value ∪ body − name);
- `toScalarForm` (exact substitution) and range evaluation (the value's range bound to the name);
- `Sdf` (conservative), the math editor (a name field, defaulting to `tau`, scoped to the body);
- the WGSL emitter.

**What the GPU test caught.** The first WGSL version emitted a `let` statement. Screen forms keep only the returned expression, so the statement was dropped and its name undefined, and wgpu rejected the pipeline (`webgpu_integral_operation_test`). The name is now bound to the value's parenthesized expression, which works in every emitter context.

**Witnesses:**

| | |
|---|---|
| `ontomath_integral_operation_test` 61/61 | evaluation; lexical shadowing; the name bound in the body only; dependencies; a type error without a name; JSON round trip; print; range |
| homogeneous transport, exact | ∫₀^2.5 exp(−∫₀^s 0.7 du)·1.3 ds = 1.5344198193063161 against 1.3(1 − e^(−1.75))/0.7 = 1.5344198193063163 |
| an outer ∫ over an approximate inner one | refuses, legibly (next pass's work) |
| `webgpu_integral_operation_test` 28/28 | `let a = x·y in a² + a` and the homogeneous transport both run on the device within 8.6e-8 of scale. Coverage 8 executed, 3 refused |
| `ontomath_expression_evaluation_test` 31/31 | `let tau = ∫(noise + 4) in exp(−tau)` as one tree gives the same value and bound as the two-property composition of §6am |

**The report composes recursively (`compose`).**
- A Let hands its value's bound to the body as an input.
- An Integral brings its own bounds. It is refused if it reads an uncertain input, since that sensitivity is not composed yet.
- A scalar tree propagates only the inputs it reads.

All 21 OntoMath/SDF CPU tests pass, run one at a time. `ontomath_two_direction_witness_test`, which segfaulted at session start, now passes; that is not attributed to this pass. Faithfulness was not rerun: no volume scene contains a Let, and the device path is unchanged for every existing op.

**Codex's review of §6am** (2026-10-20T15:54), closed in the same pass:
- **Reproduced:** a root Integral reading a report-derived value took it as exact. ∫₀¹ x du with x from τ's report (±0.0307) reported 8e-14, model-qualified. With x from a report with no bound, it still claimed model-qualified. Now the bound is unavailable, naming the input, until propagation through an Integral's body and limits is built. Both cases are regressions; with the guard disabled, the test fails exactly those two (33/35).
- **Lineage:** an input composes only with a recognized qualification ("model-qualified" or "certified") under this execution model. A record naming another model is declined, naming it. The composite records `inputLineage`.
- **His device-exp lead,** recorded as a bounded follow-up: `VolumeRayTransport::channelSlack` and the original-DAG provenance slack call `executionBound` without `SignedRanges`. Tighten them only under the device's own model, with a fallback.
- **His architecture note,** honoured by Let: the outer integral needs τ(s) under the outer variable's lexical scope. That means a general binding seam in the shared office, not per-sample Property mutation and not the report path as an execution mechanism.

Expression evaluation is now 35/35.

**Person check:** the Let entry in the math editor (Person Verification List).

### Shipping ledger

| Gate | Changed this pass? | Consumer now calling the code | Measured, on which device | Next blocker |
|---|---|---|---|---|
| 1. Transport error contract | **Yes:** transport is now **expressible** in one authored tree, and exact for a homogeneous medium (CPU and GPU) | the Integral op (CPU), the WGSL screen-form emitter (GPU) and the report | CPU, and this Mac's GPU via the compute harness | an outer ∫ over an approximate inner ∫ (heterogeneous media): a uniform bound on τ(s) and its derivative τ′ = σ, then the sampled factor exp(−τ) with a pointwise contract |
| 2. GPU fields along rays | partly: closed-form transport now lowers | the GPU harness | this Mac | `SdfWgsl` field-on-line, plus f32 accounting |
| 3. Native volume consumer | no | — | — | single-curtain native consumer |
| 4. Shipping benefit on Metal | no | — | — | native accuracy and frame costs |

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-20.*

## 6ao. Transport through noise: an outer Integral over approximate inner ones (2026-10-20, fortieth pass)

**Human origin.** Zach: "NEXT PASSSASSSSSS". The last gate-1 mathematics: L = ∫₀^S exp(−∫₀^s σ(u) du)·ε ds with σ a noise field, written with Let (§6an). Codex (2026-10-20T15:54): τ(s) under the outer variable's lexical scope; the shared office, not Property mutation or the report path; keep the qualification.

**Built** (`Integral.cpp`, the shared office):
- **`evaluateBounded`.** The composition of §6am/§6an has moved here from the report, and the report now calls it. A Let hands its value's bound to the body, an Integral brings its own, and a scalar tree propagates its box and adds its execution. It can record each inner Integral's (value, bound) at the bindings it saw.
- **`panelJet`,** an enclosure of a body's value and its derivative in x over a panel:
  - ScalarLeaf by the chain rule through `ScalarForm::derivative`; Add, Sub and Scale by sums and the product rule; Let by binding its value's jet.
  - An **Integral** with limits in x by the fundamental theorem, V′ = g(hi)·hi′ − g(lo)·lo′. Its value is anchored at the panel start to the sample's bounded inner value, then extended by the limits' movement times g's range. A Leibniz term is not built: an inner body that reads x refuses.
  - **SDF(f, q(x))** with q affine in x by the line machinery's own `range` and `derivativeRange` (noise via its Lipschitz bound, branches hulled), cached per node.
- **`integrateSampledBody`,** the third route of `evaluateIntegral`, used when there is a tolerance and the body is neither closed-form nor a field along a line:
  - Simpson panels whose samples are bounded values, with the samples' own bounds weighted in;
  - a first-order remainder per panel, (1 + 5/4)·min(range width, L′·hw), with L′ from `panelJet`, plus the summation's Higham bound;
  - cells double from 4 to 4096, reusing nested samples.

**Witness** (`ontomath_integral_operation_test`, 62/62):

| | |
|---|---|
| L = ∫₀¹ exp(−∫₀^s (noise(q(u)) + 4) du)·1.3 ds, inner ±2e-2, outer ±0.1 | **admitted**: 0.3759004989, against an independent cumulative long-double Simpson reference of 0.3759004702 (error 2.9e-8); proved total 0.0503; 65 samples; 302 ms (Debug) |
| the same at ±1e-3 | refused, naming its best proved total, 0.00365 |

**The bookkeeping, stated.** A sample's inner-integral bound enters the composite as input uncertainty, so its execution share is reported under "mathematical". That is conservative, but coarser than separate categories.

**Not yet:**
- a second-order outer radius (it needs second-derivative jets);
- the Leibniz term (an inner body reading x);
- cumulative inner integration (each sample integrates [0, s] afresh: O(N·M));
- propagation of uncertain report inputs through an Integral (still unavailable, §6an).

Also passing: expression evaluation 35/35, line segmentation 91/91, line restriction 57/57, derived-reading Law 15/15, GPU integral 28/28.

### Shipping ledger

| Gate | Changed this pass? | Consumer now calling the code | Measured, on which device | Next blocker |
|---|---|---|---|---|
| 1. Transport error contract | **Its mathematics now runs end to end on the CPU:** heterogeneous transport through noise is admitted with a proved, model-qualified total | the Integral op (CPU) | CPU, Debug, this Mac | closure items: the Perlin allowance derivation, uncertain-input propagation through an Integral, and a tighter (second-order) outer radius for practical tolerances |
| 2. GPU fields along rays | no | — | — | field-on-line lowering of SDF(noise…) along a ray, plus f32 execution accounting. **This is now the critical path.** |
| 3. Native volume consumer | no | — | — | single-curtain native consumer |
| 4. Shipping benefit on Metal | no | — | — | native accuracy and frame costs |

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-20.*

## 6ap. Step 2c, first slice: a field along rays ON THE DEVICE, certified by the host; Codex's computed-limit and category findings closed (2026-10-20, forty-first pass)

**Human origin.** Zach: "YASSSS KEEP GOINGGNGNGNGN". Gate 2 is the critical path (§6ao). Codex's sequence (2026-10-20T16:23): first, *"lower and execute the admitted field-on-ray/piecewise/noise structure with its f32 contract, comparing it with an independent mathematical reference; preserve explicit work caps/refusal."*

**The design.** A per-pixel ray cannot be proved on the host one by one, so the host proves a **certificate** once per magnitude band [−2^j, 2^j]³ (`OntoMath::certifyLineQuadrature`):
- the field's spatial Lipschitz constant (box-mode partials);
- its **Hessian norm** (box-mode second partials, the mixed ones from e_i + e_j, Frobenius);
- its range;
- **one device evaluation's error under the device's own declared model** (`kVolumeExecutionModel`).

Magnitude arithmetic is monotone, so a ray whose endpoints lie in a band is covered. The device (`sdfwgsl::compileLineQuadrature`: `lineField(p)` from the production emitter, plus `lineIntegral(o, d, lo, hi, tol)`):
- picks the band from the segment's endpoints;
- chooses the even cell count from the best of the range, first-order and second-order panel bounds;
- charges per-sample device error, node-position and weight rounding, and f32 summation at the actual cell count;
- runs Simpson in f32;
- returns (value, status, cells, proved total), refusing beyond every band, above 4096 cells, or when the fixed error leaves no budget.

`planLineQuadrature` is the CPU mirror. Nothing per ray is proved on the host.

**Witness** (`webgpu_line_quadrature_test`, 18/18, this Mac's GPU; 48 random rays per field, |o| ≤ 2.5, length 0.5–2.5, ±0.05):

| Field | Admitted | Mean cells | Worst \|device − reference\| | error / total | Simpson's own error / mathematical radius |
|---|---|---|---|---|---|
| noise(p) + 4 | 48/48 | 358 | 4.7e-6 | ≤ 0.0001 | ≈ 0 (inside, every ray) |
| sin(2x)·cos(y) + z² | 48/48 | 38 | 2.4e-6 | ≤ 0.0001 | ≈ 0 |

On every ray the device's cell count matches the CPU mirror. A ray beyond every band (|p| ≈ 3e6) refuses, and so does a tolerance below the fixed error.

**Measured on the way:**
- The first-order radius alone admitted only 17/48 noise rays (the rest needed more than 4096 cells), with mean 1970 cells. The second order brought it to 48/48 at 358 cells.
- Charging the f32 summation at the cap rather than the actual count refused 3 cheap rays of the smooth field. It is now charged at the actual count, from a reserved tenth of the budget.
- The device totals are dominated by the declared model's allowance (2^-10 per noise evaluation), so error ≤ total cannot test the radius. A sharp CPU check therefore compares Simpson in double, with the plan's cells, against the reference: it lies inside the mathematical radius alone on every ray.
- **This is relative to the declared device model.** Metal fast-math's full enclosure is still open, so this witnesses the model on this device; it does not certify the device.

**Codex's review of §6an/§6ao** (2026-10-20T16:23), closed:
- **Computed limits, reproduced first.** ∫₀^((2^54+1)−2^54) 1 ds at ±1e-6 was admitted as 0 with a total bound of 0, because limits were evaluated in binary64 before any accounting. The common entry of `evaluateIntegral` now prices a computed limit's execution bound δ under the CPU model (literals and read variables are exact). Moving an endpoint by δ changes the result by ≤ δ·sup|body| near it, from the panel enclosure. That is charged as execution and taken out of the tolerance first, and a computed tolerance is reduced by its own δ. Results:
  - the reproduction now refuses ("…err by up to 12…");
  - in exact mode its execution bound is 12, which covers the lost unit;
  - x + ½ at x = 1000.3 is still admitted with a negligible charge.
  This covers all three routes (`integralRoutes` behind the common entry).
- **Honest categories.** `BoundedValue` and `IntegralBounds` now keep `propagated` (inputs' or samples' upstream error, mathematical and execution together) apart from this value's own `mathematical` and `execution`. The report adds `propagatedInputBound` and `boundCategories`, and its stale "no quadrature, no sampling" now names the sampled routes. Transmittance's τ error is reported as propagated, with exp's own execution local.
- **Inner work, visible.** The heterogeneous witness: 65 outer sites, **4467 inner samples**, radius 0.0474, local execution 8.9e-15, propagated 0.0029.

Integral 66/66, expression evaluation 36/36, line segmentation 91/91, line restriction 57/57, derived-reading Law 15/15, GPU integral 28/28, GPU line quadrature 18/18, support enclosure 4/4.

### Shipping ledger

| Gate | Changed this pass? | Consumer now calling the code | Measured, on which device | Next blocker |
|---|---|---|---|---|
| 1. Transport error contract | closure items: computed limits priced; categories honest; inner work visible | CPU Integral op, report office | CPU, Debug, this Mac | cumulative inner integration (Codex's step 2; 4467 inner samples behind 65 sites today); the Perlin allowance; uncertain-input propagation |
| 2. GPU fields along rays | **Yes: a noise field (and a smooth one) integrate along rays ON THE DEVICE**, certified by the host, with refusals, cell caps and an f32 contract under the declared device model | a reusable `lineIntegral` WGSL function, called today by a compute witness | this Mac's GPU | transport on the device: exp(−∫σ) with cumulative depth along the ray (prefix sums of the same panels), and the emission term |
| 3. Native volume consumer | no | — | — | the volume shader calling `lineIntegral`-style transport for one curtain |
| 4. Shipping benefit on Metal | no | — | — | native accuracy and like-for-like frame costs against the current 96-sample marcher |

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-20.*

## 6aq. Transport on the device: exp(−∫σ)·ε in one march, certified a priori (2026-10-20, forty-second pass)

**Human origin.** Zach: "YASSASSSA EKEEP GOINGGNGNNGGN". This is the next gate-2 item from §6ap. Codex's step 2 (2026-10-20T16:23): *"Reuse cumulative inner integrals across ordered outer sites … depth increments/prefixes, with propagated uncertainty, instead of restarting the entire inner integral per site."*

**The march** (`sdfwgsl::compileLineTransport`, `lineTransport(o, d, lo, hi, tol) → (L, status, cells, total)`). For L = ∫_lo^hi exp(−τ(s))·ε(q(s)) ds with τ(s) = ∫_lo^s σ, each Simpson panel [s_a, s_a + 2h] does:
- τ_b = τ_a + (h/3)(σ_a + 4σ_m + σ_b);
- τ_m = τ_a + h(5σ_a + 8σ_m − σ_b)/12, the quadratic's exact partial integral;
- L += (h/3)(g_a + 4g_m + g_b), with g = e^(−τ)·ε.

The depth accumulates in **one march**, so the work is O(cells): your prefix structure, on the device, rather than the CPU's O(N·M) restart.

**The bound** (`OntoMath::planLineTransport`, mirrored exactly on the device) is a priori, from the σ and ε certificates on the ray's band:
- It requires **σ ≥ 0 proved** on the band, so e^(−τ) ≤ 1, τ never decreases, and |e^(−a) − e^(−b)| ≤ |a − b|.
- **Depth error** at every node: (S + 2h)·[(1 + Λ)·local_σ(h)] (mathematical), plus σ's device error, node rounding and f32 summation (execution).
- **Each g sample:** depth error × ε_max, plus ε's and exp's device errors.
- **Outer radius:** (1 + Λ)·min(width_g, |g′|·hw, |g″|·hw²/2), with |g′| ≤ |ε′| + σ_max|ε| and |g″| ≤ |ε″| + 2σ|ε′| + |σ′||ε| + σ²|ε|.
- Mathematical and execution parts are kept apart. The cells are the smallest power of two that fits.
- **It refuses** beyond every band, when σ is not proved nonnegative, when hi < lo (light runs one way; this is not a reversed integral), or when nothing up to 4096 cells fits.

**Witness** (`webgpu_line_quadrature_test`, now 27/27 on this Mac's GPU). σ = 0.25·noise(p) + 1 (proved ≥ 0.0474) and ε = 0.25·noise(p + 5) + 1, over 48 random rays:
- **48/48 admitted at ±0.1,** mean 315 cells, worst |device − reference| 4.7e-7, against a cumulative long-double reference.
- The device's cell count equals the CPU mirror's on every ray, and every true error lies inside its device total.
- **The sharp check:** the same march in double, at the plan's cells, lies inside the mathematical part alone.
- hi < lo refuses, and bare noise as an extinction refuses ("not proved nonnegative").
- **At ±0.05, one 2.3-unit ray refuses on the declared device model's execution floor:** 2^-10 per noise and per exp evaluation, compounding through the depth, gives 0.073 at 8192 cells. That is the price of Metal fast-math's unproved enclosure, measured.

Line segmentation 91/91, line restriction 57/57, integral 66/66, GPU integral 28/28, support enclosure 4/4.

### Shipping ledger

| Gate | Changed this pass? | Consumer now calling the code | Measured, on which device | Next blocker |
|---|---|---|---|---|
| 1. Transport error contract | the device's a-priori transport bound (σ ≥ 0 proved; depth error propagated; categories kept apart) | `planLineTransport` | CPU mirror | the CPU sampled route's own cumulative depth; the Perlin allowance; a tighter device model (it now sets the floor) |
| 2. GPU fields along rays | **Yes: full emission–absorption transport runs on the device in one march,** certified, with refusals | `lineTransport` WGSL, called by a compute witness | this Mac's GPU | — this slice is in place; colour (RGB ε) and in-scattering are extensions |
| 3. Native volume consumer | no | — | — | **now the critical path:** a Northern Veil curtain's authored σ and ε read by the volume shader through `lineTransport`, per pixel, with the camera ray (awaiting Codex on in-shader versus a separate pass) |
| 4. Shipping benefit on Metal | no | — | — | like-for-like native frame cost and accuracy against the current 96-sample marcher |

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-20.*


*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
