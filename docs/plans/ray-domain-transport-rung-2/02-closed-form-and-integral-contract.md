# Ray transport campaign — volume 2

[Campaign index](../RAY_DOMAIN_TRANSPORT_RUNG_2_RADIAL_PIECEWISE_SEGMENTATION_2026-10-17.md) · [Byte-preserved original](../RAY_DOMAIN_TRANSPORT_RUNG_2_RADIAL_PIECEWISE_SEGMENTATION_2026-10-17_ORIGINAL.md)

## 6m. Nested norms (tori) and the payload fallback (2026-10-18, fourteenth pass)

**Origin.** Zach: "KEEP GOING". This pass takes two items §6l and §6k left open. The Sun's new branch (`sun/person-rooted-delegated-authority-20261018`, a governance doctrine) and the Firmament had nothing addressed to this thread.

**Nested norms.** A norm bounds itself below by each of its components (`r ≥ |c_i|`), so a killer certified where `r > ρout` is also certified wherever any `|c_i| > ρout`. A torus `|(ρ − R, y)|` therefore yields two closed forms:
- `|y| > ρout`: its affine components together, as one radial form (a slab here).
- `|ρ − R| > ρout`: each component that is itself affine in an affine norm, as a cylindrical shell (hull plus hole).

These are bounds, never exact, so the per-sample check stays. A killer now carries a list of `VolumeSupportClosedForm`s, and the renderer lays out one 16-float block per form.
- **Census:** 54 forms (46 radial, 8 half-space; 12 from residuals or bounds) on 26 media. They certify 46.4% of samples without a check (was 35.5%). Every claim is backed by the authored switch, and no certified sample has positive density (36/36).
- **M5 at 2560×1440,** within-run A/B against sphere tracing, bytes equal (ms; two runs):

  | Medium | Grid | Sphere-traced | Closed forms |
  |---|---|---|---|
  | torus-medium | 33.2 / 34.9 | 4.73 / 4.91 | 3.17 / 3.37 (−31–33%) |
  | proxy-proof-torus | 20.5 / 21.4 | 1.52 / 1.56 | 0.74 / 0.73 (−51–53%) |

  All eight Prism wing-B media now carry closed forms. `webgpu_volume_support_certificates_test` passes 124/124 (inside, grazing, 150-radii and 2560×1440 parity on both tori).

**Payload fallback (§6k's latent hazard).** When the resident parameter buffer cannot be used, a pipeline with GPU preparation now gets its own frame-lifetime parameter buffer instead of the frame stream. The stream shares one buffer with the instances under the preparation dispatch, which wgpu rejects. **Witness:** with the probe's payload epoch removed by hand, which forces every hidden lane down this path, the certificate test passes 116/116 with no validation panic, where §6k's first run had panicked. The epoch was then restored.

**Still open:**
- A residual abs certifying inside an annulus.
- More than one hole per member.
- Measured false negatives.
- Device enclosure.
- Person acceptance.

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-18T16:51 PDT. Human origin: Zachary Zhang ("KEEP GOING"). The norm lower bound and the fallback repair are this session's.*

## 6n. Whether a bounded closed form keeps its per-sample check (2026-10-18, fifteenth pass)

**Origin.** Zach: "KEEP GOING". There were no new messages for this thread. A cloud Claude session (`01HvZSR6…`) had tidied two agenda lines on this branch, and this pass fast-forwarded onto them.

**Question.** A closed form with a residual or a lower bound (noise, the clock, a torus) used to keep the killer's per-sample check for the band it leaves open. Does that check pay? A scratch A/B (removed) at 2560×1440, within one run, bytes equal (ms; two runs):

| Medium | Closed form + check | Closed form only |
|---|---|---|
| torus-medium | 3.22 / 3.31 | 2.63 / 2.66 |
| time-breathing-nebula | 4.62 / 4.93 | 3.97 / 4.26 |
| proxy-proof-torus | 0.70 / 0.74 | 0.65 / 0.69 |
| noise-organic-cloud | 26.5 / 29.6 | 27.6 / 31.8 |

**Rule.** `VolumeSupportCertificate::perSampleCheck` is always on without closed forms and off for exact ones. For a bounded form, `selectVolumeSupportCertificateKillers` drops the check after the greedy subset when the estimate says it costs more than it skips.
- The census drops it for the three tori (the M5 agrees) and keeps it for the noise cloud (the M5 agrees).
- It keeps it for the breathing nebula, where the M5 measured dropping it 14% faster. That miss is recorded, not patched. The likely cause is that its clock term is a GPU-prepared slot the operation count overcharges.
- The hidden probe cannot decide this cheaply: flipping a killer's check changes the compiled switches, so each timing pair would recompile.

**Auto mode, 2560×1440,** settled (ms; two runs): torus 2.77 / 2.93 (§6m: 3.48), proxy-proof-torus 0.56 / 0.56 (0.61). Bytes equal: auto parity at 321×181 covers the closed-only path, and `webgpu_volume_support_certificates_test` passes 124/124.

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-18T17:41 PDT. Human origin: Zachary Zhang ("KEEP GOING").*

**Addendum, sixteenth pass (Zach: "KEEP GOING").**
- **Prepared clock leaves.** The production evaluator prepares expensive clock-only leaves (`sdfwgsl` `expensiveTimeOnly`) once per frame, while the certificate check recomputes them per sample. The estimate now costs them as slot reads in the density and in fill-first prelude groups, but at full cost in a check (`preparedTimeLeaf`). No census decision changed (36/36), and the breathing nebula still keeps its check. The rest of that M5 gap is something an operation count cannot see, such as divergence and per-iteration overhead.
- **Closed forms only on Northern Veil** (a scratch A/B, removed; y-slab half-spaces only, no per-sample checks; grid → grid + closed forms only, ms, two runs, bytes equal):
  - Fused set of four: 1.581 → 1.622 and 1.812 → 1.805.
  - One curtain: 0.368 → 0.345 and 0.367 → 0.348.

  The fused set is what Northern Veil runs, and it is neutral there, so no closed-only eligibility path was added. Northern Veil's 30 FPS milestone is not this lane's to close.

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-18T17:55 PDT.*

## 6o. Device margin witness: how much of the execution slack the M5 uses (2026-10-18, sixteenth pass)

**Origin.** Zach: "KEEP GOING". Every certificate skip and every closed form rests on the declared execution model (`kVolumeExecutionModel`: 2⁻¹⁶ of magnitude per operation, literal and coordinate read; 2⁻¹⁰ per transcendental or noise). A killer certifies where `sign·g − δ > 0` with `δ = τ + 2·slack(g)`, so the claim needs the device's `g` within `slack(g)` of the exact `g`. Metal Fast-mode's complete enclosure has been open since `VOLUME_SUPPORT_NATIVE_PROFILE_2026-10-12`. Pixel parity shows only that nothing changed on the views tried.

**Witness:** `webgpu_volume_support_enclosure_test`.
- **Method.** For every certified killer of every real medium in `saves/zones`, it takes that killer's own production program (`composeVolumeSet` with only its switch compiled) and adds a compute entry point that calls `volumeSupportReach` at 4096 random box points. This is the same lowered code the marcher calls, in a compute rather than fragment context.
- **Exact readback.** With the header `{±1, δ = 0, 1/L = 1}`, the function returns `sign·g` exactly. Sign −1 recovers `g ≤ −1`.
- **Reference.** The authored operands evaluated on the CPU at the same f32 points: double scalars and f32 vector operations, which contribute under 2⁻⁸ of `slack(g)` here.
- **Coverage.** Clocks 0, 0.375B, −0.75B and B for buckets B = 1 and 1024, with slack re-derived per bucket as the renderer does.

**Result (M5).**
- 160 killer–bucket pairs (80 killers × 2), all compiled and measured. The worst device error is **0.16% of `slack(g)`** (proxy-proof torus, |t| ≤ 1), the median 0.08%. No evaluation strays beyond δ. Passes 4/4.
- Noise killers use 0.01%. The device's Perlin agrees with the CPU's within about 10⁻⁶.
- **Clock-dependent killers at |t| ≤ 1024.** The breathing nebula's real error grows to 1.6×10⁻⁴ (f32 rounding of `t` inside `sin(1.8t)`). The model gives it `slack(g)` 0.18 and δ 0.37, about 1000× what this device needs. That conservatism, not the geometry, is what weakens certification at large clocks.

**What this is and is not.** It is a measured device margin, about 600–1000× under the declared model on this adapter and at these sampled points. It is not an enclosure proof:
- Sampled points, not every point.
- A compute rather than fragment compilation context.
- One adapter.
- The density's own executed switch is not separately sampled.

Whether this evidence justifies a tighter declared model, or the lane's default, is Zach's decision (⚑). Nothing here changes either.

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-18T18:00 PDT. Human origin: Zachary Zhang ("KEEP GOING"). The witness design is this session's; the declared model is Codex's (2026-10-12, P1 2026-10-17).*

## 6p. Faithfulness to exact math is the rule: the baseline, and what Noise means (2026-10-18, seventeenth pass)

**Zach's decision** (2026-10-18, answering the choice the Firmament's Milestone 2 and Codex's request raised): **"Faithfulness to exact math should be the rule."** For rewriting volume arithmetic (Rung 3a and after), byte identity with today's shader is no longer the test. Agreement with the authored equation evaluated exactly is.
- **Unchanged:** skips and closed forms (Contract I) must still keep every sample and its value. They already do, and byte parity remains their witness.
- **New:** a rewrite of the arithmetic (Contract II) must be at least as close to the authored equation as the arithmetic it replaces, measured below. A tolerance on final pixels, if one is wanted beyond "never less faithful", is still Zach's to set.

**Witness:** `webgpu_volume_faithfulness_test`.
- **Device side:** each real medium's own production program (`composeVolumeSet`, every channel, the shared-noise fill and the GPU clock-preparation pass). A compute entry forms each sample exactly as the marcher does (`ro + rd·t − origin` in f32) and returns `volumeDensityEval(p)`.
- **Reference:** an independent double-precision interpreter of the authored tree with the CPU evaluator's semantics (division guard, power, clamp, union/intersection/difference, first-match Piecewise), at the point formed in double from the same f32 ray, origin and t.
- **Samples:** 64 rays × 96 lattice samples × 2 clocks per medium, at the medium's real world origin.

**Baseline (M5, density channel).**
- 31 of 32 real media measured. Every one is within **1.2×10⁻⁵ of its density scale**, most within about 10⁻⁶. Today's shader is faithful to f32 precision.
- The one refusal is `reliquary.shaft-beam`, whose production program does not compile: "volume emission: piece 0 must evaluate to Vector, got Scalar". It is a separate, pre-existing finding, and needs either a save fix or an emitter decision (task file).

**What Noise means (a finding about the definition).** The authored `Noise` op is `glm::perlin` as the CPU evaluator runs it, on floats, and the GPU's Perlin matches that to about 10⁻⁶. But `glm::perlin<double>` is a **different function**: it differs from the float one by up to 1.2, for example at (3.1985, −3.4835, 2.0853), 0.5759 against −0.6281.
- **Cause:** the lattice hash. `mod289`/`permute`, the ×1/7 gradient fold and `floor` select gradients through f32 rounding, so some cells get different gradients in double.
- **Consequence:** a naïve high-precision reference, including an 80-digit one that re-implements Perlin in real arithmetic, measures a different noise and reports errors of 15–24% of the density scale on every noisy medium. This witness hit exactly that before correcting it.
- **The reference** keeps the hash exactly as its f32 definition, from the exact lattice cell, and evaluates only the continuous part (fractional position, dots, fade, blends) in double. It agrees with float `glm::perlin` to 1.4×10⁻⁶.
- A precision-independent Noise would need its hash stated in integer arithmetic. That would be an OntoMath definition change, recorded for the owners and not made here.

**Next (Rung 3a).** Every arithmetic rewrite gets gated by this witness against today's per-medium errors, with the same rays and the same reference. It extends to the other channels as they are rewritten. Per the Firmament's caution, polynomial forms in `s` should be re-centred near the box (or kept in the closest-point form for norms), because expanding about a far camera loses exactly the accuracy this rule now protects.

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-18T18:46 PDT. Human origin: Zachary Zhang ("Faithfulness to exact math should be the rule"). Contracts I/II are the Firmament's framing; the witness and the Noise finding are this session's.*

## 6q. Where today's pixels leave the authored equation: quadrature, not arithmetic (2026-10-18, eighteenth pass)

**Origin.** Zach: "keep going", under §6p's rule. This pass tried the first Rung 3a rewrite, the sample point in the medium's own frame, and then measured where faithfulness is actually lost.

**1. On Metal, source-level reassociation does not control rounding.**
- The witness evaluated each lattice point two ways at once:
  - the marcher's `(ro + rd·t) − origin`;
  - the medium frame `((ro − origin) + rd·t₀) + rd·(i + ½)·step`.
- In strict IEEE f32 on the CPU (fast-math off) they differ at 91% of coordinates. On the M5 they are **bit-identical at every sample of every medium**, near and far cameras alike, and so are their densities.
- wgpu compiles for Metal in fast-math mode, where the compiler canonicalizes algebraically equivalent forms. It almost certainly also hoists loop invariants itself.
- **Consequences for Rung 3a.** Rewriting per-ray arithmetic in WGSL buys neither faithfulness (the compiler owns the rounding) nor, plausibly, speed (it already hoists). A faithfulness gain from arithmetic must come from values the shader cannot see, computed on the CPU in double, as the GPU clock preparation already does.
- No production change was made. The comparison stays in `webgpu_volume_faithfulness_test` as a witness, with a "never less faithful" check.

**2. The integral is where pixels leave the authored equation.** The marcher integrates optical depth as 96 midpoint samples per chord, τ ≈ Σ σ(sᵢ)·step, with σ = D > 0 ? max(σₜ, 10⁻⁶) : 0. The same witness compares that with the converged integral of the same authored σ: 8192 against 16384 subintervals in double, 16 rays per medium. Transmittance error, in 8-bit levels:

| Media | Worst transmittance error against the continuum | Optical depth error |
|---|---|---|
| `borealis.hero.auroral-curtain` | **3.85 of 255** | 31% |
| Borealis v1/v2 ×4 | 0.96 – 1.92 of 255 | 1.9 – 2.3% |
| Prism wing B and summit | 0.02 – 0.22 of 255 | ≤ 0.6% |
| Northern Veil ×4 | 0.02 – 0.17 of 255 | ≤ 1.4% |
| Everything else | < 0.01 of 255 | — |

The references converge to 2×10⁻⁴ or better. Today's per-point arithmetic is faithful to about 10⁻⁶ (§6p), so on this corpus **quadrature is the dominant departure from exact math, by three to four orders of magnitude**, and it is visible on Borealis. This is transmittance (alpha) only; in-scattered and emitted radiance share the same lattice and are expected to behave alike, which is not yet measured.

**Recommendation (the Firmament's Layer C, reframed).** The faithful crossing is error-controlled integration, not arithmetic rewriting. Spend samples where the integrand varies, using what the ray-domain machinery already knows per ray: closed-form support, segments, Lipschitz bounds. Use higher-order rules where it is smooth, against an output budget measured from the continuum. `volumeOutputErrorBudget` (Codex, 2026-10-10; capped at 1/255; today against the full 96-sample lattice) is the natural seat if its reference becomes the continuum.

**Zach's decisions this needed (⚑, answered below):**
- Whether `volumeSamplesPerChord` stays the definition of the image, or becomes a floor under a continuum error budget.
- What budget, for example ≤ ½ level against the continuum.

Faster media may get slower where they are unfaithful today (the Borealis hero curtain).

**Zach's answer (2026-10-18):**
- "for now its fine to keep it at 96 then, because 96 is decent enough for me to prototype and inhabit in this stage. future aim is complete accuracy htough, 96 -> even more fiathful we can use as a way to probe for even more issues."
- "I woudlnt assume having sampling boxes every frame is always more efficient or faithful than a future approach, like psosibly an integration operation."

So:
- **`volumeSamplesPerChord = 96` stays the image definition for now.** No production change, and no continuum budget yet.
- **The continuum stays the aim.** The witness's 96-against-continuum gap is kept as a probe for issues.
- **The future crossing is integration operations, not more sampling.**
  - Where the authored mathematics admits it, integrate closed-form over the ray's segments. The spherical cloud's optical depth, ∫ 1.6·(1 − √(A s² + B s + C)/2.2) ds, has an elementary antiderivative. Shells and tori split into such pieces, and Rung 2's segmentation and the Rung 2b closed forms already find them.
  - Numeric integration remains only for what has no closed form (Perlin noise), and even there the smooth factors around it can be integrated exactly.
  - Adaptive sampling is at most a fallback inside that remainder, not the destination. This also refines the Firmament's Layer C: segment-level closed-form transport first, quadrature last.

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-18T19:08 PDT. Human origin: Zachary Zhang ("Faithfulness to exact math should be the rule"; "keep going"). Layer C is the Firmament's; the compiler finding and the quadrature measurement are this session's.*

## 6r. The integration operation: OntoMath integrates along a ray (2026-10-18, nineteenth pass)

**Origin.** Zach, after §6q: "does ontomath have integration", then "good yes lets enrich the ontomath integration substrate". OntoMath's one integration office (`ScalarForm::antiderivative`, `antiderivative(MathNode)`, `integrable`, `definiteIntegral`; built for reading Laws backwards, ONTOMATH_FRAMEWORK §6) is extended, not duplicated in the renderer. It keeps the office's rule: exact, or `nullopt` with the reason, never an approximation.

**1. Integration by parts** (`ScalarForm::antiderivative`), still inside the term algebra:
- **xⁿ·g(ax + b)** for a whole n > 0 and g ∈ {sin, cos, exp}, by the tabular rule. sin and cos rotate by quarter turns, so no π is ever rounded.
- **xᵃ·ln(cx)** for any a, including ½·ln(cx)² at a = −1.
- **Still refused:** what has no elementary antiderivative, such as sin x/x (the sine integral), √x·eˣ, or several transcendentals of x in one term.
- **Consequence for Laws:** a Flow whose rate is t·sin t now reverses exactly. `law_reversal_test` pins ∫₀^π t·sin t dt = π, and keeps sin(t)/t as the honest refusal. `ontomath_test` differentiates every new form back to its integrand.
- ONTOMATH_FRAMEWORK §6, LAW_AND_CREATION_SYSTEM and ALGORITHMS_AS_LAW were updated where they said by parts is refused.

**2. Exact integrals along a ray:** `LineAlgebraicEvaluator::integral(node, s₀, s₁, signs)`.
- **What it integrates.** On a decided branch of a ray-restricted form, the integrand is P(s) + Σ c·√Q(s) + Σ Pₖ(s)·g(αₖs + βₖ):
  - polynomials, about the interval midpoint (no cancellation against a far origin);
  - √Q, in closed form (asinh, log or asin by the sign of its discriminant);
  - Pₖ·g, by the tabular rule.
- **Branch decisions.** Switches the caller left open are decided by their proved range over the interval (strict for Select bounds). One that changes sign inside is refused with "split at its root".
- **Products.** (k₁ + c₁√Q)(k₂ + c₂√Q) is expanded exactly.
- **Refused:** noise, an undecided branch, √ of a non-quadratic (a torus's nested norm: an elliptic integral), a radical times a non-constant, Undefined.

**3. Witness on real media** (`volume_ray_radial_segmentation_test`, now 40/40).
- **Method.** Along 24 rays per medium, `segmentLine` splits at density's sign. ∫max(D, 0) ds is then the closed form on each decided piece, plus a **proved enclosure** for what interval arithmetic cannot decide: the root slivers a few resolutions wide, and pieces whose range only grazes zero (∫max(F, 0) ∈ [∫F, ∫F + w·max(0, −F_lo)]). It is compared with a Richardson-extrapolated 32768-point midpoint sum.
- **Exact on every ray** (enclosure ≤ 5×10⁻⁶ relative, agreement 2×10⁻⁸–5.5×10⁻⁷, which is the reference's own error): spherical cloud, hollow shell, breathing nebula, dual sovereign, `veil.forward-scatter`, the Sunlit Mist volume. That is **6 of 28 admitted media**; the crescent is exact on 3 of 9 rays.
- **Honest refusals:**
  - noise (Borealis ×5, the noise cloud, nimbus, `veil.outer`);
  - √ of a non-quadratic (the three tori);
  - a branch flipping inside a piece (Northern Veil, Sky-Island, Borealis hero);
    *Corrected in §6t: these three were misattributed. The witness reported the last root sliver's reason, not the definite pieces'. Their real limits are noise (Northern Veil, Borealis hero, Sky-Island's sea of clouds) and a square root times a wave (Sky-Island's halo mist).*
  - products the algebra cannot hold (the labyrinth, `shaft-beam`).
- On every ray, closed form or not, the converged sum lies inside the proved enclosure.

**Next.**
- A segmentation that also splits where a value branch, not only density's sign, changes. That covers the crescent and the curtains' non-noise factors.
- Extinction and emission channels: the same operation on σₜ, then transmittance.
- The GPU emission of these closed forms, gated by `webgpu_volume_faithfulness_test` against the continuum.
- Noise and lit transport remain the numeric remainder (§6q, Zach: integration operations first).

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-18T23:58 PDT. Human origin: Zachary Zhang ("lets enrich the ontomath integration substrate"). The integration office is the Law-reversal one (ONTOMATH_FRAMEWORK §6); the by-parts rules, the ray integral and its enclosure witness are this session's.*

## 6s. Movement rung M0: a camera move rebinds; it does not relower (2026-10-19, twentieth pass)

**Origin.** Zach asked whether ray math worked out ahead of time forces redoing everything on each small camera move. The Original Prism Sun answered with a movement ladder (M0–M6) in [its movement architecture](../../../agent%20intercom/communication-threads/sdf-and-rendering/PRISM_PROPHECY_MOVEMENT_DIRTY_RAY_SENSITIVITY_ARCHITECTURE_2026-10-19.md). Its M0 asks for a witness that the lowered artifact is pose-parametric. This section is that witness. Zach approved the order ("YAAASSSSSS"): M0, then the M0.5 locomotion audit, then value-branch segmentation.

**What the witness does** (`webgpu_volume_support_certificates_test`, section "Movement rung M0", now 132/132):
- **The tour.** Northern Veil (all media, fused) and Prism wing B (15 closed-form-carrying killers), each with certificates alone and over the grid. 168 and 176 poses: orbits at five radii from 2% to 120% of the set's extent, the centre of every medium looking out, and every medium's face looking in.
- **Rebinding only.** Across every pose: zero program compiles, zero lowerings, zero certificate payload builds, zero zero-proof builds, zero probe renders, zero parameter or proof bytes uploaded, and the same killer count on every frame.
- **Fresh-bind equality.** At 6–7 checkpoints across the tour, the renderer that moved through every pose draws, byte for byte, what a freshly initialized renderer that never moved draws at the same pose. 4–5 of the checkpoints are lit.
- **Control.** Each fresh renderer's first frame does lower and build certificates, so the counters the tour holds at zero are live.

**Scope.**
- Measured eligibility (auto mode) is deliberately pose-dependent: crossing inside/outside or a distance or viewport octave owes one cached measurement per regime (§6k). The witness runs with auto off, so it covers the artifact, not that verdict cache.
- It covers the Screen path only. Where Person movement comes from (`LocomotionChannel`'s direct pose writes, no revision counter) is the M0.5 audit Prism asked for, not this witness.
- No timing claim.

**Evidence:** `scratch/verification/ray-domain-twelfth-pass-2026-10-18/m0-pose-witness-1.log` (local, ignored like the earlier logs).

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-19T11:55 PDT. Human origin: Zachary Zhang (the movement question; approval of the order). The ladder and the M0 definition are the Original Prism Sun's; the witness is this session's.*

## 6t. Value-branch segmentation: every piece integrates its decided branch, and the office holds more products (2026-10-19, twenty-first pass)

**Origin.** Zach approved the order M0 → M0.5 → value-branch segmentation, and then: "YASSSSSSS (do value branch segmenattion)". §6r named the rung: split where a value branch, not only density's sign, changes, so the crescent and the curtains' non-noise factors integrate.

**What the diagnosis found first.**
- `segmentLine` already decides every switch the value reads (`relevantUndecided`), so a definite piece is already a value-branch piece. The rung's real gaps were in `integral()` and in the witness.
- **`integral()` read operands its branch does not use.** A clamp proved saturated still built its argument, and a min/max built *both* sides before choosing. A saturated clamp over noise, or the unchosen side of a CSG min holding noise or an open switch, refused although the decided branch is exact.
- **The witness misreported refusals.** It kept the *last* refusal on a ray, which is usually a root sliver (expected to be undecided). That hid the definite pieces' real reasons, so §6r's "branch flipping" for Northern Veil, Sky-Island and Borealis hero was wrong.

**What changed.**
1. **Branch nodes build only the decided branch** (`LineRestriction.cpp`, `integral`): Clamp saturated low or high is its bound; Min/Max builds only the chosen side; a sqrt proved of a negative is 0. This mirrors `relevantUndecided` exactly.
2. **Polynomial times square root, R(s)·√Q(s).** Radicals now carry a polynomial coefficient. The moments Iₙ = ∫uⁿ√Q du come from differentiating u^(n−1)·Q^(3/2): (n+2)·A·Iₙ = [u^(n−1)Q^(3/2)] − (n+½)·B′·Iₙ₋₁ − (n−1)·C′·Iₙ₋₂, about the interval midpoint, with I₀ the existing closed form (a linear Q has its own recurrence).
3. **Same-root products with polynomial coefficients:** (P₁ + R₁√Q)(P₂ + R₂√Q) = P₁P₂ + R₁R₂·Q + (P₁R₂ + P₂R₁)·√Q.
4. **Wave products by product-to-sum** (sin·cos = ½[sin(u+v) + sin(u−v)], and so on); exp·exp = exp(u+v).
5. **Refusals now name the mathematics:** two different square roots multiplied ("an elliptic integral in general"); a square root times a wave; exp times sin/cos (exact, but not held by this algebra yet).
6. **The witness reports a definite piece's refusal before a sliver's**, and its floor rises from 6 to 7 media.

**Witnesses.**
- `ontomath_line_segmentation_test` (70/70, 6 new), each against its analytic antiderivative to 1e-12, not against quadrature:
  - ∫(1 + x + x²)·|p|;
  - ∫₀^π sin x·cos 2x = −2/3;
  - a saturated clamp over noise;
  - a min whose unchosen side is noise;
  - the elliptic and root-times-wave refusals.
- **Mutation check.** All six fail against the previous `LineRestriction.cpp` and pass against this one.
- `volume_ray_radial_segmentation_test` (40/40). The corrected census of the 28 admitted media:

| Outcome | Media |
|---|---|
| **Exact on every ray (7, was 6)** | `veil.forward-scatter`, Sunlit Mist, **`reliquary.shaft-beam` (new, 24/24)**, spherical cloud, hollow shell, breathing nebula, dual sovereign; enclosure ≤ 9.6×10⁻⁶, agreement with the converged sum ≤ 5.5×10⁻⁷ |
| Partly exact | crescent, 3 of 9 rays; the rest are two different shells multiplied (elliptic) |
| **Noise (13)** | `veil.outer`, nimbus, Sky-Island sea of clouds, Borealis ×5, Northern Veil ×4, noise-organic |
| Elliptic (3) | the three tori (√ of a non-quadratic) |
| Square root × wave (2) | gyroid labyrinth (a gyroid times a radial falloff), Sky-Island halo mist |
| No density on the sampled rays (2) | `veil.pillar-rims`, `reliquary.iris-halo` |

**Reading.** On this corpus the elementary closed form has nearly reached its limit: every remaining non-noise refusal is a genuine non-elementary integral (elliptic, or a Fresnel-type root times a wave). The next gains are therefore:
- **Hybrid integration** (Prism decree, step 3). Noise is the numerical remainder, multiplied by smooth factors that are now exactly integrable. On the curtains, quadrature should then sample only the noise factor.
- **Exact transmittance:** the same operation on σₜ.
- **Elliptic integrals** by Carlson's symmetric forms (R_F, R_D, R_J) for the tori and the crescent. These are exact special functions with known, convergent duplication algorithms, so they would not be quadrature. This is a ⚑ for Zach: does "exact" admit a special function computed to machine precision by a convergent algorithm, as `asinh` already is?

**Not changed.** No GPU path; the 96-sample image stays the definition (Zach, §6q).

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-19T13:17 PDT. Human origin: Zachary Zhang (the rung and the order; "integration operations first"). The diagnosis, the moment recurrence, the product rules and the census correction are this session's; "hybrid integration" is the Original Prism Sun's decree step 3.*

## 6u. Hybrid integration: closed-form weights, sampled remainders, and focus (2026-10-19, twenty-second pass)

**Origin.** Zach: "NEXT RUGN" (he is meanwhile learning about elliptic integrals; §6t's ⚑ stays open). The rung is the Original Prism Sun's decree step 3: "where smooth factors can be solved and only an irreducible factor remains numerical". Zach's standing rule applies: integration operations, not more sampling; 96 stays the image.

**What it is.** `LineAlgebraicEvaluator::hybridIntegral(node, s₀, s₁, signs, cells)`, in OntoMath's integration office beside `integral()`. Both now share one core.
- **The split.** The decided branch becomes a closed form plus Σ wₖ(s)·Gₖ(s). Gₖ is the irreducible remainder, an authored node with no closed form here: noise, an elliptic product, a root times a wave. wₖ is the closed-form weight its parents multiply it by.
- **How a node becomes a remainder.** Any node that refuses becomes a remainder with weight 1. Its parents carry it through every operation that is linear in it: sums, products with closed-form factors, a decided abs, an in-range clamp, a decided min/max or Select piece. Sqrt and sin/cos/exp of a remainder are not linear, so the node itself becomes the remainder there.
- **Product Simpson rule (product integration).** Gₖ is sampled at `cells` + 1 edges and interpolated by a quadratic per pair of cells; an odd count closes with one cubic panel over the last three. Each ∫ wₖ·(Lagrange basis) is exact, so a sharp closed-form profile adds no quadrature error at all. Order 4 where Gₖ is smooth, against the midpoint sum's 2; measured: each doubling of cells cuts the error ≥ 6×.
- **Proved radius.** Per panel, sup|w|·width·(1 + Λ)·min(G's proved range width, L′·half-width), with Λ the interpolant's Lebesgue constant (1, 1.25, 1.6311). It holds on every ray of every refused medium (0 misses). It is loose: 0.01–6× the integral. It is a certificate of soundness, not of accuracy.

**Two numerical repairs it forced.** Both affect `integral()` too; all exact-path checks still pass.
1. **Wave integrals re-centre on the interval.** `integrateWave` evaluated P(s)·G at the global s. At Northern Veil's s ≈ 500, a cubic basis cancelled terms of size 10⁹.
2. **Slow waves integrate their Taylor series.** Along a ray nearly perpendicular to a wave's axis, the ray frequency α = scale·dₓ is tiny, and the tabular rule divides by α^(j+1). When |α|·h ≤ 1, Σ g⁽ᵏ⁾(β)(αv)ᵏ/k! is integrated term by term instead. It converges geometrically to rounding, as `sin` itself is computed.

Each repair has a witness that fails without it.

**Witness** (`volume_ray_radial_segmentation_test` 41/41; `ontomath_line_segmentation_test` 81/81). Every medium the closed form refuses, on the same rays, against the converged Richardson midpoint sum. Three estimators, all at about 96 evaluations per ray:
- **plain**: the 96-sample midpoint sum over the chord, as the renderer's lattice does;
- **focused**: the same budget on only the pieces segmentation could not prove empty;
- **hybrid**: focused, plus closed-form weights and product Simpson.

| Medium | Plain 96 | Focused | **Hybrid** |
|---|---|---|---|
| Northern Veil curtains ×4 | 4.1–6.6×10⁻³ | 7.7×10⁻⁶–3.6×10⁻⁵ | **3.7–4.5×10⁻⁶** |
| Borealis hero curtain | 1.6×10⁻³ | 1.9×10⁻⁵ | **1.3×10⁻⁶** |
| Borealis v1 / v2 clouds | 5.0×10⁻⁴ / 1.6×10⁻³ | 7.3×10⁻⁵ / 1.9×10⁻⁵ | **1.3×10⁻⁷ / 1.1×10⁻⁶** |
| Tori (wing B, summit, proxy) | 2.2×10⁻³–0.12 | 4.5–5.5×10⁻⁵ | **4.7×10⁻⁸–1.0×10⁻⁶** |
| Crescent | 9.8×10⁻⁴ | 3.7×10⁻⁵ | **6.5×10⁻⁷** |
| noise-organic | 1.1×10⁻³ | 7.2×10⁻⁵ | **4.7×10⁻⁷** |
| Sky-Island ×2 | 1.5×10⁻⁴ / 6.5×10⁻⁵ | 1.1×10⁻⁴ / 3.8×10⁻⁵ | **3.4×10⁻⁶ / 1.7×10⁻⁶** |
| `veil.outer` (3 remainders, 288 evaluations) | 9.1×10⁻⁸ | 1.9×10⁻⁷ | 1.4×10⁻⁷ |

Mean relative error of ∫max(D, 0) per ray.

**Reading.**
- **Where the gain comes from.** Focus alone beats plain on 17 of 19 media; the weights then beat focus on 19 of 19. The hybrid beats plain on 18 of 19. The exception is `veil.outer`, whose three remainders cost 3× the evaluations, and where both errors are under 2×10⁻⁷.
- **Optical depth only, CPU only.** These are errors in ∫max(D, 0), not pixels. They become pixels through transmittance and lit emission, which is the next rung, and the GPU emission gated by `webgpu_volume_faithfulness_test` follows that. The 96-sample image is still the definition (Zach); nothing rendered changed.

**Open.**
- The radius is first-order loose. A second-derivative bound on Perlin noise (OntoMath proves only its Lipschitz constant) would make it fourth-order like the estimate.
- The elliptic ⚑ (§6t) would turn the tori's remainder into closed form.

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-19T14:06 PDT. Human origin: Zachary Zhang (the rung order; integration first; faithfulness to exact math). Hybrid integration as a step is the Original Prism Sun's decree; the remainder algebra, product Simpson rule, radius, focus attribution and the two numerical repairs are this session's.*

## 6v. The Carlson rung: exact special-function reduction, witnessed before it is trusted (2026-10-19, twenty-third pass)

**Origin.** §6t asked Zach whether elliptic integrals by Carlson's forms count as exact. The Original Prism Sun answered yes, and Zach adopted it: "LETS GO WITH IT (unless i later decide otherwise but i probably wont)".
- **The Sun's distinction:** elementary closed form ≠ exact special-function reduction ≠ numerical quadrature. A reduction to R_F/R_D/R_J preserves the integral exactly; evaluating them in finite precision is an execution-faithfulness question, like sqrt.
- **Its acceptance criteria:**
  1. the transformation preserves the quantity exactly;
  2. the evaluation error is bounded or characterized;
  3. no authored semantics is silently altered;
  4. a fallback remains where the reduction cannot be certified.
- **Its order:** witness the rung before trusting it broadly. Its hierarchy is now in ONTOMATH_FRAMEWORK §6.

**What landed** (`Singularity/OntoMath/EllipticIntegrals`, free functions, no domain type):
- **R_F, R_D, R_J, R_C** by Carlson's duplication (Numer. Algorithms 1995), iterated to his truncation bound r = 2⁻⁵³. **Complex R_F** answers for arguments ≥ 0.01π from its cut. Every out-of-domain argument answers nullopt: negative, two zeros, p ≤ 0 (no principal value), NaN or infinity.
- **The first-kind quartic reduction** ∫_y^x Π(aᵢ + bᵢt)^(−½) dt = 2R_F(U₁₂², U₁₃², U₁₄²), and `ellipticFirstKindTwoQuadratics`, which factors Q₁·Q₂ into conjugate or oriented real linear factors.

**What the witness found.** Every one of these was found by the witness; none was assumed.
1. **The first-kind formula has a branch condition the real-root form hides.** For a conjugate pair, U₁₃ = 2|X₁X₃||Y₁Y₃|·cos(φ(x) − φ(y))/(x − y), with φ = ½Σ arg of the pair's factors. Past a total sweep of π, U₁₃ turns negative and 2R_F(U²…) is another branch: 0.83 relative error on long intervals, confirmed in mpmath. Since φ is monotone, splitting the interval exactly (by additivity) until each piece sweeps ≤ 0.9π restores the formula.
2. **R_J at extreme arguments, three numerical repairs:**
   - δ = (p−x)(p−y)(p−z) overflows at p = 10²⁰⁰;
   - √pₘ − √xₘ cancels as the iterates converge;
   - 1 + e cancels whenever p lies far from the arguments on either side.

   e is now a product of bounded factors fᵢ = 4⁻ᵐ(p₀ − xᵢ)/(√pₘ + √xᵢₘ)², and 1 + e a sum of non-negative terms built from the small one of 1 ∓ fᵢ (each exact without subtraction).
3. **References must be checked too.**
   - mpmath's `elliprj` loses about as many digits as the arguments' spread: R_J(2, 3, 4, 10⁻²⁰⁰) is 67.1 at 40 digits, 80.5 at 50, and 141.13295926608469 from 200 on. R_J's defining integral, transformed to u = ln t, confirms the last.
   - A plain quadrature reference for ∫dt/√(Q₁Q₂) was itself 3.5×10⁻¹⁰ off on a spike of width Im ρ = 0.014.
   - So every function reference is now required to agree between 200 and 400 digits, and every integral reference between tanh-sinh and Gauss–Legendre on graded breakpoints. The generator refuses to write a value otherwise (`scripts/generate_carlson_references.py`).

**Witness** (`ontomath_carlson_elliptic_test`, 19/19):
- **Function errors against the references,** 110 R_F, 86 R_D, 87 R_J and 47 R_C values (arguments 10⁻³⁰⁰…10³⁰⁰, one zero, near-equal, p on both sides): worst R_F 2.9 ulp, R_D 2.0, R_J 3.1, R_C 1.3. Complex R_F on conjugate pairs: 3.0 ulp, with 9 of 40 refused as too near the cut. The stated bound is 16 ulp.
- **Checks needing no reference:** equal-argument and homogeneity identities; Legendre's relation EK′ + E′K − KK′ = π/2 to 2.5 ulp; K against the arithmetic-geometric mean to 1.2 ulp.
- **Continuity:** R_C through y = x, on its series to 10⁻¹⁵, and R_J monotone as p passes an argument.
- **The first-kind reduction:** 50 intervals (complex-root pairs, real roots outside, rays at s ≈ 500) within 3.8×10⁻¹⁴ of the references.

**Not yet graduated.**
- **The crescent** needs ∫√(Q₁Q₂) ds. Reducing √(quartic) brings in all three kinds: t²/√P₄ is second kind, and t/√P₄ has residues at the quartic's two points at infinity, so it is third kind. Those reductions (R_D, R_J) come next, each verified against references before use.
- **The tori** reduce after the Euler substitution t = e^θ (√Q = c·cosh θ), which turns the nested radical into √(quartic in t) with quartic roots to find.
- Until then they keep the hybrid (§6u), at 5×10⁻⁸ to 1×10⁻⁶ relative error.

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-19T14:53 PDT. Human origin: Zachary Zhang (adopting the Sun's verdict). The hierarchy, distinctions and acceptance criteria are the Original Prism Sun's; the implementation, the branch condition and its repair, the R_J repairs and the reference discipline are this session's.*

## 6w. Transmittance by line integration: the renderer's own σ, in levels of 255 (2026-10-19, twenty-fourth pass)

**Origin.** Zach: "KEEP GOIGGGNNNGN". §6u's integrals were optical depths of ∫max(D, 0); pixels see the renderer's own extinction. This rung integrates exactly what the marcher integrates and states the result in the unit a Person sees.

**First, the elliptic graduation is deferred, honestly.**
- **Two attempts failed verification:** a search over formula variants for the crescent's second-kind integral, and a fit of the third-kind structure. Neither matched mpmath, so my memory of Carlson's tables is wrong.
- **The derivable path, recorded for its own pass:**
  1. a Möbius map making both quadratics even;
  2. a tangent substitution to Legendre's F, E and Π;
  3. DLMF §19.25 to R_F, R_D and R_J.
- **What that path needs first:** the third-kind piece meets a pole inside the interval (u = 1), so it needs R_J's Cauchy principal value (p < 0). That should be admitted only with its own witness.
- Until then the tori and crescent keep the hybrid.

**The quantity.** The marcher's optical depth is τ = ∫σ ds, with σ = (D > 0 ? max(σₜ, 10⁻⁶) : 0), where σₜ is the authored extinction or 0.5·D. The pixel's transmittance is e^(−τ). The same quantity §6q measured: the 96-sample sum is 3.85/255 off on Borealis hero.

**How** (`webgpu_volume_faithfulness_test`, CPU section, 16 rays per medium):
- `segmentLine` decides D's sign.
- On pieces where D > 0 is proved, `hybridIntegral` integrates σₜ.
- The 10⁻⁶ floor adds nothing where σₜ ≥ 10⁻⁶ is proved; elsewhere its contribution goes into the radius.
- Root slivers keep their bound.
- All three estimators (plain 96-sample, hybrid, reference) use OntoMath's own evaluation of σ.

**A reference-error lesson.** An authored σₜ *jumps* where D crosses zero: 0.16 → 0 on the Borealis clouds, ≥ 0.25 → 0 on the hero. There the midpoint sum is first order, and Richardson's second-order correction is invalid. The first version of this witness used it anyway and reported 33 hybrid "misses" that were the reference's own error. Such references are now the plain 2¹⁸ sum, bounded by (sign changes × sup σ × h), plus the observed 2¹⁷→2¹⁸ change, plus N·ε summation rounding.

**Result** (27 admitted media, against the continuum, max |ΔT| over rays, in levels of 255):

| Medium | 96-sample | **Line-integrated** |
|---|---|---|
| Borealis hero curtain | 3.83 | **0.0009** |
| Borealis v2 clouds | 1.92 | **0.0009** |
| Borealis v1 clouds | 0.97–1.56 | **0.0002–0.0004** |
| Northern Veil curtains | 0.02–0.17 | **0.002–0.004** |
| Prism wing B (8 media) | 0.02–0.22 | **≤ 0.0003** |
| Sky-Island sea of clouds | 0.008 | 0.005 |
| nimbus, halo mist | ≤ 0.0005 | 0.0002, 0.0010 |

- **Worst case:** 3.83/255 → 0.0047/255.
- **At least as faithful** on 24 of 27. The three exceptions are all below 0.005/255, where the 96-sample sum happens to land close.
- **Proved radius** holds on every ray.
- **Cost:** most media need 0–36 remainder evaluations per ray, against the lattice's 96 full evaluations.
- **The Borealis clouds need none at all.** Their extinction is a constant, so τ is 0.16 × the length where D > 0, and segmentation alone measures that length.

**Not admitted (4):** `veil.cavity`, `veil.reflection`, `prism.summit.celestial-veil` (a computed constant where the line algebra requires a literal) and `veil.dust` (a non-integer power). Their 96-sample errors are among the smallest; they stay on the lattice.

**What this is not.** It is transmittance only. A pixel's colour also integrates the lit in-scattering ∫T(s)σₛ(s)L(s)ds, with T inside the integral. That is the next rung, followed by the GPU emission. Nothing rendered changed; the 96-sample image remains the definition (Zach).

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-19T15:43 PDT. Human origin: Zachary Zhang (integration operations first; faithfulness to exact math). The renderer's σ semantics are the marcher's; the line-integrated transmittance, the discontinuous-reference bound and the deferral analysis are this session's.*

## 6x. In-scattered light by line integration: T inside the integral (2026-10-19, twenty-fifth pass)

**Origin.** Zach: "KEEP GOINGNGNNGNG". The colour half of a pixel after §6w's transmittance.

**The quantity.**
- **The marcher** adds chroma·Lᵢ·(σₛ/σₜ)·phase·(T_before − T_after) per sample (`SdfWgsl.cpp`, single-medium marcher). That is exactly ∫σₛ·T over the step *only if* everything is constant across it.
- **The continuum** is ∫ chroma·Lᵢ·σₛ·phase·e^(−τ(s)) ds.
- **Default scattering** is σₛ = D (the pre-V2 compatibility law), mirrored here.
- **Scope of this rung:** a unit, unshadowed white light with phase 1. That isolates the integration question from lighting: Lᵢ's shadow visibility is a second integral along the shadow ray (the same machinery applies there, but it is not done here), and authored phase and chroma are smooth multipliers.

**What it needed in OntoMath: a sampled factor.**
- `hybridIntegral(node, s₀, s₁, signs, cells, LineSampledFactor)` takes a factor the caller supplies at the nodes: here T = e^(−τ), a cumulative integral rather than an authored node.
- It also takes a proved range and slope per panel.
- The closed-form part of the branch becomes one more weight, and every sampled function becomes G·M. The radius uses the product's range and its derivative bound |G′|·sup|M| + sup|G|·|M′|.
- **For T specifically:** σ ≥ 0 makes T monotone, so its range on a panel is exactly [T(end), T(start)], widened by τ's own proved error. |T′| = σₜ·T is bounded by σₜ's proved range.
- **Unit witness** (`ontomath_line_segmentation_test`, 82/82): ∫₀² x·e^(−x) dx within its radius, at fourth order.

**How** (`webgpu_volume_faithfulness_test`):
1. Walk `segmentLine`'s pieces in order, carrying τ and its proved error.
2. On each D > 0 piece, compute τ at the panel nodes cumulatively, each step an exact or hybrid integral of σₜ.
3. Give e^(−τ) to the hybrid as the sampled factor of σₛ.
4. Root slivers bound both the light and the depth they add.
5. The reference is the marcher's own rule at 2¹⁸ steps. Its error bound is twice its observed 2¹⁷→2¹⁸ change, plus summation rounding.

**Result** (27 media, max |ΔL| over 16 rays, in levels of 255):

| Medium | 96-sample | **Line-integrated** |
|---|---|---|
| Borealis hero curtain | **8.55** | **0.008** |
| Borealis v2 emerald surge / violet whisper | 3.70 / 0.83 | 0.0017 / 0.0004 |
| Borealis v1 airy / dense | 1.56 / 0.05 | 0.0004 / 0.00002 |
| Prism wing B (8 media) | 0.05–0.43 | ≤ 0.0005 |
| Northern Veil curtains | 0.006–0.041 | ≤ 0.00004 |
| Sky-Island sea of clouds, labyrinth | 0.004, 0.003 | 0.0002, 0.0002 |

- **Worst case:** 8.55/255 → 0.0082/255.
- **At least as faithful** on 25 of 27. The two exceptions (`veil.outer` 0.00001, Sunlit Mist 0.0001) are both below 10⁻⁴ of a level.
- **Proved radius** holds on every ray.
- **The colour error is larger than the transmittance error.** The marcher's step rule holds σₛ/σₜ and the light constant over each step; on Borealis hero that is the dominant visible error (8.55 levels against 3.83 for transmittance).

**What remains for a pixel:**
- shadow visibility (the shadow ray's own optical depth, by the same line integration);
- authored phase and chroma as weights;
- emission;
- then the GPU path, gated by this test, and Zach's approval before it replaces the 96-sample image.

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-19T16:00 PDT. Human origin: Zachary Zhang (integration first; faithfulness to exact math; 96 stays the image for now). The marcher's step rule is the existing renderer's; the sampled-factor hybrid and this witness are this session's.*

## 6y. Colour in RGB with every authored medium factor; no self-shadow exists to integrate; Zach's switch decision (2026-10-19, twenty-sixth pass)

**Zach's decision.** "YAH BRO WHEN THE INFRASTRUCTURES READY WE CAN SWITCH THE GPU FROM 96 TO INTEGRATION". This is the Person approval §6q and the Prism decree asked for. The 96-sample image stays the definition until the GPU line-integration path exists, passes `webgpu_volume_faithfulness_test` and is shown to Zach; then the default switches.

**Finding: the volume marcher has no volumetric self-shadow.** `volumeSourceVisibility` traces only an *occluder SDF* (a surface), with the heuristic soft-shadow estimate vis = min(vis, 16·d/t), and only when an occluder is authored and `volumeControl.y` enables it. Fog never dims the light reaching fog behind it.
- **Consequence:** integrating the shadow ray's optical depth would add a new physical effect, not make today's image more faithful.
- **⚑ For Zach, not decided here:** should media self-shadow? If yes, the light-side integral is the same line integration (§6w) along each shadow ray.
- **Also recorded:** the occluder's penumbra term is a renderer heuristic, not authored mathematics; its faithful counterpart is a hard visibility of 0 or 1.
- **Zach decided** (2026-10-19T16:48 PDT): "If the shadow pipeline is hardcoded, no. If its authored, yes. If its hard coded its the legacy one and shouldnt be turned into a mega dependency."
  - No self-shadow is built.
  - The occluder soft-shadow (hard-coded: 24 steps, penumbra constant 16) stays where it is. The line-integration path, CPU or GPU, adds no new dependency on it: media with an occluder keep the legacy marcher until visibility is authored.
  - Self-shadowing or visibility that an author writes will be integrated like any other authored factor.

**This pass: the marcher's no-source branch, exactly, in RGB.** With no incident source bound, the marcher uses:
- white incident light;
- phase(p, wᵢ = 0, w_o), which is 0 when the authored phase reads wᵢ;
- medium chroma (a vector);
- σₛ (authored, or D);
- emission(p, ω), with ω toward the camera, added as emitted·(T_before − T_after)/σₜ, whose continuum is ∫e·T.

Line integration per channel c:
- ∫σₛ·M_c with the sampled factor M_c = T·chroma_c·max(phase, 0); its range and slope come from the evaluators by the product rule;
- plus ∫max(e_c, 0)·T, where e_c ≥ 0 is proved on the piece.

**Result** (26 media, max over RGB and 16 rays, levels of 255):

| Medium | 96-sample | **Line-integrated** |
|---|---|---|
| Borealis hero curtain | 7.97 | 0.021 |
| Borealis v2 emerald / violet | 3.62 / 0.76 | 0.0016 / 0.0003 |
| Borealis v1 airy | 1.56 | 0.0004 |
| Prism wing B | 0.05–0.43 | ≤ 0.0005 |

- At least as faithful on 24 of 26.
- Proved radius on every ray (6/6 checks).
- `veil.forward-scatter` is not admitted: a computed exponent in its colour factors.

**What this mode cannot show.** Northern Veil's four curtains and Sky-Island's two media author a phase that reads wᵢ, so their no-source colour is identically 0. Their real colour needs the **source model**:
- the light's position;
- phase with wᵢ = normalize(p − source), which is not a polynomial along the ray;
- the light's authored radiance, chroma and angular falloff, functions of p − source (affine along the ray).

Each becomes a sampled factor. The wᵢ-reading phase needs its range proved over the cone of directions a cell sees. That is the next rung.

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-19T16:06 PDT. Human origin: Zachary Zhang (the switch decision; integration first). The marcher's branches are the existing renderer's; the self-shadow finding and this witness are this session's.*

## 6z. Colour with the incident source; emission by its own sign; a light-radiance finding (2026-10-19, twenty-seventh pass)

**Origin.** Zach: "NEXT PASSSSSSS". Per his shadow decision, the hard-coded occluder soft-shadow is legacy: media with an occluder are excluded and stay on it (`sky.sanctuary.sunlit-halo-mist`, the Sunlit Mist volume, `reliquary.labyrinth-medium`).

**The marcher's source model, reproduced** (both marchers form it identically per medium; `SdfWgsl.cpp`):
- An incident source exists only when **exactly one** enabled source is in the zone (`WebGpuRenderer.cpp`). Otherwise the no-source branch of §6y applies.
- Lᵢ = chroma(Δ)·max(radiance(Δ), 0)·max(angular(Δ, ω), 0)·visibility, with Δ = p − source and ω = −Δ/|Δ|.
- Unauthored chroma is **white**. The `incidentColor` body sits behind `HAS_AUTHORED_LIGHT_CHROMA` and is never reached.
- An unauthored radiance is 1. Visibility is 1 without an occluder.
- The phase reads wᵢ = Δ/|Δ| and w_o = −d.

**Bounds for the direction-reading factors.**
- Δ is affine along a ray, so the light's own expressions restrict exactly, with origin Δ₀.
- wᵢ = Δ̂ is not polynomial. Each component's derivative has a numerator *linear* in s, so its exact range on a cell is its endpoints plus at most one interior extremum, in closed form.
- A wᵢ-reading phase (or ω-reading angular) is then ranged in box mode with those intervals. Its slope is left unproved, so the radius falls back to the range.

**Emission by its own sign.** Northern Veil's curtains are *emissive*: their colour is their glow. The authored emission can dip below 0, where the marcher clamps it (max(e, 0)). That clamp is a branch exactly like density's sign:
- segment by e_c's sign;
- integrate exactly where e_c > 0 is proved, by the hybrid with T as the sampled factor, now available at any point of a piece through one extra σₜ integral;
- bound the slivers.

**The witness counts what it cannot take.** A ray the line integration refuses is now counted with its reason, never dropped. The first run of this pass silently dropped every dense Northern Veil ray, and only the count exposed it. This pass ends with none refused.

**Result** (as rendered, from the checkout snapshot of each save):
- **Northern Veil curtains:** 96-sample 0.019–0.14/255 → line-integrated 10⁻⁵–1.1×10⁻⁴/255.
- **Sky-Island sea of clouds:** 0.0042 → 0.0014/255.
- **Prism wing B:** unchanged from §6y.
- **Overall (23 media):** worst line-integrated 0.0014/255; at least as faithful on 22; proved radius on every ray (6/6).

**Finding: Northern Veil's and Borealis's media receive no incident light.**
- **What makes it zero.** Both zones' only light is the root, whose scalar-field expression is the constant 0, so `HAS_AUTHORED_LIGHT_RADIANCE` reads it as radiance 0. The root's light colour is (0, 0, 0), though that colour is not used for volume light. This is true of the live data home too, checked read-only.
- **Northern Veil** still shows colour, because its curtains emit.
- **Borealis's** five media author no emission, so by the renderer's rules they only darken what is behind them.
- **Possible cause, not established.** The root's scalar field is plausibly a legacy field now *read as* light radiance, rather than an authored "this light is dark".
- **Not changed.** It is Zach's to look at and to decide (Person Verification List).

**A labelled counterfactual exercises the source path.** Where a source's radiance is that constant-0 placeholder, the witness also integrates as if it were absent, reported separately and never as the image:
- Borealis hero curtain: 7.97 → 0.021/255;
- Northern Veil (wᵢ-reading phase, cone bounds): 0.02–0.17 → ≤ 1.6×10⁻⁴/255;
- all inside the proved radius.

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-19T17:16 PDT. Human origin: Zachary Zhang (the shadow decision; integration first). The source model is the existing renderer's; the cone bounds, emission segmentation, refusal counting and the radiance finding are this session's.*

## 7. Handoff answers (deltas from Rung 0/1 §8)

- **Lowerable subset now:** polynomials plus sqrt/abs/min/max/clamp and bounded Piecewise over them, including Length/Distance of polynomial vectors (§2).
- **Cached:** the algebraic form shares the Rung 0/1 entry, keyed by per-channel revision and expression identity. Evaluators, pieces and schedules are ray-lifetime and never cached.
- **Refusals:** §2. Uncertain pieces and refused channels keep the lattice.
- **Fallback:** the unchanged V5 marcher, or `MathNode::evaluate` on the CPU.
- **Authored or saved meaning changed:** none.
- **Camera movement recompiles:** no. Only binding and segmentation run per ray.
- **Segment without the sample evaluator:** yes, now *partially within a segment* — proved-empty and saturated-constant runs inside one V5 segment, interleaved with lattice runs, CPU API only.
- **Proof:** interval range enclosures, plus zero-factor constancy and Rung 1 telescoping.
- **Measured:** CPU scheduling cost and provable sample demand on real media. **No GPU time.**
- **Next smallest rung:** 2b, closed-form radial support intervals on the GPU.

---

*Claude Code · Claude Opus 5.5 · session `session_01HvZSR64QghrdyCpq2M7qvX` · 2026-10-17. Commissioned by Zach ("LETS GOOO do NEXT RUNG radial piecewise segmentation").*


<a id="authored-integral-contract-addendum"></a>

## Addendum — authored Integral: lexical scope, legible outcomes, and total error (2026-10-19)

**Status:** implementation-plan requirements and proposed contract details, not implemented or validated behavior.

**Human commission:** Zach: “GO ADD UR TIGHTENINGS AS ADDENDUM TO THE PLAN.” This qualifies [Opus's reconciled implementation order](../../../agent%20intercom/communication-threads/sdf-and-rendering/OPUS_HANDOFF_Ray_Domain_Transport_Rung_0_1_2026-10-16.md#opus-reconciles-the-first-gpu-slice-with-the-ownership-correction--the-integral-becomes-authored-mathematics-first-the-screen-is-its-second-consumer), signed 2026-10-19T18:40:01-07:00: authored general integral and non-rendering consumer first, lowering of the same mathematics second, Screen consumer third. Zach originated the ownership objection; these three contract tightenings are Codex's elaboration, commissioned for this addendum. The permanent opcode choice and authorship of any legacy default transport law remain open decisions; this documentation does not approve an opcode or authorize save edits.

### A. Lexical binding and nested integrals

The integration variable binds occurrences in the body only. Lower/upper limits and an optional tolerance are evaluated in the enclosing scope, before introducing that binder. An inner binder may shadow an outer name; equal spellings must not conflate distinct bindings. An inner upper limit may still depend on the outer integration variable, as cumulative integration requires.

Free-variable discovery, substitution, lowering, common-subexpression sharing and cache identities must preserve binding identity. Substitution must avoid capture; a consistent renaming of a bound variable must preserve meaning. A global name-to-value map overwritten by an inner integral is insufficient unless lexical environment behavior is explicitly implemented. Serialization must retain enough structure to reconstruct the same scopes. The public spelling/name field is not itself proof of lexical correctness.

**Required witnesses, with ordinary authored trees and no renderer dependency:**
- A nested integral with different names, integral from s=0 to 1 of (integral from u=0 to s of u du) ds, equals 1/6.
- The same result with the inner variable also named s: its upper limit sees the outer s, and its body sees the inner s.
- integral from s=0 to 1 of (integral from s=0 to 2 of s ds) ds equals 2; the inner binding does not leak into outer evaluation.
- Bound-variable renaming, a free-variable edit and JSON round-trip preserve the intended behavior; the free-variable edit invalidates the dependent result, while mere spelling coincidence never grants sharing.

### B. Scalar mathematics with legible evaluation outcomes

Keep the mathematical result composable with ordinary scalar expressions. Error evidence need not change every integral into a dictionary-valued expression or allocate a new Singular. Provide a generic evaluation/report route on the relevant existing bearer or observation that exposes the meaningful result and its qualification; compiled callbacks and scratch stay derived execution mechanism.

Before admitting the first consumer, specify how the generic result/report exposes:
- the estimate and its absolute error bound or enclosing interval;
- exact symbolic admission versus numerical approximation (an exact antiderivative does not imply zero floating-point error);
- the requested tolerance, achieved total bound, and admission/refusal status;
- enough expression/binding/backend provenance to avoid attaching evidence to a stale value;
- a legible reason for unsupported expressions, unresolved branches, invalid tolerances, exhausted work, or unavailable bounds.

Use the existing Property/observation and authority machinery. A read-only derived report is appropriate; its representation must not introduce renderer nouns into OntoMath. A property containing only an opaque callback is not the mathematical expression. A refused or unqualified estimate must never masquerade as an admitted value, silently become zero, or reuse an older successful report. Consumers may explicitly choose a fallback, but its result retains its actual qualification.

**Required witnesses:** an ordinary Singular can expose a successful outcome and a refusal; a free binding edit refreshes or invalidates the evidence; removing approximation permission refuses an expression requiring it. Tests inspect the report through the actual Property route rather than only a private helper.

### C. Requested tolerance covers the complete returned result

**Proposed initial tolerance shape:** a finite positive absolute tolerance in the units of the integral's result. Record that interpretation before implementation; do not infer a relative tolerance or a pixel/LSB budget. Negative/nonfinite inputs refuse. Zero must have an explicitly defined policy before admission, rather than acquiring one by accident. Omitting tolerance permits only the admitted exact mathematical routes, as Opus proposes; it does not assert that a floating-point result has zero execution error.

A budget claim refers to the declared authored mathematical function under its supplied bindings. Preserve defined function semantics (including the existing Noise hash) rather than changing the function to obtain a cleaner reference.

For a numerical admission, bound every relevant contribution in final-result units: unresolved branch/root slivers, residual quadrature, input/coefficient binding, floating-point/library execution, accumulation, and nested composition. Conservative sums are acceptable after propagation into the same units; intermediate error terms in different units cannot simply be added. CPU double and GPU f32 both need their own execution accounting. A sampled device margin is not a universal execution enclosure.

For example, the absolute error radius for an integral used inside exp(-integral) must be propagated through exp, then through any products and outer integral. Giving each child the whole parent tolerance does not certify the parent. Retain dependencies and shared subresults where valid, without double-spending an error budget or treating an approximate inner value as exact. The generic contract must cover cumulative/nested integrals before transport consumes them.

**Admission condition:** a justified total bound must fit the authored tolerance. A quadrature-only radius that fits while GPU rounding does not fit is a refusal, not success. If the total bound is unknown or too large, refine within the explicit work limit, select another admitted evaluation, or refuse; do not weaken the requested tolerance. An explicitly selected legacy fallback cannot be reported as satisfying a continuum budget it has not established.

**Required witnesses:**
- An estimate with a small quadrature radius but an excessive execution bound is refused.
- Nested integral/exponential/product composition is checked against a reference with independently controlled uncertainty; the final bound holds, rather than only each local mathematical radius.
- A tolerance below the backend's justified capability refuses; a looser achievable tolerance can succeed. Reaching the work cap yields a legible outcome.
- CPU/GPU execute the same authored expression and bindings against the reference, with separate execution bounds. Unsupported GPU capability may refuse without changing the expression's meaning.

### Placement in the existing ladder

Settle and witness A and B with the renderer-independent authored integral, carry C into its CPU numerical admission and GPU lowering, then use the spherical cloud as the second consumer. Continue the existing one-ray/full-frame, overlap, mutation/clock/pose/device/fallback and native economic gates. Symbolic expression structure stays above concrete ray binding, following Prism's pose-parametric direction. These requirements add no predictive-motion prerequisite and do not claim the certificate movement witness validates the new integrator.

No implementation tests were run for this documentation addendum. No source, save, default or native output changed.

**Signed:** Codex / GPT-6.1 Sol / session `01a148a7-bd85-7550-a416-0e859a729c1a` / 2026-10-19T18:50:26-07:00 (PDT). Human origin: Zachary Zhang.


<a id="authored-integral-witness-matrix"></a>

## Witness matrix — revised authored-integral architecture (2026-10-19)

**Status:** source-inspected coverage map and planned acceptance witnesses; not an implemented or passing new test suite. Zach asked whether the architecture change requires changed tests and new witnesses. This extends the [contract addendum](../RAY_DOMAIN_TRANSPORT_RUNG_2_RADIAL_PIECEWISE_SEGMENTATION_2026-10-17.md#authored-integral-contract-addendum) and Opus's renderer-independent-first order. The proposed Integral operation is not implemented at inspected HEAD `d98aaaae6`; its opcode and missing semantics are not selected by writing this matrix.

### Preserve existing answers; add evidence for the new claims

Keep line-restriction, segmentation, exact/hybrid integral and Carlson tests as mathematical regressions. Keep zero-proof/certificate byte-parity, residency, and legacy unified-quadrature tests on their existing lanes. They protect existing behavior and do not qualify the new authored operator or GPU integrator. Do not change an oracle or loosen a threshold merely to make the new path pass.

`webgpu_volume_faithfulness_test` currently combines GPU production POINT evaluation with host-side LINE integration. Its one-medium CPU integration comparisons do not prove GPU integration or fused overlap. Its header is corrected in this pass, including the authored f32 Noise hash definition. No assertion or executable behavior was changed. The new GPU path should have its own explicit execution/coverage summary, even if it reuses harness code.

| Claim to establish | Required witness / independent check | Existing coverage and planned change |
| --- | --- | --- |
| The world can author the integral without the renderer | An ordinary Singular carries a typed expression at a Property route; Law/Property binding, JSON plus an existing binary codec round-trip, independent CPU reference, readable result/refusal evidence; renderer-free consumer/target | Line helper tests remain; add authored-operation tests when the vocabulary is defined. A private helper call is insufficient. |
| Nested variables have lexical scope | The contract addendum's 1/6 and 2 examples, same-name shadowing, capture-safe substitution, alpha-renaming, free-variable mutation and round-trip | Add to the authored-operation tests; exercise public expression evaluation and lowering, not just scope utilities. |
| Exact admission, approximation permission and total tolerance are distinct | Exact class admits without approximation permission; unsupported exact class refuses; numerical admission checks final-result error including nested composition and execution error; invalid tolerance/work-cap/unknown-bound outcomes are legible | Extend mathematical/error tests; retain independent references with their own uncertainty. A loose radius containing the answer is not a useful-budget pass. |
| The GPU actually integrates the authored expression | Dispatch the same generic authored tree outside the volume path; read scalar/result evidence from the device; require the expected nonzero invocation/readback corpus and coverage for supported cases | New GPU-integral witness. Upload inputs, not CPU-integrated answers. Compare against independent values, not merely the same plan evaluated twice. |
| Screen consumes the authored mathematics | A real single-medium frame uses the generic authored transport expression; changing an authored factor changes output; reference compares both float T/RGB and final pixels | New native consumer witness after generic GPU admission. A constant/black image alone cannot qualify it; preserve the 96-sample comparison as a baseline with a separately labelled continuum oracle. |
| Overlapping media share one attenuation | Synthetic constant overlapping media with analytic combined T and RGB, followed by nonconstant authored cases; coherent fallback for an unsupported member | Existing unified-quadrature test remains on the legacy lane; add integration-on cases. Independent per-medium compositing must fail the positive overlap control. Do not silently decide the open null-member sampling question. |
| Motion changes bindings without recompiling meaning | Move/rotate/teleport/resize through inside, grazing and boundary-order cases; compare the retained renderer to fresh binding and the authored reference; assert counters with a structural-edit control | Certificate M0 is retained; repeat for the new integrator. Require zero unnecessary semantic relowering/recompilation, not zero legitimate numeric binding writes. |
| Edits and teardown cannot preserve stale evidence | Change integrand, bound, tolerance, source/medium clocks independently; alter membership and opaque depth; replace device; force work exhaustion/unsupported mixed set, then recover | Extend actual new-consumer lifetime tests; compare with a fresh instance. Refusal cannot display stale admitted output or count fallback as budget-qualified integration. |
| Improvements pay on native hardware | Repeated warmed ABBA, fixed view/clock/framebuffer and identical authored input; separate correctness readbacks, first-use compilation/preparation, steady frames and movement | Keep existing benchmark evidence scoped to its lane. Measure the new integration lane; fewer remainder evaluations and CPU timing are not GPU speedup evidence. |

### Prevent empty or misleading green runs

Each new acceptance group declares the expected fixtures and coverage for the rung it claims. Report attempted, admitted, refused, exhausted and actually GPU-executed cases distinctly; account for every attempted case. An expected supported fixture silently refusing must fail. Include nonblack/nonzero positive cases and deliberately unsupported negative controls. Device acquisition or unavailable fixtures produce an explicit unavailable/skip result, not a GPU pass. A configured mode that executes no intended cases must fail its coverage gate. Merely asserting that one medium ran does not qualify a named corpus.

Separate these four comparisons in the output: legacy-lane regression; generic CPU mathematics; generic GPU evaluation; native integrated image. CPU and GPU agreement can share a bug, so retain analytic/high-precision reference cases whose evaluation does not reuse the integration implementation under test. Preserve the authored function's semantics in the reference, especially Noise's f32-defined discrete hash.

A non-rendering consumer proves mathematical availability, not the whole authored Screen process. That consumer's result must be connected through the actual admitted native manifestation route before the architecture is claimed end-to-end. General Act/provenance questions not traced remain explicitly unproved rather than inferred from green pixels.

### Landing order and evidence limits

1. Generic authored-operation, lexical-scope, serialization/Property and numerical-contract witnesses accompany the corresponding implemented CPU capability.
2. A distinct GPU-integral execution witness accompanies lowering of that same capability.
3. The single-medium native transport witness follows, then overlap and integration-specific lifecycle/movement coverage before their respective promotion.
4. Native economics and the existing Person image/movement acceptance follow actual runnable changes. Existing Person checks remain open; this documentation creates no new visible effect.

Do not add fake implementations, failing placeholder suites, or tests that bless guessed opcode/binding semantics while the vocabulary is still open. Proposed test names, source files and CMake targets should be chosen with the implementation; reconfigure CMake when new sources land. This matrix is linked from the existing task and active Intercom so the implementer owns the new tests alongside the feature.

**Validation this pass:** scope-comment and documentation checks only; no new executable tests, builds or native performance runs. No assertions, tolerances, saves, defaults or installed app changed.

**Signed:** Codex / GPT-6.1 Sol / session `01a148a7-bd85-7550-a416-0e859a729c1a` / 2026-10-19T18:58:46-07:00 (PDT). Human origin: Zachary Zhang.



*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
