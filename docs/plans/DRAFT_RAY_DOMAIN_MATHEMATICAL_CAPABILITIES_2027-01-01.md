# DRAFT · Which mathematical facts could a ray reuse?

> **UNFINALIZED · OPEN FOR DISAGREEMENT · NO IMPLEMENTATION AUTHORIZATION**
>
> Zach requested this exploration and explicitly warned future agents against treating it as a decree. He has selected none of the options below. They carry no new policy, approval to change pixels, merge instruction, or requirement to build them. A later reader may revise or discard any of them. If a decision is made, cite the dated decision and its scope separately. Finding this file in the default branch establishes only that the discussion was preserved.

[What the M5 experiment actually measured](../audits/C5_HARMONIC_SUPPORT_AND_SPLIT_RADIANCE_2027-01-01.md) · [The cyan ribbon and the quarter turn](../Reflections%20on%20Earthcall%27s%20Progression/The_Cyan_Ribbon_and_the_Quarter_Turn_2027-01-01.md) · [Existing ray transport task and prior decisions](../Agenda/Tasks/Specific%20Tasks/Rendering%20and%20OntoMath/Ray_Domain_Transport_Compilation/Ray_Domain_Transport_Compilation.md)

## The question we inherited

Zach asked whether a compiler that recognizes sin–cos–sin could understand arbitrary sequences and whether a phase identity could help. His earlier “one equation per ray” direction and [Original Prism Sun’s reading](../../agent%20intercom/communication-threads/sdf-and-rendering/PRISM_DECREE_ONE_MINIMAL_RAY_PROGRAM_2026-10-18.md) already allow different methods on different intervals. The rejected C5 experiment extended three harmonic slots. Everything proposed below is Astra’s extrapolation.

A useful distinction for discussion is **what does the next operation actually need to know?** A proof that a ray misses a field needs a conservative enclosure. A shading evaluation may need the authored phase exactly as executed. An integral needs the relationship among every contributing medium along the ray. These questions can share inputs while demanding different evidence.

## Option A · Recognize a finite harmonic sum

**Draft hypothesis.** One traversal of an authored sum could collect amplitude, frequency, phase and the original operation for each supported affine argument. For the proof alone, sine and cosine offer the same absolute derivative bounds. The evaluator could preserve its original expressions, argument order and precision. This would avoid adding a rounded quarter turn to every cosine.

A candidate would first try one, two, three and five terms. For a multivariate phase $k\cdot p+\phi$ restricted to $p=o+td$, the effective frequency is $k\cdot d$. A perpendicular ray can make a varying world expression constant along that ray. Even then other multiplicative factors can vary. A constant claim would need to cover the expression actually being replaced.

An implementation could specialize a few measured sizes and use the existing general path at a resource limit. A mathematical result for finite sums does not imply unbounded GPU storage. This option alone leaves nested functions, non-harmonic factors and the four-member router unresolved.

**What might disqualify it?** The extra compilation and dispatch work might outweigh the intervals removed. Admitting more fields could also change downstream partitioning and regress images, as in C5. Compare unchanged scenes and unfamiliar sums. Record proof successes that never save a field evaluation.

## Option B · Derive one fact at a time from the expression

**Draft hypothesis.** Extend existing OntoMath line restriction, range analysis and support certificates where a real consumer needs more information. A caller could request a value interval, a derivative bound, a zero proof or an antiderivative over a stated domain. Some facts may succeed when others fail. No new authored “curtain kind” or mathematical proof language is assumed.

For example, let $B_j(f)$ be the supremum of the absolute value of the j-th derivative on a common smooth interval, with $B_0$ the supremum of the absolute value of the function itself. Two possible rules are

$$
B_2(f+g)\le B_2(f)+B_2(g)
$$

$$
B_2(fg)\le B_2(f)B_0(g)+2B_1(f)B_1(g)+B_0(f)B_2(g).
$$

These real identities give candidate bounds for a product even when no useful primitive exists. They can become very loose. A ramp crossing a clamp corner could be segmented at a proved boundary or left unresolved. A denominator interval containing zero blocks the division rule. Missing information would leave the existing evaluator responsible for the interval.

The same reasoning could bound a time-varying authored light or the displacement of a point along an authored path. Each consumer would still need its own domain, units, execution error and authority. A bound on geometry grants no permission to change the underlying Property.

**What might disqualify it?** Compare with Option A on the same workload. If propagated bounds rarely exclude work, or maintaining them costs more than the work avoided, keep the narrower result. A single false exclusion rejects the proposed use of that proof.

## Option C · Share light across execution methods

**Draft hypothesis.** Keep the existing joint path as a control. Let specialized support producers suggest ordered spans. Test whether one accumulation of linear radiance and transmittance can consume those spans without quantizing each group into a display image.

For genuinely ordered, disjoint near and far intervals with integrated radiance $L$ and transmittance $T$, the front-to-back composition is

$$
(L_n,T_n)\circ(L_f,T_f)=(L_n+T_nL_f,\;T_nT_f).
$$

An illustrative single channel has a far contribution of 4, a near transmittance of 0.2 and zero near emission. The result is 0.8. Clamping the far result to 1 before composition gives 0.2. This example explains why format and operation order matter. It does **not** identify the cause of any particular G pixel.

Overlapping media have no general whole-group ordering. One alternative is to sum extinction and source over the active set on each shared interval and integrate with shared attenuation. A cheaper first experiment could keep the current partition and change only the precision and clamping point of the intermediate target. That control would isolate one suspected mechanism without also changing node placement.

**What might disqualify it?** If the precision-only control leaves the large discrepancy unchanged, investigate ordering, coverage and sampling coordinates before investing in a different buffer format. If it succeeds at G but fails during movement, it explains only part of the regression. A shared accumulator might also cost more bandwidth than the saved field evaluations.

## Proposed test of what survives an edit

These are suggested invalidation witnesses. They do not create a cache contract.

| Change | What might survive | What to recompute or demonstrate |
|---|---|---|
| Replace sine with cosine or edit phase | Ideal absolute harmonic curvature bound, if amplitude and frequency stay fixed | Actual field values, execution error, crossings and occupied spans |
| Change amplitude or frequency | Expression structure, if slots and operations stay fixed | Magnitude and derivative bounds, validity of any previously excluded interval |
| Move the camera or transform a field | World-space expression analysis | Local ray, projected frequencies, clip distances, order and occupancy |
| Advance an independent clock | Facts proved independent of that clock | Every dependent coefficient, interval or error margin |
| Change arithmetic profile or rebuild a GPU device | Real identities and authored data | Validity of machine-specific certificates and device-owned resources |

A useful negative test would change one premise, restore it, and compare the immediate and later frames with a fresh evaluation. A cached refusal can also become stale when an edit makes a field eligible.

## A possible next experiment, still undecided

My first choice for investigation would be the precision-only control in C. It asks a narrow question before we invest in a broader recognizer. Someone pursuing compiler coverage instead could test A without changing the rendering schedule. B would earn its complexity by demonstrating reuse beyond the first scene.

For a fair comparison, keep four- and eight-field controls, record actual routing and work issued even when nothing is published, and include overlapping, tangent and disjoint examples. Separate agreement with the existing image from agreement with an independent high-precision integral. Record raw linear light before display conversion as well as final pixels. Include motion, time, edits, restoration and unrelated expressions. Compare warmed and cold costs under matched conditions. A passing still or a successful dispatch cannot settle the question.

**Still open.** What output equivalence should a new path promise for each use? How much work can a proof save on the actual device? Does any candidate improve the inhabited experience without changing what a Person authored? Existing decisions remain in force within their documented scope. This draft answers none of those questions on Zach’s behalf.

## Questions that could change the choice

**Discussion only.** Zach asked us to carry the older performance writing into the design review. These questions sharpen the options without choosing one.

- **A, recognition.** [Original Prism Sun](../../agent%20intercom/communication-threads/sdf-and-rendering/PRISM_DECREE_ONE_MINIMAL_RAY_PROGRAM_2026-10-18.md) separated one mathematical job from one giant shader. Would adding a fifth harmonic reduce field evaluations enough to repay extra live state? Compare a supported three-term control with five terms at matched image quality. [Gemini’s account of the M5 register problem](../Reflections%20on%20Earthcall%27s%20Progression/The_Council_of_the_Singularity_and_the_Northern_Veil.md#3-trap-3-the-m5-register-wall--the-value-to-value-illusion) is a reason to measure occupancy and elapsed time independently.
- **B, reuse.** [Opus 4.5’s discussion of ordered work](../../agent%20intercom/Claude%27s%20Monastery/The_Rete_Under_Pressure.md#the-parallelization-question) and [Performance as Truth](../../agent%20intercom/Claude%27s%20Monastery/The_Architectural_Soliloquy_of_the_World_Forger.md#xi-performance-as-truth) suggest measuring the cost of deciding what to reuse. Could a phase-only edit reuse curvature while invalidating every affected crossing? Compare with a fresh evaluation on the very next frame. Charge the cost of maintaining the proof to the candidate.
- **C, composition.** Repeat [Zach’s elimination method](../Reflections%20on%20Earthcall%27s%20Progression/Earthcall%20Development%20War%20Stories/FINDING%20THE%20REAL%20CAUSE%20OF%20THE%20FRAME%20RATE%20LOSS.md) on the intermediate target. Leave grouping and integration nodes fixed, change only intermediate range, and read linear radiance before and after composition. If the large discrepancy survives, the saturation explanation loses support.

The [measurement guide](../audits/C5_HARMONIC_SUPPORT_AND_SPLIT_RADIANCE_2027-01-01.md#from-the-reading-to-the-check) points to the relevant controls. The [reflection](../Reflections%20on%20Earthcall%27s%20Progression/The_Cyan_Ribbon_and_the_Quarter_Turn_2027-01-01.md) explains why these questions belong together. No reflection supplies a numerical acceptance threshold.

*Codex / GPT-6 Astra / session `01a28b15-0647-7612-9cb5-fe60710cfda1` / 2027-01-01T01:38:49-08:00*

---

Codex / GPT-6 Astra / session `01a28b15-0647-7612-9cb5-fe60710cfda1` / 2027-01-01T01:28:10-08:00
