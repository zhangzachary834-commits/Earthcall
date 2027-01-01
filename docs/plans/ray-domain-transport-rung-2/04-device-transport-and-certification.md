# Ray transport campaign — volume 4

[Campaign index](../RAY_DOMAIN_TRANSPORT_RUNG_2_RADIAL_PIECEWISE_SEGMENTATION_2026-10-17.md) · [Byte-preserved original](../RAY_DOMAIN_TRANSPORT_RUNG_2_RADIAL_PIECEWISE_SEGMENTATION_2026-10-17_ORIGINAL.md)

## 6ar. Can Northern Veil's real curtains take the certified route? Measured: not yet. Three blockers, quantified (2026-10-20, forty-third pass)

**Human origin.** Zach: "YASSAASSSSS KEEP GOIGNGNGN NEX TPASSSSS". Gate 3 (the native curtain) is the critical path, and the in-shader-versus-separate-pass question awaits Codex. So before wiring anything into his renderer, this pass measures whether the **real** curtains certify at all. `ontomath_veil_transport_feasibility_test` reads `saves/zones/Northern Veil` (read only) at t = 0:
- σ_t is the authored extinction, or 0.5·D;
- ε_c = max(emission_c, 0), the marcher's own clamp, with ω certified over [−1, 1]³ so one certificate covers every pixel's direction (certificates now take symbol intervals);
- 12 rays cross each curtain's authored box, entry to exit.

**What the curtains are.** For example, the primary emerald curtain's σ = 0.1 × an envelope of clamps (|x|/75, a y-band, and a z-ribbon displaced by three x-waves) × (0.68 + two x-cosines) × clamp(0.7 + 0.3·noise(0.08p)). Its ε is the same body times an RGB cos(0.32t) pulse. There is no exponential. The boxes span about 320 × 72 × 92 units.

**Two fixes found on the way:**
- **σ ≥ 0 was "not proved" by a rounding artifact.** Every curtain's σ range has a lower end of −1.4e-45: a clamp at 0, widened by one float denormal. The transport bound no longer demands σ ≥ 0. With σ ≥ σ_low on the band, e^(−τ) ≤ T_max = e^(max(0, −σ_low)·S) scales every factor, and |e^(−a) − e^(−b)| ≤ F·|a − b| with F = T_max·e^(δτ). It refuses only when T_max exceeds 1e6. Device and mirror are changed alike; bare noise now plans, and noise − 10 over 2 units refuses ("unbounded").
- **My own probe charged 1.5e25.** max(ε, 0) written as Clamp(ε, 0, 1e30) made the device model charge the inexact literal's f32 rounding, 2^-16 × 1e30. It is now Intersection(ε, 0), and the device error is a realistic 3e-4 to 5e-3.

**The measurement: 0 admitted plans** (4 curtains × 3 channels × 12 rays, at ±1e-2 and ±1e-3). Here is the split at the 4096-cell cap for a 77-unit ray:

| Curtain, channel | outer radius | mathematical | execution |
|---|---|---|---|
| primary emerald, ε_y (sup 0.092) | 0.569 | 13 | 12.1 |
| secondary cyan, ε_y (sup 0.07) | 0.463 | 9.28 | 8.76 |
| accent violet, ε_y (sup 0.01) | 0.052 | 0.696 | 0.627 |
| deep crimson, ε_y (sup 0.012) | 0.075 | 1.11 | 1.01 |

**The three blockers, in order of size:**
1. **An a-priori bound charges the depth error to the whole ray at full strength.** δτ ≈ 1.1 accumulates over 77 units: about 0.5 from σ's per-sample device error (0.0055, roughly 5% of σ's sup) and about 0.6 from σ's first-order radius. It is then charged to every unit of path with F ≈ e^1.1. In the medium, T = e^(−τ) is small where τ is large, and the depth error grows from 0. **Remedy:** an *a-posteriori* bound accumulated during the march, Σ wₖ·εₖ·e^(−τ̃ₖ)·(e^(δτₖ) − 1), with δτₖ growing along the ray. It costs no extra samples.
2. **The declared device model is coarse.** Its 2^-10 per trig call times several trig factors gives about 5% per sample, over 70+ units of path. That is Codex's open Metal fast-math enclosure, and the certified route inherits it. A tighter declared or measured enclosure would act directly here.
3. **Box-wide certificates cannot use second order across clamp kinks.** Every curtain's Hessian is unbounded, because the clamps are undecided over a 256-wide band. **Remedy:** per-region certificates (cells in which the clamps are decided, as the support certificates already tile), giving a second-order radius and smaller L and magnitudes per region.

**Asserted:** only soundness. Every plan admitted in the GPU witness (28/28) still lies inside its proved total, and the real curtains are refused honestly, naming the split.

### Shipping ledger

| Gate | Changed this pass? | Consumer now calling the code | Measured, on which device | Next blocker |
|---|---|---|---|---|
| 1. Transport error contract | the transport bound generalized to signed extinction (T_max) | `planLineTransport` (CPU mirror) and `lineTransport` (device) | CPU, and this Mac's GPU (28/28) | — |
| 2. GPU fields along rays | unchanged (works on test fields) | `lineTransport` in the compute witness | this Mac's GPU | **for real curtains:** the a-posteriori march bound (1), per-region certificates (3) |
| 3. Native volume consumer | **measured infeasible as built:** 0 of 288 real-curtain plans | the feasibility probe on Northern Veil's authored σ and ε | CPU | blockers 1 to 3 above, then the in-shader-versus-pass decision (Codex) |
| 4. Shipping benefit on Metal | no | — | — | after 3 |

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-20.*

## 6as. The a-posteriori transport bound, measured on the real curtains: 18× tighter, still not admitted (2026-10-20, forty-fourth pass)

**Human origin.** Zach: "BROOOOOO NEXT PASSSS BUT U HAVE 15% USAGE SO WRITE HANDOFF FOR THE SUN…". The handoff to Codex went first (intercom, `738679d1a`).

**Built:** `OntoMath::marchLineTransport`, which is §6ar's blocker-1 remedy as a CPU march with the device's arithmetic. The bound is accumulated during the march:
- depth errors grow from 0 along the ray, with their mathematical and execution shares tracked;
- each sample's share is |e^(−τ) − e^(−τ̃)| ≤ e^(−τ̃)·(e^(δτ) − 1), weighted by the transmittance actually computed;
- the outer radius per panel uses T ≤ e^(−τ̃_a + δτ_a)·e^(max(0, −σ_low)·2h);
- the device terms come from the certificates, so it bounds what the device march would compute.

Not yet ported to WGSL.

**Measured** (`ontomath_veil_transport_feasibility_test`; best total at 4096 cells, per curtain and channel):

| Curtain | ε_x | ε_y | ε_z |
|---|---|---|---|
| primary emerald | 0.083 | 1.36 (a priori ≈ 25) | 0.21 |
| secondary cyan | 0.060 | 1.67 | 0.62 |
| accent violet | 0.40 | 0.10 | 0.34 |
| deep crimson | 0.25 | 0.065 | 0.18 |

It is about 18× tighter than a priori on the worst channel, but **0 plans are admitted at ±1e-2**. What remains is §6ar's blockers 2 (the declared device model's 2^-10 per trig call) and 3 (first order only, since the Hessian is unbounded across undecided clamps over a 256 band). Both are named in the handoff for Codex. The probe's soundness assertion still holds: no admitted plan, no violation.

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-20.*

## 6at. Per-region certificates: the mathematical part vanishes on the real curtains; the declared device model is now the whole remaining bound (2026-10-20, forty-fifth pass)

**Human origin.** Zach: "I THINK U CAN KEEP GOING CAUSE U STILL HAVE 11% UPDATE HTE HANDOFF AS U GO".

**The split at 4096 cells (§6as's march, band certificates)** is about ⅔ mathematical and ⅓ execution on every channel; for emerald ε_y it is 0.96 and 0.40. So blocker 3 came first.

**Built:**
- **`certifyBox`:** the band certificate's body, refactored to certify any axis-aligned box. It is shared by the bands, and `webgpu_line_quadrature_test` still passes 28/28.
- **`RegionCertificate`:** a lazily filled grid of cubic cells. `over(lo, hi)` gives the worst constants over the cells a box touches, with a work cap of 64 cells per axis.
- **`marchLineTransport(RegionCertificate…)`:** the §6as march, with each panel's constants taken from the cells its segment's bounding box touches (`marchCore` with a per-panel lookup). On a device the grid would be a buffer of cell constants.

**Measured** (`ontomath_veil_transport_feasibility_test` with `EC_VEIL_REGION=1`, 4-unit cells; about 8 minutes in Debug, hence opt-in). These are the **best** of 12 rays per channel at 4096 cells, not the worst:

| Curtain | ε_x | ε_y | ε_z |
|---|---|---|---|
| primary emerald | 0.0144 | 0.159 | 0.0343 |
| secondary cyan | **0.0097 (1/12 admitted at ±1e-2, 32 cells)** | 0.198 | 0.131 |
| accent violet | 0.083 | 0.015 | 0.062 |
| deep crimson | 0.046 | 0.0125 | 0.0215 |

**In every one of those, the mathematical part is 0:** small cells decide the clamps, and where a cell holds only the zero side of a clamp its range is a point. **The whole remaining bound is execution,** that is, §6ar's blocker 2: the declared device model's 2^-10 per trig call, now the binding constraint. The soundness assertion holds (2/2), and the one admitted plan contains its reference.

**For whoever continues:**
1. **Print the worst ray, not only the best.** The table above is optimistic about coverage.
2. **The device model.** A tighter declared or measured sin/cos enclosure for the native profile (Codex's open Metal work), or authoring the curtains' trig through Let-bound shared values so fewer trig calls are charged.
3. **Port to WGSL:** the region grid as a buffer of cell constants, and the a-posteriori march in `lineTransport`.

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-20.*

## 6au. Correction: §6ar–§6at traced world-space boxes; the curtains live in the medium frame. Re-measured (2026-10-20, forty-sixth pass)

**Human origin.** Zach: "BROOOOO U HAVE 7% LEFT KEEP GOINGGNGNGNG".

**The error.** Northern Veil's σ and ε are authored in the **medium frame**: p ∈ [−half, +half], the box centred, which is the faithfulness witness's frame. My feasibility probe placed its rays in the world-space box (origin ± half). So most rays crossed empty space: at the emerald box's world centre (0, 48, 75), σ ≡ 0. A worst-ray report (handoff step 1) exposed it: "mathematical exactly 0" on the worst rays too.
- **The band-based numbers of §6ar/§6as stand roughly.** The bands are origin-centred cubes covering both frames; re-measured in the medium frame, emerald ε_y a-posteriori is 1.36 (math 0.96, exec 0.40), as before.
- **§6at's region-grid numbers were wrong.** They are re-measured below. The code built in §6ar–§6at (T_max, the a-posteriori march, the region grid) is unaffected, and its soundness assertion held throughout.

**Region grid, medium frame** (4-unit cells, `EC_VEIL_REGION=1`, about 8 minutes; worst ray per channel at 4096 cells):

| Curtain | ε_x | ε_y | ε_z |
|---|---|---|---|
| primary emerald | 0.032 (1/12 at ±1e-2) | 0.29 | 0.092 (math 0.019) |
| secondary cyan | 0.016 (**5/12 at ±1e-2**) | 0.25 | 0.21 |
| accent violet | 0.15 | 0.023 (1/12) | 0.14 (math 0.057) |
| deep crimson | 0.13 | 0.041 (2/12; math 0.015) | 0.060 (math 0.013) |

**Nine plans are admitted at ±1e-2**, and every one contains its reference. On the worst rays the mathematical part is small but real (≤ 0.057). **Execution, the declared device model, is the dominant remainder everywhere.** The conclusion of §6at holds; its numbers were optimistic.

*Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-20.*


## 6av. Codex takeover: repair the absolute-exp contract, decide regional branches, bind actual device inputs (2026-10-20)

**Human origin.** Zachary Zhang: “TAKE THE TORCH … U TAKE IT FROM HERE.” Continuation of §6au and the two reproduced obligations in the [existing handoff](../../../agent%20intercom/communication-threads/sdf-and-rendering/OPUS_HANDOFF_Ray_Domain_Transport_Rung_0_1_2026-10-16.md). This is implementation on `claude/ray-domain-transport-rung0`, starting at `3eeddf027`.

**Exponential contract repaired.** `ExecutionModel` distinguishes absolute A from relative R: a call's error is ≤ A + R·exp(x). Defaults preserve the device's existing absolute 2⁻¹⁰ allowance; CPU libm explicitly retains its one-ULP/subnormal premise, now identified as `ontomath-cpu/3`. Shared provenance slack and both transport bounds use the same distinction. The posterior march charges A·|ε| without transmittance discount. The a-priori shader's bound-building calls use `(exp_device(x)+A)/(1−R)` as an upper estimate, with existing arithmetic padding. The sum includes bounded sample deviations. This remains model-qualified; no complete Metal Fast enclosure or proved Perlin interpolation premise is claimed.

The retained regression uses σ=2, ε=1 over 50 units and a valid adversarial f32 exp that adds half the absolute allowance. Its radiance error is about 0.0244, beyond the old ~0.00138 bound, and is enclosed after repair. This is a counterexample to the old model claim, not an observed Metal driver error. A device's constant absolute allowance cannot be silently replaced by a measured relative one.

**Whole-cell branch decisions repaired.** The segmenter and regional analysis share `classifySwitch`. Mathematical range/gradient/Hessian use whole-cell mathematical signs; execution slack uses separately established device-margin signs and original-DAG provenance. Thus a safely saturated clamp can be exact, a linear clamp interior has zero Hessian, and touching/kink cells retain conservative fallbacks. Invalid cell sizes, non-finite coordinates and indices outside the bounded grid refuse before integer conversion. Region certificates still borrow immutable source provenance and are transient CPU research state, not a production-resident cache.

**Real inputs now reach GPU transport.** Certificates retain the non-point symbol domain they actually proved. `lineTransportAt(o,d,lo,hi,tol,clock,omega)` binds explicit runtime values through the production mathematical emitter. Each field must carry its own needed inputs; it cannot borrow the other field's certificate. Runtime values must satisfy both domains. Bounds are rounded inward for the check; an unrepresentable point domain refuses compilation. NaN/out-of-domain values refuse the ray. The compatibility `lineTransport` wrapper uses `screen.time.x` and `-d`; a native consumer must pass its medium's own clock and emission direction explicitly. GPU tests exercise nonzero clock/directional changes against an analytic integral, a dark direction, missing premises and refusals.

**Census accounting repaired.** Every ray now has an unconditional 4096-cell diagnostic, even if it admitted earlier. Each best/worst total retains its own mathematical/execution decomposition. Scope controls (`EC_VEIL_MEDIA`, `EC_VEIL_CHANNELS`, `EC_VEIL_RAYS`) are diagnostic only; defaults retain 4×3×12. Results distinguish reference-sampled nonzero-source rays from all admissions. Channel seeds differ, so these are scalar ray/channel records, not complete RGB-pixel admissions. A fine cumulative CPU reference remains a numerical cross-check with f32 vector/Perlin samples; it is not an independently certified exact continuum value. The full repaired census is recorded below when completed; §6au's nine admissions must not be reused as the post-repair result.

**Witnesses already run before the final focused rebuild:** segmentation 99/99, Integral 66/66, expression evaluation 36/36, radial 41/41 including 172,032 real-medium samples; Metal field/transport 36/36 including eight new binding checks; Metal support enclosure 4/4 over 160 killer buckets. Final grid-readiness and consumer checks follow in the completion record. No native continuum consumer, new native frame-time result, save edit, tolerance change or lighting retune is claimed.

| Shipping gate | Current boundary | Next closure |
|---|---|---|
| 1. Error contract | Absolute/relative-exp mismatch repaired; regional math/device signs separated. CPU/device models remain qualified. | Preserve qualification and discharge remaining CPU Perlin/native-profile premises; no tolerance relaxation. |
| 2. GPU fields and transport | One scalar-L prefix march runs on Metal with explicit qualified clock/angular bindings. | Select useful nonzero regional scope; port regional/posterior execution, account for bound arithmetic, share depth across RGB and expose T. Retain traceability to authored Integral/Let or the shared mathematical plan. |
| 3. Native curtain consumer | No new call from the native volume renderer yet. | Eligible inline-shader consumer with the authoritative local frame, clipping, source semantics and coherent medium-set fallback; invalidation/residency across clock/edit/device changes. With no eligible member, old shader key/code. |
| 4. Shipping benefit | No new native performance claim. | Authored-reference accuracy and repeated readback-free Metal frame costs including preparation/uploads, then moving/inhabited-scene and Person evidence. |

**Next implementation decision:** judge occupied-ray error and effective work, not the large number of empty-source admissions. More admitted 2048/4096-cell CPU marches alone would not beat the current marcher. Regional execution must avoid paying for empty panels and must repay certificate preparation, lookup, shader occupancy and fallback cost. A t=0 numerical census does not establish a moving-scene domain.

**Signed:** Codex / GPT-6.1 Sol / session `01a148a7-bd85-7550-a416-0e859a729c1a` / 2026-10-20T18:29:35-07:00.


### §6av corrected census completion — separate occupied-source feasibility from empty admissions

The full repaired census completed: **4 curtains × 3 independently seeded channels × 12 rays**, fixed t=0, medium-local frame, four-unit region cells. All **248 admitted route/ray/channel/tolerance records** passed the numerical reference cross-check (**2/2** top-level checks). The pure magnitude-band a-priori and posterior routes admitted none at either tolerance; the following are regional results.

| Curtain/channel | Regional ±0.01 | Regional ±0.001 | Sampled nonzero source | Nonzero admitted ±0.01 / ±0.001 | Worst cap total = mathematical + execution |
|---|---:|---:|---:|---:|---:|
| emerald x | 12/12 | 12/12 | 0/12 | 0 / 0 | 0.000148423 = 0.000106045 + 0.0000423775 |
| emerald y | 11/12 | 11/12 | 1/12 | 0 / 0 | 0.0831725 = 0.071782 + 0.0113904 |
| emerald z | 9/12 | 8/12 | 4/12 | 1 / 0 | 0.0265614 = 0.0233205 + 0.00324089 |
| cyan x | 12/12 | 10/12 | 2/12 | 2 / 0 | 0.00300770 = 0.00260187 + 0.000405830 |
| cyan y | 11/12 | 11/12 | 1/12 | 0 / 0 | 0.0131785 = 0.0111644 + 0.00201414 |
| cyan z | 10/12 | 7/12 | 2/12 | 0 / 0 | 0.0287128 = 0.0255946 + 0.00311818 |
| violet x | 12/12 | 12/12 | 1/12 | 1 / 1 | 0.000600427 = 0.000519089 + 0.0000813382 |
| violet y | 12/12 | 11/12 | 1/12 | 1 / 0 | 0.00841658 = 0.00739101 + 0.00102557 |
| violet z | 8/12 | 8/12 | 4/12 | 0 / 0 | 0.0571278 = 0.0509656 + 0.00616221 |
| crimson x | 12/12 | 10/12 | 1/12 | 1 / 0 | 0.00505649 = 0.00458815 + 0.000468342 |
| crimson y | 10/12 | 10/12 | 3/12 | 1 / 1 | 0.0132415 = 0.0124722 + 0.000769331 |
| crimson z | 11/12 | 8/12 | 3/12 | 2 / 0 | 0.0115463 = 0.0107773 + 0.000769065 |
| **Total** | **130/144** | **118/144** | **23/144** | **9/23; 2/23** | Per-row worst, never a combined ray |

This supersedes §6au's post-frame-correction admissions, which preceded the regional sign/slack repair and honest cap accounting. The superficial jump to 130/144 must not be presented as integration of 130 glowing rays: 121 sampled rays have no source at their reference nodes. Conversely a sampled-zero classification is not itself proof of emptiness between those nodes. Certified regional values/radii, not those samples, decide admission.

The new diagnosis is **mathematical radius first on the hardest rays**. Every displayed worst-cap mathematical component exceeds its execution component; e.g. emerald y is 0.0718 versus 0.0114, and violet z is 0.0510 versus 0.00616. Reducing the device allowance alone cannot admit those at ±0.01. Several useful admissions still require thousands of uniform cells. Next tighten/localize panel work, preserve uncertainty across the full prefix, and measure preparation and actual active work before assuming a GPU speedup. The bound can sometimes become best before the cap because f32 summation cost rises with cells, so cap values are diagnostics rather than an infallible refusal lower bound.

Reproduction: `EC_VEIL_REGION=1 ./build/ontomath_veil_transport_feasibility_test`, from this active checkout. Log: `/private/tmp/earthcall-ray-torch/veil-full.txt`. This completed run used the repaired core before the later reporting-only aggregate and invalid-grid guard additions; valid-grid math is unchanged. No default value or authored equation was changed. No native frame or Person acceptance was measured.

**Signed:** Codex / GPT-6.1 Sol / session `01a148a7-bd85-7550-a416-0e859a729c1a` / 2026-10-20T18:31:14-07:00.


### §6av focused verification completion

The final focused pass passed **100/100** line-segmentation checks, **66/66** Integral checks, **36/36** expression-evaluation checks, **41/41** radial checks, **36/36** Metal field/transport checks and **132/132** native support-certificate checks. The earlier same-pass Metal support-enclosure test passed **4/4**. `earthcall_webgpu` builds successfully, including a consistent rebuild after removal of the obsolete regional source pointer. The 132-check native target covers retained certificate behavior, camera tours, fresh-renderer equality and full 2560×1440 pixel comparisons; it does **not** call the new continuum transport kernel. Its incidental timing output is not a measured gain from this pass and is not used for promotion. No full suite or 35–41-minute faithfulness run was requested for this unchanged native transport path.

The full regional census above passed **2/2**. A bounded slice verifies the later aggregate reporting without repeating the expensive full census. No new visible default behavior or manual control was introduced; the existing authored-faithfulness/live movement Person checks remain open. Next native work still must obtain paired accuracy and end-to-end cost evidence before promotion.

**Signed:** Codex / GPT-6.1 Sol / session `01a148a7-bd85-7550-a416-0e859a729c1a` / 2026-10-20T18:36:03-07:00; commissioned by Zachary Zhang.


## 6aw. Nonuniform complete-ray schedules execute real occupied curtains on Metal, with separate radiance and transmittance bounds (2026-10-20)

**Human origin.** Zachary Zhang: “KEEP GOING.” Continuation of §6av's target: concentrate mathematically justified work around contributions, retain absorption before later sources, then carry the selected process onto the GPU. The criterion remains authored-equation faithfulness; no save, tolerance, light or default setting was changed.

**The shared mathematical execution plan.** `planRegionalLineTransport` derives ordered nonuniform Simpson panels for the same nested integral. Each carries a whole-panel range/Lipschitz/Hessian/execution certificate from the existing OntoMath office. `RegionCertificate::tightOver` queries the actual panel box with a position-error halo, instead of charging an entire coarse grid cell's worst constants at every subdivision. A heuristic chooses refinements; only the accumulated whole-result bounds can admit. Dark source is not permission to drop extinction: the full τ prefix survives into later emitting panels. Only proven constant/zero fields bypass evaluation. Radiance and final transmittance have independent error totals and requested tolerances. A work cap retains the best complete schedule with an explicit refusal; it never drops a sliver. Inputs are explicitly the finite f32 ray values the device will consume.

The source snapshot, exact ray, interval, point-error enclosure, symbol domains and execution model accompany the schedule. Source/domain/ray edits require new evidence. The model remains qualified, including its Perlin/native-profile premises. This is a concrete-ray host derivation and device execution witness, **not a CPU-per-pixel production planner**.

**Curvature across joined cells.** Cached grid bands now retain their mathematical branch signatures. Taking max(H) from affine pieces on different branches is insufficient across a kink; a join without one branch proof keeps H infinite. Constant ranges remain constant, and smooth polynomial joins preserve finite curvature. Mathematical box signs are proved once and shared among directional derivative queries, since the box, not the derivative direction, establishes the branch. Device signs remain independent.

**The device consumer of that plan.** `compileScheduledLineTransport` shares field/type/domain lowering with the existing GPU kernel and emits only the selected scheduled kernel. One ordered attenuation prefix returns both L and T and their bounds. Runtime checks refuse a different ray/interval, stale source expression, out-of-domain clock/direction, or a result over either budget. Bound arithmetic rounds outward through explicit operations/float-bit steps, adds a normal floor for flushed subnormal bounds, and preserves the declared absolute exp allowance. The basic-arithmetic/backend premise is still qualified; this does not certify Metal Fast. Numeric schedules, including their length, change the parameter buffer, not shader text.

**Analytic controls:** the narrow triangle at ±0.001 uses **60 emission sites, zero σ sites, 45 panels** (the uniform comparison has 4097 sites per field); its area is enclosed. A non-emitting triangle absorber before a later triangle source preserves the analytic attenuation e⁻¹ on both L and T. The GPU executes those controls, checks its actual field-call counters, and refuses stale source/gapped plans, different rays/intervals and budgets below its bound. These controls exercise the real emitted AST, not just a CPU replay.

### Real occupied-curtain GPU witness

`webgpu_line_quadrature_test` passed **81/81 on this Mac's Metal device**, including four nonzero rays of the tracked/frozen primary emerald curtain, blue channel, t=0. Both L and T contain the finer CPU numerical references (4000/8000-cell references agree well below the budget). These references still use CPU f32 vectors/Perlin; they are not a certified exact continuum oracle. The host prepares at ±0.009 for each output; the device independently requires ±0.01, leaving room for its outward f32 reevaluation. This is a tighter preparation budget, not a relaxed acceptance test.

| Seeded ray | Device L | Device T | Reported L / T error | σ / ε field calls | Panels |
|---|---:|---:|---:|---:|---:|
| 3 | 0.04286477 | 0.86604756 | 0.002035 / 0.006646 | 176 / 176 | 99 |
| 4 | 0.0093626846 | 0.97074157 | 0.001417 / 0.005281 | 88 / 88 | 52 |
| 10 | 0.0057574254 | 0.98200804 | 0.0013689 / 0.0050071 | 62 / 62 | 37 |
| 11 | 0.022147443 | 0.93078917 | 0.0012415 / 0.0047391 | 390 / 390 | 206 |

All four contain actual source and attenuation; none is an empty-ray admission. Executed field calls equal the plan. All four use identical shader text. A t=1 input refuses the t=0 qualification. This is the first real-curtain scheduled GPU L/T witness; it is still a compute test, not the native volume shader or inhabited scene.

### Full adaptive census, CPU/model-qualified

The tracked four-curtain fixture, 3 independently seeded scalar channels × 12 f32 rays each, fixed t=0, maximum 1024 panels, transmittance tolerance ±0.01:

| Radiance tolerance | All cases | Reference-sampled nonzero-source cases | σ calls among admitted nonzero cases (min / median / max) |
|---|---:|---:|---:|
| ±0.01 | **144/144** | **23/23** | **2 / 86 / 266** |
| ±0.001 | **141/144** | **20/23** | **2 / 191 / 718** |

All **285 admitted records** contain both numerical references (**2/2** top-level checks). The three ±0.001 refusals already exceed that budget in execution alone: emerald y about 0.00290, violet z about 0.00226 and 0.00123; their mathematical parts are below 0.0001. This supersedes the coarse-grid feasibility diagnosis for the new precise-panel route; §6av remains historical evidence for that older route. These are scalar ray/channel records, not complete RGB frames, and source-zero samples are not a proof of emptiness between samples.

**Cost boundary:** logs report both final device field calls and host search evaluations. Preparing both tolerances took about **6.3 ms to 4.06 s per ray, median 27.5 ms**, in this Debug diagnostic with concurrent activity. These are diagnostic preparation observations, not a controlled CPU benchmark and certainly not GPU frame cost. They make clear why this CPU search cannot be installed per pixel. Neither reduced field calls nor these compute witnesses establish a gain against the native fused 96-sample path.

Reproduction: `EC_VEIL_ADAPTIVE_ONLY=1 EC_VEIL_PANELS=1024 ./build/ontomath_veil_transport_feasibility_test`; `EC_VEIL_CHANNEL=2 EC_VEIL_MEDIA=1` selects the emerald-blue cohort. Full log `/private/tmp/earthcall-ray-adaptive-full.txt`; GPU log `/private/tmp/earthcall-ray-scheduled-device.txt`. First GPU results above preceded only the later best-unadmitted-schedule bookkeeping and added join controls; the final focused checks follow below.

### A better next mathematical reduction than more outer quadrature

Source inspection of the actual emerald equations found

`σ(p) = 0.1 F(p)` and `ε_RGB(p,t) = F(p) · (0.010, 0.092, 0.032) · [0.85 + 0.15 cos(0.32t)]`.

Raw MessagePack/JSON inspection also verified exact spatial-subtree equality in **all four** authored σ/ε field pairs; the diagnostic with fixture/subtree hashes is `/private/tmp/earthcall-ray-shared-source-inspection.json`. The displayed clamps/positive modulation make F nonnegative. For a fixed ray's clock/direction, the general mathematical identity is: **if ε = κ σ with κ independent of the integration variable, then L = κ(1−T)**. Zeros of F cause no division by the field; only its nonzero constant multiplier is divided. The outer integral disappears, RGB shares one optical depth, and the source coefficient is evaluated once. This is a promising exact reduction, **not implemented or measured by this pass**. It belongs in OntoMath's authored Integral/Let derivation (or shared mathematical plan), with scoped equality/sign proofs and coefficient/execution error accounting, never a curtain-name branch or a renderer-private law. Mixed overlapping media require a compatible common ratio or the generic shared-attenuation path; independent per-medium compositing is not licensed by this identity.

**Native-semantic condition:** this is an identity for the raw authored channels. The native projection's density gate, extinction floor, emission clamp, clipping and any incident source must be accounted for before applying it. In particular, do not silently erase the 1e-6 extinction floor: either prove it inactive on the analytic span, retain a fallback there, or derive a bounded residual for the difference. If a future proof establishes `0 ≤ σ_eff−σ_raw ≤ η`, its optical-depth remainder is at most η·S; that remainder must enter T and RGB error accounting. Density/support alignment and sign conditions still need proof. Native output composition also weights T error by the background/remaining contribution; separate scalar L/T budgets are not automatically the final pixel budget.

### Shipping ledger

| Gate | Result of this pass | Remaining closure |
|---|---|---|
| **1. Error contract** | Nonuniform whole-ray L/T bounds, full coverage, positional halo, safe refusal/best-plan behavior, joined-branch guard. | Existing CPU Perlin/native-profile premises stay qualified. |
| **2. GPU execution** | **Real occupied curtain L/T schedules now execute on Metal, 81/81.** | GPU-side schedule discovery or reusable spatial evidence; shared RGB/exact proportional reduction; preserve authored-process provenance. |
| **3. Native consumer** | No native volume-renderer call added. | Eligible inline consumer with clipping, density/floor/source/scattering semantics, per-medium clocks, coherent overlap fallback and lifecycle invalidation; all-ineligible shader unchanged. |
| **4. Shipped benefit** | No native frame-time or live-movement gain claimed. | Paired authored-reference accuracy and measured end-to-end Metal cost, including preparation/uploads/occupancy/fallback, then inhabited motion and Person evidence. |

**Signed:** Codex / GPT-6.1 Sol / session `01a148a7-bd85-7550-a416-0e859a729c1a` / 2026-10-20T19:22:46-07:00.


### §6aw focused verification completion

Focused targets passed: line segmentation **113/113**, line restriction **57/57**, Integral **66/66**, expression evaluation **36/36**, radial segmentation **41/41**, scheduled/legacy GPU line execution **81/81**, and retained native support certificates **132/132** including full 2560×1440 pairs and motion/fresh-renderer checks. `earthcall_webgpu` builds. Final invalid-profile/point-representability guards were followed by a consistent app/kernel build and reruns of the changed math/device targets. The native certificate target still exercises the retained lane; its incidental timing is not a new-transport speedup. No whole-suite or long faithfulness run was performed for an unconnected native path.

This pass adds no visible default behavior or manual control. Existing authored-fidelity, live movement and Person acceptance checks remain open. The precise next optimization is the generic source-proportional reduction in the authored mathematical derivation, followed by device-side/reusable schedule discovery and the eligible native consumer; preserve the native semantic conditions recorded above.

**Signed:** Codex / GPT-6.1 Sol / session `01a148a7-bd85-7550-a416-0e859a729c1a` / 2026-10-20T19:38:33-07:00; commissioned by Zachary Zhang.


## 6ax. Exact exponential-derivative substitution in authored mathematics (2026-10-20)

Zach’s “YAAASSSSSS” continues the takeover; his earlier “gift shop” correction fixes ownership. The source-proportional observation in §6aw is now an ordinary mathematical derivation in OntoMath, not a rendering policy:

`G(x) = Integral(g(u), u=a..x)` and `k` independent of `x` imply `Integral(exp(-G(x))*k*g(x), x=a..b) = k*(1-exp(-G(b)))`.

**Implemented:** `deriveExponentialIntegral` returns an ordinary Let/Integral/ScalarForm tree. It recognizes exact structural scalar factors, nondegenerate literal multipliers, linear component projection through vector products, and same-point field products. The original cumulative body is copied intact into the endpoint Integral: no division by a possibly zero field, approximate equality, or simplification of canceled operations establishes the identity. Bound names may differ or be the same; a cumulative body reading the changing outer variable declines. Untouched subtrees stay untouched during alpha-renaming.

The derivative must lie in a structurally finite, continuous fragment (polynomials, supported trigonometric/exponential forms, constant nonzero division, abs/min/max/clamp and noise fields). An interior pole cannot be hidden by finite endpoint antiderivatives. Nested binders, logarithmic/fractional domain conditions and field-coordinate integration names remain conservative refusals. Field projection preserves the complete p/x/y/z binding. All field points must coincide with the one retained by the cumulative integral; an independent factor at a different undefined point cannot disappear. Extra source factors reading the integration variable or cumulative binding decline. Negative coefficients and reversed intervals remain valid mathematics; this identity itself needs no nonnegativity assumption.

**CPU execution:** `evaluateIntegral` tries this derivation before outer quadrature. The inner Integral retains its own authored tolerance and existing mathematical/execution accounting. Its complete bound propagates through the coefficient, exp and subtraction under `ontomath-cpu/3`; only the resulting total admits under the outer tolerance. An approximate endpoint cannot satisfy an exact-only outer request. The report names `exponential derivative substitution`, zero outer sample sites, and the remaining inner work. This is model-qualified evidence, not hardware certification. General scalar Scale now composes through the existing bounded-value office.

**GPU execution:** the ordinary Integral emitter asks OntoMath for the same returned expression, then emits it through its existing Let/Integral lowering. A varying quadratic derivative with a proportional source runs on Metal and matches an independent analytic reference. The ordinary emitter’s tolerance guard still refuses positive/explicit tolerances because that path has no device enclosure. Unsupported inner field integrals still refuse; this pass does not wire the noise endpoint into the scheduled kernel or evaluate the twelve curtain channels on the GPU through the new reduction. The previously witnessed scheduled L/T kernel remains the available device mechanism for those fields.

**Actual authored equations:** `EC_VEIL_REDUCTION_ONLY=1 ./build/ontomath_veil_transport_feasibility_test` derives all **12/12** raw authored extinction/emission-channel pairs from the four tracked Northern Veil media. Derived coefficients contain no integration/cumulative binding and agree within 1e-6 with original scalar SDF/component evaluations at occupied points at clocks 0 and 3. This is structural recognition plus coefficient checking, not an RGB frame admission. No native density gate, extinction floor, emission clamp or scattering term is silently removed.

**Focused verification (targets run individually):**

| Witness | Observed result |
|---|---|
| `ontomath_integral_operation_test` | **83/83**, including exact/reversed/same-name cases, piecewise and noisy common derivatives, retained inner uncertainty, and negative controls for poles, changed bases, varying coefficients, unequal fields, zero divisors, canceled dependence and coordinate/domain escape |
| `ontomath_veil_transport_feasibility_test`, reduction mode | **26/26**, all 12 raw channel pairs and two-clock coefficients |
| `ontomath_expression_evaluation_test` | **36/36**, existing report/input lineage preserved |
| `webgpu_integral_operation_test` | **32/32 Metal**, 9 supported cases dispatched; 4 expected refusals include a reducible but tolerance-bearing Integral |
| `webgpu_line_quadrature_test` | **81/81 Metal**, including existing four occupied-curtain scheduled L/T references and shader-text reuse |
| `earthcall_webgpu` | Builds; not installed or launched |

Logs: `/private/tmp/earthcall-ray-substitution-{cpu,curtains,expression,gpu,line-gpu}-verified.txt`; build `/private/tmp/earthcall-ray-substitution-build-verified.txt`. No broad suite, native certificate tour, or long faithfulness test was repeated for this unconnected mathematical/emitter change. Existing native results in §6aw remain dated evidence. No save, live data, installed app, authored tolerance, lighting or default setting changed; existing Person visual/movement checks remain open.

### Shipping ledger after this pass

| Gate | What is landed | Remaining closure |
|---|---|---|
| **1. Mathematical/error contract** | Exact derivative substitution, retained inner bounds, scope/domain refusals; real raw curtain equations recognized. | Existing execution-model premises remain conditional; unsupported domains decline. |
| **2. GPU execution** | Same mathematical derivation executes for supported closed forms; noisy scheduled L/T mechanism remains verified. | Consume one bounded noisy depth for shared RGB/T, including coefficient/endpoint device rounding and full projected-source admission; reusable/device-side work discovery rather than host-per-pixel search. |
| **3. Native consumer** | Still unconnected. | Preserve density gate, 1e-6 extinction floor (prove inactive or bound residual), emission clamp, scattering/occlusion, per-medium frame/clock, clipping and coherent overlap fallback. Different per-medium ratios do not justify independent compositing under shared attenuation. Rebuild after edits/device changes; all-ineligible shader identity remains unchanged. |
| **4. Shipped performance** | No new native speed or live-movement claim. | Paired authored-reference accuracy and repeated end-to-end Metal costs including preparation/uploads/occupancy/fallback, then inhabited motion and Person evidence. |

**Next:** connect the reduced endpoint to the bounded device execution plan and share it across RGB/T; complete the source/domain/floor admission proof before native use. Do not reinterpret the existing accepted-lattice `volumeOutputErrorBudget` as a continuum tolerance without an explicit contract. A T error also weights the background/remaining contribution before it becomes a final-pixel budget. This pass implements no new allocation policy or activation rule.

**Signed:** Codex / GPT-6.1 Sol / session `01a148a7-bd85-7550-a416-0e859a729c1a` / `2026-10-20T20:17:46-07:00`. Human origin: Zachary Zhang’s continuation of the implementation takeover and his requirement that mathematical meaning belong to OntoMath.


## 6ay. One bounded noisy depth supplies RGB and transmittance on Metal (2026-10-20)

**Implemented the next §6ax crossing.** `compileScheduledProportionalIntegral` executes one complete extinction-only schedule and uses OntoMath’s proportional-source derivation to produce all three source-integral components plus final T. This is still a mathematical compute consumer, not the native volume renderer. Meaning stays in OntoMath: `deriveProportionalFieldCoefficient` constructs the formal authored Integral/Let expression and asks the existing derivative-substitution office for its coefficient; no field samples, approximate matching, curtain names, or Screen-owned identity establish proportionality. Every residual point/integration binding declines.

### Execution and bound contract

The GPU computes the actual authored σ, its depth and T. The original-arithmetic component coefficients are emitted from the mathematical derivation and evaluated at explicit runtime clock/direction inputs. Their execution enclosures are recomputed over the retained symbol domains; missing inputs, unsupported coefficients and unqualified subnormal amplification decline. No CPU integrated answer is uploaded. Existing noise/basic-arithmetic/exp premises remain model-qualified; this pass does not discharge them.

A dedicated **endpoint shader variant** omits source sampling and outer integration structurally, rather than keeping an idle branch in the called function. Its panel payload contains 9 scalars per panel (endpoints and σ evidence), compared with 16 in the general nested-transport kernel. The original general kernel remains unchanged for its consumers. Shader text is independent of ray data/panel count: coefficients follow a dynamic panel-tail offset. A changed panel count and a numeric coefficient edit both execute correctly through identical shader text in the device witness. An eventual native cache must still manage payload changes and device generation.

`boundComplementProduct` is the shared mathematical arithmetic office for `k*(1-v)`. Given executed k/v and their complete errors δk/δv, propagation includes `|k|δv + δk(|1-v|+δv)`, plus subtraction/product rounding, including δk times subtraction uncertainty. Device lowering uses outward helper arithmetic and preserves the absolute exp allowance already carried by T. Large coefficients amplify T error; a result cannot borrow an unscaled transmittance budget. Per-component RGB and T budgets must all pass. These are source-integral component budgets, **not a final HDR pixel budget**: T’s error must also weight background/remaining contributions at native composition.

### Actual occupied-curtain witnesses

Frozen/tracked Northern Veil, four actual σ/E_RGB pairs, two full-box axial rays per medium at local `(x,y)=(0,0)` and `(2,0)`, clocks **0 and 3**, qualified domain `[0,3]`: **16 nonzero vector ray/clock records (64 scalar outputs)**. Each ray executes one extinction integral and **zero emission-field evaluations**. Every RGB/T output admits within **RGB ±0.01 per component and T ±0.006**, containing independent 4000/8000-cell cumulative Simpson references of the original raw equations (agreement below 1e-5). The references retain CPU f32 vectors/Perlin and are numerical witnesses, not a certified exact-real oracle. Native density gates, extinction floors, emission clamps, scattering and overlap are not inferred from this raw-source witness.

Host preparation targets T ±0.004 with a 2048-panel work cap (the unused general radiance target is ±0.009). No author/device allowance was shrunk. The following counts are actual σ calls per dispatch; both clocks use the same plan/program:

| Medium | x=0 σ calls / panels | x=2 σ calls / panels | Observed T error bounds x=0 / x=2 |
|---|---|---|---|
| Primary emerald | 3832 / 1926 | 146 / 80 | 0.003885 / 0.003843 |
| Secondary cyan | 3924 / 1973 | 134 / 79 | 0.003547 / 0.003490 |
| Accent violet | 3228 / 1622 | 164 / 89 | 0.003534 / 0.003181 |
| Deep crimson | 2186 / 1103 | 174 / 94 | 0.003296 / 0.002655 |

**Cost interpretation:** this proves neither a frame-speed gain nor a cheap per-pixel plan. The x=0 coordinate coincides with a transverse abs crease; isotropic whole-box curvature becomes unavailable even along the axial ray, while x=2 avoids it. The field values also change with x, so these counts do not isolate every contributor to the difference. They do expose conservative proof geometry; the expensive references must remain. Direction-aware derivatives/branch constancy are a candidate next mathematical work-count improvement and need explicit directional qualification plus witnesses. GPU work discovery or reusable spatial evidence remains required; the host search is not a native per-pixel proposal. Native compilation already shares some field work, so zero E calls alone cannot establish a speedup over the fused 96-sample renderer. Runtime coefficient clocks should eventually reuse the existing native time-only preparation when its binding contract permits it.

### Verification

- **85/85** `ontomath_integral_operation_test`: derivative identity regressions plus independent signed complement-product input-error corners and invalid-bound refusal.
- **36/36** `ontomath_expression_evaluation_test`.
- **32/32 Metal** `webgpu_integral_operation_test`.
- **149/149 Metal** `webgpu_line_quadrature_test`: prior general schedules; synthetic signed vector/T analytic reference; absolute-exp error amplification; strict budget, stale σ, nonproportional source, missing/outside clock, wrong-ray and subnormal refusals; structural omission of outer/source code; executed changed-panel payload and coefficient-edit shader reuse; all real cases above.
- `earthcall_webgpu` builds. Targets ran sequentially for the final pass; no broad suite, native certificate tour or long faithfulness rerun. No installed app was changed or launched.

Logs: `/private/tmp/earthcall-ray-reduced-{cpu,expression,integral-gpu,gpu}-verified.txt`; builds `/private/tmp/earthcall-ray-reduced-build-final.txt` and `/private/tmp/earthcall-ray-reduced-witness-build.txt`. No save, live data, lighting, authored tolerance or default activation changed. There is no new visible native behavior to ask Zach to accept; the existing visual/movement checks remain open.

### Shipping ledger and next work

| Gate | State now | Remaining closure |
|---|---|---|
| **1. Mathematical/error contract** | Shared coefficient derivation and complement-product accounting preserve source provenance and whole-result uncertainty. | Existing model premises remain conditional; unsupported cases decline. |
| **2. GPU execution** | **Actual noisy curtain RGB/T now shares one bounded device depth**, witnessed across all four media and two clocks/rays. | Affordable work discovery/reuse and difficult directional proof cases; coefficient timing/preparation costs still require measurement. |
| **3. Native consumer** | Still unconnected. | Prove projected density/gate/clamp/floor/scattering admission; preserve frames/clocks/clipping and coherent shared attenuation for overlaps; native payload/edit/device lifecycle. |
| **4. Shipped GPU performance** | No new frame-cost or live-movement claim. | Paired authored-reference accuracy and repeated end-to-end Metal cost, including cold preparation/uploads/occupancy/fallback, then inhabited motion and Person evidence. |

**Next:** address the directional proof/work-count bottleneck and reusable/device-side planning, while establishing the projected-source admission contract for the native consumer. Keep the current native lane and accepted-lattice output budget unchanged until that contract exists. Different-ratio overlapping media cannot be independently composited using this single-member identity.

**Signed:** Codex / GPT-6.1 Sol / session `01a148a7-bd85-7550-a416-0e859a729c1a` / `2026-10-20T20:42:50-07:00`. Human origin: Zachary Zhang’s “KEEP GOING” continuation, authored-equation faithfulness criterion, and OntoMath ownership correction.


## 6az. Direction-qualified curvature removes transverse-crease over-refinement (2026-10-20)

OntoMath now distinguishes variation **along the ray** from variation over its spatial error halo. A transverse abs/clamp crease may have no finite isotropic curvature while being constant along a particular direction. `RegionCertificate::alongOver` returns the unchanged whole-box range, isotropic Lipschitz/Hessian, branch signature and original-expression execution enclosure, plus separate first/second directional derivative bounds. The direction is raw, not normalized: derivatives are per unit of the ray parameter, with quadratic scaling of curvature.

Only finite exact singleton interval bindings participate in structural constancy. No interval midpoint, near-zero direction or sample value proves constancy. A subtree must also have a bounded, defined range; undefined arithmetic cannot disappear behind a constant derivative. Crossing and nearly crossing directions retain the conservative unbounded curvature. Original-DAG cancellation still carries its original execution uncertainty even when its mathematical directional derivatives vanish.

CPU schedule preparation and GPU lowering consume this evidence only for the exact qualified direction. Quadrature may use tighter directional slope/curvature; **position error still uses the full isotropic Lipschitz bound**, and field execution, exp, accumulation and coefficient charges remain. Unsupported/missing directional evidence retains the isotropic path. Rotated packets refuse GPU lowering. The transient payload schema is now **11 scalars/panel** for depth and **20** for general nested transport (superseding §6ay’s 9/16); the dynamic coefficient tail follows the new stride. Numeric panel/count/coefficient changes still preserve shader text and execute through fresh payloads. No native retained cache was introduced.

### Controlled proof and real authored results

For `sigma=(1-abs(x))*(1+0.5*z)` along z at x=0, the controlled device test uses the **same three field sites, shader text, integration algorithm, global/execution/position evidence and budgets**. Supplying directional evidence admits the depth; stripping only that evidence refuses at the same work. Both paths produce the identical device T, and RGB/T contain the independent analytic reference T=exp(-1.25). Full spatial curvature remains unbounded. This isolates a proof improvement without changing the value or relaxing the budget.

The actual four raw authored curtains retain the §6ay two full-box rays at x=0/2,y=0, clocks 0/3 in [0,3], nonzero source/attenuation, RGB ±0.01 per component and T ±0.006 (host target ±0.004). All **16 vector records / 64 scalar outputs** still contain the independent 4000/8000-cell cumulative Simpson references, agreeing below 1e-5. Those references retain CPU f32 vector/Perlin semantics and are numerical witnesses, not certified exact-real oracles. No author/device allowance was reduced.

| Medium | x=0 device sigma calls: previous → now | Current x=0 panels | x=2 calls / panels |
|---|---|---|---|
| Emerald | 3832 → **150** | 84 | 82 / 48 |
| Cyan | 3924 → **140** | 81 | 72 / 48 |
| Violet | 3228 → **94** | 55 | 94 / 54 |
| Crimson | 2186 → **94** | 54 | 88 / 51 |

Each dispatch still evaluates **zero emission fields**, using the previously derived proportional identity. The hard x=0 cases need about **23–34 times fewer extinction evaluations**. The four existing non-axis occupied emerald rays in the general nested kernel also improve: sigma/emission calls 176/176 → 84/84, 88/88 → 48/48, 62/62 → 44/44 and 390/390 → 108/108, with unchanged budgets/reference checks. This grants neither whole-image coverage nor a native FPS claim.

**Preparation remains a blocker:** added diagnostics observe roughly **93–142 ms per ray** in this uncontrolled Debug test, including proof/search, with 85–160 unique host sigma evaluations and 72–150 final device sites. This is not a controlled frame benchmark or a proposal to run that search per pixel. Reusable qualified spatial evidence or GPU work discovery must replace per-pixel CPU planning before native deployment. Native fused sampling already shares field work; device sample counts alone cannot establish a speedup.

### Final verification

Targets built and ran sequentially; `earthcall_webgpu` builds but was not installed or launched.

| Witness | Observed result |
|---|---|
| Line segmentation | **121/121**, including transverse/crossed/nearly-crossed/direction-scale/domain/cancellation controls |
| Line restriction | **57/57** |
| Integral mathematics | **85/85** |
| Expression/report | **36/36** |
| Radial segmentation | **41/41**, census 172032 samples with no proved-empty sample having positive emitter density |
| Ordinary GPU Integral | **32/32 Metal** |
| GPU line/general/reduced schedules | **155/155 Metal**, including controlled same-value/same-work evidence, direction refusal and all real records above |
| Native support certificates | **132/132 Metal**, including full 2560×1440 RGBA parity and existing eligibility/compilation regressions |

Logs: `/private/tmp/earthcall-ray-direction-{cpu,restriction,integral,expression,radial,integral-gpu,gpu,native}-verified.txt`; build `/private/tmp/earthcall-ray-direction-build-final.txt`. The certificate test’s existing timing output is not a measurement of the new continuum kernels. This was a focused pass, not a whole-suite run. Existing arithmetic/noise/exp premises remain **model-qualified**, not hardware-certified.

### Shipping ledger

| Gate | Landed now | Remaining closure |
|---|---|---|
| **1. Mathematical/error contract** | Direction-qualified first/second derivatives; exact structural constancy; full position/execution charges retained. | Existing model premises remain conditional; unsupported cases decline. |
| **2. GPU execution and affordable discovery** | Both scheduled kernels use the tighter proof; real hard-ray device work falls from thousands to 94–150 calls at unchanged budgets. | Reusable/device-side work discovery, preparation cost, and broad view/direction coverage. |
| **3. Native renderer** | Still unconnected. | Projected gate/clamp/1e-6-floor/scattering admission, coherent shared attenuation across overlaps, clipping/local frames/clocks and native edit/payload/device lifecycle. |
| **4. Shipped GPU performance** | No new frame-time or inhabited-motion claim. | Paired authored-reference accuracy and repeated end-to-end Metal costs including cold preparation, uploads, occupancy and fallback; then Person movement/visual acceptance. |

**Next:** derive affordable reusable or device-side scheduling evidence while establishing native projected-source admission. Different-ratio overlaps cannot be independently composited. T error must weight background/remaining light before being a final-pixel bound; the accepted-lattice `volumeOutputErrorBudget` is not silently a continuum budget. No save/data home, lighting, authored tolerance, installed app, native activation or default changed. There is no new visible native behavior to ask Zach to accept; existing Person checks remain open.

**Signed:** Codex / GPT-6.1 Sol / session `01a148a7-bd85-7550-a416-0e859a729c1a` / `2026-10-20T21:15:34-07:00`. Human origin: Zachary Zhang’s “NEXT PASS” continuation, authored-equation faithfulness criterion and requirement that mathematical meaning remain in OntoMath.


## 6ba. Ray families share preparation without host field sampling (2026-10-20)

Zach’s next-pass commission targets §6az’s remaining preparation bottleneck. `prepareRegionalLineTransport` now derives one complete schedule for **closed boxes of ray origins and raw directions**, over a fixed f32 parameter interval and explicit symbol domains. It takes **no field callbacks, performs no host field samples and computes no CPU integral**. The packet retains source snapshots, model, whole-family position halo and per-panel evidence. It is deliberately not host-admitted: `result` and sample counters refer only to a host mirror when one ran; the family packet has none. Each GPU ray evaluates its own original authored field and checks its own complete result/error budgets.

### Mathematical ownership and bounded preparation

`RegionCertificate::alongOver` now also accepts a closed direction box. Its first/second derivative bounds apply to every raw direction in that box. The earlier exact-ray API delegates to a singleton domain. Exact singleton zero components can prove transverse constancy; a nonzero-width interval containing zero cannot. Domain endpoints must be explicit finite ordered f32 values for device preparation. Interval arithmetic encloses every `o+s*d`, including negative parameters/directions, before adding the maximum family-wide positional halo. Full spatial Lipschitz and original-DAG execution charges remain distinct from the directional quadrature evidence.

Preparation uses a bounded priority queue of complete certified panels, ranked by their enclosure remainder estimates. The general nested integral additionally ranks variation of attenuation/source products: linear σ/ε do not imply a linear attenuated integrand. **Ranking chooses work; it never certifies accuracy.** There are at most the caller’s requested panels (Kernel ceiling 65536), and no uncovered sliver or failed panel is dropped. Unsplittable panels retain complete evidence. If complete certification cannot fit, preparation returns unavailable. Source, model, symbol domain and ray-domain changes require fresh proof data.

Both GPU schedule variants now guard the retained origin/direction boxes, frozen interval and symbol domains. Inputs one f32 ulp outside, NaNs, interval/clock escapes and unattainable result budgets refuse. Expanded directional domains cannot reuse narrower directional packets. Existing exact-ray packets retain equality qualification. The payload stays **11 scalars/depth panel and 20/general panel**; family qualification adds numeric parameters rather than ray-specific shader code. A moved origin family executes within independent analytic bounds through fresh proof parameters and **identical WGSL text**, while the old payload rejects it. No native cache, activation policy, retention or device-generation lifecycle was added.

### Executed evidence and tradeoffs

A synthetic affine σ with all three origin/direction components varying, clocks 0/3 and signed proportional RGB coefficients runs **64 RGB/T ray records** through one unchanged packet; every component contains its independent analytic integral. The general nested kernel independently executes the same family against analytic radiance. Both variants retain domain/budget refusal checks. The moved-family and stale-source witnesses exercise proof/payload refresh rather than assuming reuse.

For each actual raw authored Northern Veil curtain, one packet covers origins in **[-1/64,+1/64]³**, directions **dx=dy=0, dz in [255/256,257/256]**, the same full local z parameter interval as §6ay/§6az, and clock [0,3]. Four different rays × clocks 0 and 3 produce **8 occupied vector records per packet, 32 across the four media (128 scalar outputs)**. Every RGB/T result admits at unchanged **RGB ±0.01/component, T ±0.006** and contains independent original-expression cumulative Simpson references at 4000/8000 cells (agreement below 1e-5). These references preserve CPU f32 vector/Perlin semantics and remain numerical witnesses, not exact-real certification. A tiny dx=2^-20 is explicitly refused by these axial families; this does not establish coverage of general camera directions.

| Medium | Shared panels | Device sigma evaluations per ray | Maximum device T error bound across family witnesses | Debug shared preparation |
|---|---|---|---|---|
| Emerald | 128 | 242 | 0.00330044 | 203.943 ms |
| Cyan | 128 | 234 | 0.00292321 | 207.964 ms |
| Violet | 128 | 238 | 0.00266676 | 205.797 ms |
| Crimson | 128 | 242 | 0.00232957 | 209.013 ms |

Zero emission-field evaluations remain. **Tradeoff:** wider shared evidence uses 234–242 extinction evaluations per ray, versus §6az’s 94–150 on individually tailored hard rays. Preparation is now shared instead of evaluating/integrating every ray on the host, but the observed **204–209 ms/family** is still substantial. These uncontrolled Debug preparation diagnostics exclude GPU compilation, uploads, reference integration and frame composition; they are not a native cost benchmark or an amortized FPS claim. The test helper also recreates device resources between readback modes, so it does not establish persistent GPU residency. Retention, broader perspective/direction domains, economical tile/work selection or device-side discovery remain necessary.

A 128-panel uniform-family control refused the real-curtain budgets (e.g. emerald T bound about 0.0674). The retained priority preparation admits at the same panel cap/budgets by concentrating evidence/work; no tolerance or device allowance was tightened. All earlier single-ray references and controls remain in the final run.

### Final focused verification

| Target | Actual result |
|---|---|
| `ontomath_line_segmentation_test` | **132/132**, including family swept-box/derivative corners, full signed-interval coverage, exact-zero versus near-zero directions, invalid domains/models/work caps and retained unsplittable coverage |
| `ontomath_line_restriction_test` | **57/57** |
| `ontomath_integral_operation_test` | **85/85** |
| `ontomath_expression_evaluation_test` | **36/36** |
| `webgpu_integral_operation_test` | **32/32 Metal** |
| `webgpu_line_quadrature_test` | **176/176 Metal**, including all new family records/refusals and previous occupied single-ray witnesses |
| `earthcall_webgpu` | Builds; not installed or launched |

Named targets built and ran sequentially. Logs `/private/tmp/earthcall-ray-family-{cpu,restriction,integral,expression,integral-gpu,gpu}-verified.txt`; build `/private/tmp/earthcall-ray-family-build-final.txt`. This pass does not repeat the native certificate tour, radial census, whole suite or inhabited movement checks; §6az’s native 132/132 result remains dated evidence. Existing arithmetic/noise/exp execution premises remain model-qualified, not hardware-certified.

### Shipping ledger

| Gate | Landed now | Remaining closure |
|---|---|---|
| **1. Mathematical/error contract** | Direction-box derivatives, swept-family spatial/position/execution evidence; exact-ray behavior retained. | Conditional model premises and unsupported-domain refusals remain. |
| **2. GPU execution and affordable discovery** | One prepared proof packet serves different rays/clocks, with **zero host field samples/integrals** and actual GPU result-specific admission. | Economical preparation/retention and broad perspective/direction/work-allocation coverage, or device-side discovery; shared bounds increase per-ray device work in these witnesses. |
| **3. Native renderer** | Still unconnected. | Projected gate/clamp/1e-6-floor/scattering admission, coherent overlap attenuation, local frames/clocks/clipping and native edit/payload/device lifecycle. |
| **4. Shipped GPU performance** | No new frame-time or inhabited-motion claim. | Paired authored-reference accuracy and repeated end-to-end Metal timing including cold proof preparation, uploads, occupancy and fallback; then Person evidence. |

**Next:** establish the native projected-source admission contract and an economical retained/device execution strategy for these families. Do not turn a 200 ms family preparation into a per-frame-per-pixel loop. Different-ratio overlapping media still require coherent shared attenuation; T uncertainty must weight background/remaining light before forming a final-pixel budget. The accepted-lattice `volumeOutputErrorBudget` is not silently a continuum budget. No save/data home, lighting, authored tolerance, installed app, default switch or native activation changed. No new visible native behavior needs a new Person check; existing visual/movement checks remain open.

**Signed:** Codex / GPT-6.1 Sol / session `01a148a7-bd85-7550-a416-0e859a729c1a` / `2026-10-20T21:45:35-07:00`. Human origin: Zachary Zhang’s “NEXT PASS” continuation, his authored-equation faithfulness criterion and OntoMath ownership correction.


## 6bb. Preparation-cost objection, rejected memo trial and resident replay handoff (2026-10-20)

Zach correctly objected that ~200 ms every frame would destroy the roughly 20 FPS baseline he reports, then asked to wrap up and preserve the handoff. **No preparation reduction or native FPS gain is claimed.** The box-proof memo trial did not measurably reduce cold cost and was removed. Production mathematics/rendering remains the §6ba implementation.

The retained test adds 32-dispatch resident replay with unchanged pipeline/proof/ray buffers, a final RGB/T bit comparison, and separate setup versus completion/readback batch wall time. Final restored-source Metal result: **180/180**. Cold preparation remains 203–207 ms; the resident batch is 15.67–16.02 ms for 32 dispatches of eight records, not a native-frame measurement. These eight-record compute batches are not full-image/native frame timing. A bounded profiler identified repeated Perlin lattice-range work as the next investigation; remedies are unimplemented. [Exact checkout, evidence, rejected patch, probe/rebuild instructions and next-agent pitfalls](../../audits/RAY_FAMILY_PREPARATION_COST_HANDOFF_2026-10-20.md).

**Shipping ledger:** mathematical/error contract and shared GPU execution remain as §6ba; economical preparation/retention and broader directions remain open; native projected-source/overlap/lifecycle integration remains unconnected; end-to-end native timing and inhabited movement remain open. No save, default, tolerance, lighting, installed app or native timestamp changed. Existing Person checks remain open.

**Signed:** Codex / GPT-6.1 Sol / session `01a148a7-bd85-7550-a416-0e859a729c1a` / `2026-10-20T21:59:22-07:00`


## 6bc. Exact proof-construction reuse: cold family preparation −33% in Release, every panel bit-identical (2026-10-20)

Continues Codex's preparation-cost handoff (§6bb; [audit](../../audits/RAY_FAMILY_PREPARATION_COST_HANDOFF_2026-10-20.md)) after Zach's instruction to "catch up with where he left off and then do the next pass". Zach's objection stands: a per-frame ~200 ms preparation would destroy his reported ~20 FPS baseline. This pass does **not** make preparation per-frame, and claims no native FPS change.

**First finding: the 200 ms figure is mostly a Debug-build artifact.** The same probe, built against a Release (`-O3`) configuration of the same sources, prepares the primary curtain family in **17.8–18.0 ms** (best of 20, per field; four Northern Veil fields). Codex's 203–207 ms was a Debug measurement. Release is the honest basis for a shipping claim; both are recorded below.

**Four exact reuses, each a pure function of identical inputs** (no bound, parameter, panel count, admission or error allowance changes):

1. `certifyBox` builds each distinct box evaluator once. The pure second derivatives ∂ᵢᵢ reuse the direction-eᵢ evaluators of the Lipschitz pass; the device-execution evaluator is a copy of the direction-0 range evaluator taken *before any query* (the same object a second construction would build). 11 constructions per box → 7.
2. `constantUnder` is memoized per node for one sign vector at a time. It was re-walked from every node of every derivative recursion (quadratic in the DAG), with string-keyed `exactDegreeOn` lookups at each polynomial leaf.
3. Composite nodes beneath a switch get a range memo keyed by `([s0,s1], signs)`. It stores the range *and* whether evaluation reports undefined (a set-only flag that no branch reads), so a hit answers exactly as recomputation would. A nested query under another key cannot poison it: the store re-checks the key.
4. `classicPerlin3LatticeRange` (Codex's named candidate) gets a 256-entry thread-local direct-mapped memo keyed by **all six f32 endpoint bit patterns**. It answers only an identical box, never a neighbouring one. It is named Kernel scratch of a pure mathematical answer (Refusal 6 comment in source).

**Evidence.**

- A scratch digest probe (scratchpad only, not in the repo or CMake) prints every schedule field in hex floats:
  - `lo`, `hi`, `pointError`, `admitted`;
  - each panel's interval;
  - both bands' cap, L, width, sup, execution, Hessian, low, high and branch signature;
  - both directional bounds.
- Baseline and each step: **2568-line digest byte-identical** (`cmp`) at every step, across all four fields.
- Each preparation runs on a fresh thread, so the thread-local memo starts empty and the timing is honest cold.

| step (Release, best of 20 per field) | ms |
|---|---|
| baseline (`4e8c47cee`) | 17.5–18.0 |
| + evaluator reuse | 15.4–16.2 |
| + `constantUnder` memo | 13.6–13.9 |
| + signed range memo | 12.9–13.1 |
| + Perlin six-endpoint memo (fresh thread per prep) | **11.8–12.2** |

Debug, same probe: 117.5–118.3 ms best per field (Codex's 203–207 ms before; the test's own `FAMILY` line reads 117.2 ms), digest likewise byte-identical.

**Relation to Codex's rejected trial.** His box-proof memo (ranges, derivatives, constancy) was rejected because Debug cold cost "stayed around 200 ms", and he warned against restoring it merely because tests passed. It was not restored. This pass is an independent implementation, admitted on a different basis: Release measurement, a stepwise attribution of each change, and a bit-identical full-schedule digest.

**Verification.**

- `ontomath_line_segmentation_test` 132/132.
- `ontomath_integral_operation_test` 85/85.
- `ontomath_expression_evaluation_test` 36/36.
- `ontomath_veil_transport_feasibility_test` 2/2.
- `webgpu_line_quadrature_test` **180/180 on Metal** (55 s, run alone), including the four resident-replay bit comparisons, the family-escape refusals and the field-edit refusal.
- All tests ran one at a time.

**Remaining profile (Release, after this pass).** Evaluator construction and destruction are now about 40% of preparation: per-evaluator `std::map<std::string, Interval>` copies and per-node `vector<vector<double>>` allocation, plus coefficient `Term::evalRange`. The next exact step is a flat, index-keyed evaluator binding layout, or sharing direction-independent coefficient ranges across evaluators. The latter is exact only when proved bit-identical, which has not been done. 12 ms is still a whole frame, so preparation must stay retained and edit-invalidated, never per-frame.

**Shipping ledger:**

- Mathematical/error contract and shared GPU execution: unchanged from §6ba.
- Cold preparation: −33% (Release), still about one frame. Economical retention/invalidation and broader directions remain open.
- Native projected-source, overlap and lifecycle integration: unconnected.
- End-to-end native timing and inhabited movement: open.
- No save, data home, default, tolerance, lighting, installed app or native timestamp changed. No new visible behavior, so no new Person check. Existing checks remain open.

**Signed:** Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-20T22:20-07:00. Human origin: Zach's "catch up with where he left off and then do the next pass", and his frame-budget objection. Codex originated the six-endpoint Perlin memo candidate and the probe; the other three reuses and the Release finding are mine.


## 6bd. A camera-independent proof grid: hierarchical certification of the real curtains, 10–19× cheaper, exact against the flat grid (2026-10-20)

**Human origin.** Zach: "YASSS NEXT PASSASSSSSS", continuing the preparation-economy gate from §6bb/§6bc. Codex set the bar in §6av: "Regional execution must avoid paying for empty panels and must repay certificate preparation, lookup, shader occupancy and fallback cost."

**Why not keep shaving the family.** §6bc brought one family to ~12 ms (Release). But a family's proof is tied to its ray domain: the witnessed family varies only origin and direction magnitude, and it *refuses* a tiny transverse direction change (Metal witness). Covering a view therefore costs per-family proofs that grow with the number of view directions, and they are re-proved whenever the camera moves. A constant-factor speedup does not change that scaling.

**What is direction-independent.** `RegionCertificate`'s cells (§6at/§6av) prove the field over spatial boxes for a whole symbol domain. Here that domain is a 3 s clock window and all ω. Any ray of any camera can read those proofs, so the economy question is the cost of proving the grid once per edit or clock window.

**Measured (Release, scratch probes, medium frame, t ∈ [0, 3]).** The flat grid costs ~45 µs per cell whether or not the cell is empty, and **96–98% of cells are exactly zero**:

| curtain | h=4 cells | flat | exactly 0 |
|---|---|---|---|
| primary emerald | 36,936 | 1.69 s | 96.7% |
| secondary cyan | 34,960 | 1.54 s | 96.8% |
| accent violet | 36,936 | 1.65 s | 96.5% |
| deep crimson | 22,572 | 1.05 s | 96.0% |

**The remedy: hierarchical certification** (the interval branch-and-bound / sparse-majorant-grid pattern). Certify a containing box. If its mathematical range is exactly [0, 0], the field is ≡ 0 on every subset, so no sub-cell is visited. Otherwise split the longest index axis in half. A proof over a box is a proof over each of its subsets: this never reuses a *different* box's bound (Codex's pitfall), only a *containing* one.

| Release | h=4 | h=2 | h=1 |
|---|---|---|---|
| flat (per curtain) | 1.0–1.7 s | 7.7–12.9 s | (2.2M cells, not run) |
| hierarchical | **103–264 ms** | **460–707 ms** | 2.7–4.3 s |
| proofs (emerald) | 4,079 / 36,936 | 18,887 / 279,979 | 99,231 / 2,179,269 |

Occupied leaves grow ~5.4× per halving (sheet-like curtains), so work follows the curtain surface, not the volume.

**Exactness, checked cell by cell against the flat grid** (h=4 and h=2, all four curtains, 1,127,122 cells):
- Every occupied leaf is **bit-identical** to the flat cell's certificate. Leaves are built by the very box construction `over()` uses (`indexBox`, now shared).
- Every other cell lies in exactly one zero block and is also exactly zero when certified alone. Execution, L and H are 0 as well; only the branch signature differs, because a small cell decides more switches than its block.
- So the contract is: for each cell, either the flat certificate exactly, or a containing proof of ≡ 0. A consumer may skip such a cell (exact zero contributes zero error) or evaluate it under the block's own certificate.

**Landed.**
- `RegionProofGrid` and `RegionCertificate::proveGrid(lo, hi, maxProofs, why)`, with a work cap, refusal on any uncertifiable cell, and an explicit stack. Occupied leaves also fill `over()`'s cache: the same answers, so the CPU mirror gets them free.
- `over()`'s cell box construction factored into `indexBox` (pure refactor).

**Verification.**
- `ontomath_line_segmentation_test` **141/141**: 9 new checks on a clamp ball, covering partition, bit-identical leaves, zero agreement, work ≪ cells (933 proofs / 4,096 cells), work-cap refusal and non-finite refusal.
- `ontomath_veil_transport_feasibility_test` **10/10**: new real-curtain witnesses at h=8 over every medium box, t ∈ [0, 3], 0 mismatches. Debug: hierarchical 0.41–0.47 s vs flat 1.5–2.4 s per curtain.
- Integral 85/85; `webgpu_line_quadrature_test` **180/180** (the refactored `over()` path, unchanged family preparations ~117 ms Debug); all run sequentially.

**What this does not claim.**
- No renderer reads the grid yet, and no native FPS change.
- A 3 s window at h=4 costs ~0.6 s for all four curtains (Release). That is retained, camera-independent work, but not yet cheaper than the window it covers at h=2.
- Making rebuilds incremental across clock windows is open: for example, re-prove only blocks whose time-extended proof fails, or prove a longer window.

**Next (the GPU consumer, Codex's gate 2/3).**
- Upload occupied leaves as cell constants (L, H, sup, low/high, execution) in a sparse brick layout. Zero blocks become empty bricks.
- A WGSL DDA visits a ray's cells and skips empty bricks with exactly zero contribution.
- Per-ray panels take their constants from the cells they touch: §6at's a-posteriori march (handoff step 3), now direction-free.
- Measure against the current marcher on the native frame, including upload, lookup, occupancy and fallback cost, per Codex's bar.

**Shipping ledger:**
- Mathematical/error contract: unchanged. The grid is exact against flat certification.
- Economical preparation: a camera-independent grid exists and is 10–19× cheaper than flat, but has no GPU consumer and no incremental clock-window rebuild yet.
- Native renderer integration: unconnected.
- Shipped performance: no claim.
- No save, data home, default, tolerance, lighting, installed app or native timestamp changed. No new visible behavior, so no new Person check.

**Signed:** Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-20T22:40-07:00. Human origin: Zach's "NEXT PASS" continuation of the preparation-economy gate, and his frame-budget objection. Codex originated the regional grid's execution semantics and the "repay preparation, skip empty panels" bar. The hierarchical proof, its exactness contract and the measurements are mine.


## 6be. The device grid march: one proof grid serves every ray direction, soundly; admission is blocked by kinks (2026-10-20)

**Human origin.** Zach: "BROOOOO NEXT PASSSSSSSSS ANDN KEEP THE ACCOUNT OF HOW MUCH IS LEFT UNTIL THE RAY TRANSPORT WORK BUYS MORE FASTER NORTHERN VEIL THAN BEFORE". The account is now a standing section of the [task](../../Agenda/Tasks/Specific%20Tasks/Rendering%20and%20OntoMath/Ray_Domain_Transport_Compilation/Ray_Domain_Transport_Compilation.md#distance-to-a-faster-northern-veil). His generality question became its own [mission](../../Agenda/Tasks/Specific%20Tasks/Rendering%20and%20OntoMath/Proof_Grid_Generality_Witness/Proof_Grid_Generality_Witness.md), as he asked.

**Landed.**
- **Dilated proofs.** `proveGrid(..., margin)` certifies every cell and zero block on its box widened by `margin` (outward f32). With margin 0, leaves remain exactly `over()`'s cells.
- **Every panel ends on a cell face.** f32 rounding plus the positional halo therefore always reaches the neighbouring cell. Taking the worst of both cells would lose the Hessian at every face, because branch signatures cannot be compared on a device. Dilation makes one cell's proof cover its own panels.
- **`compileGridDepthTransport` (`lineGridDepthAt`).** A per-ray DDA over the dense cell index:
  - zero cells contribute exactly 0 and are never evaluated;
  - occupied segments reuse `lowerScheduledTransport`'s depth-panel arithmetic (now the shared `kRayProofArithmetic`) with that cell's constants;
  - sub-panels per cell (≤ 64) are chosen from the budget, as a work choice only;
  - before a panel uses a cell, the device checks that its outward-rounded swept box ± 2·halo lies inside the dilated cell, with power-of-two cell and margin so faces are exact f32; otherwise the ray refuses.
- **Refusals:** a clock outside the proved window, a ray leaving the grid, an edited field (source snapshot), a grid without margin, an incomplete partition, or the panel cap.

**Metal witness** (`webgpu_line_quadrature_test`, **201/201**). For each real curtain: one h=4, δ=1/256 grid over the medium box (t ∈ [0, 3]), and 16 rays in 8 directions including pure x, pure y and oblique, at two clocks. A §6ba family *refuses* those directions.
- **Sound everywhere:** every one of 64 rays returns a finite bound containing an independent CPU Simpson reference. The reference's own coarse/fine spread is charged against the bound, because uniform Simpson converges first-order across kinks.
- **Device values match the reference to ~1e-7. The bounds are loose:** 0.01–0.15. Admission at T tolerance 0.006 is **22/64**: 8, 4, 6 and 4 per curtain. Rays through empty space cost 0 σ calls.

| curtain | proofs | occupied | mean σ calls / ray | skipped zero cells | 32×16-ray batch |
|---|---|---|---|---|---|
| emerald | 4,079 | 1,230 | 529 | 36.5 | 59 ms |
| cyan | 3,175 | 1,130 | 620 | 34.0 | 75 ms |
| violet | 4,161 | 1,300 | 658 | 35.6 | 61 ms |
| crimson | 2,789 | 896 | 641 | 34.4 | 63 ms |

(Debug host proving 1.1–1.5 s; small-dispatch batches are not native frame time.)

**Diagnosis: kinks, not the grid.** The emerald σ is `0.1·clamp(1−|x|/75)·clamp(0.25(y+16))·clamp(1−(y+16)/32)·clamp(1−|z − wave(x)|/3.2)·(0.68+…)·clamp(0.7+0.3·noise(0.08p))`, a product of tent profiles.

| cell size | finite H | with an undecided switch |
|---|---|---|
| h=4 | 0 / 1,230 | all |
| h=1 | 29% | 71% |
| h=0.25 | 77% | 23% |

A cell holding a kink has no Hessian, so its bound is first-order (∝ L·W²/m), and the panel cap is hit. Uniform refinement to second order costs millions of cells. A tolerance change is not a remedy.

**Next: kink-aware device panels**, which is this plan's own Rung 2 segmentation brought to the grid march.
- Store each occupied cell's undecided switches.
- Per ray segment, locate each undecided switch's crossing (linear arguments in closed form; z − wave(x) by certified bracketing with its own derivative bound), and split panels there.
- On each side, use branch-decided constants: certify cells per sign assignment, or per sub-box on one side.
- This should make H finite on almost every panel, turning the bound second-order and cutting σ calls.
- Then RGB through Codex's shared depth reduction, then the cost A/B.

**Shipping ledger:**
- Mathematical/error contract: unchanged and exact. The grid march is sound in every direction.
- Economical preparation/execution: a camera-independent grid and its device consumer exist. Admission is 22/64 (kinks), and work is cap-bound.
- Native renderer integration: unconnected.
- Shipped performance: no claim.
- No save, data home, default, tolerance, lighting, installed app or native timestamp changed. No new visible behavior, so no Person check.

**Signed:** Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-20T23:12-07:00. Human origin: Zach's instruction above. Codex originated the per-panel depth arithmetic, the a-posteriori region march and the native gates. The dilated grid, the device DDA, its containment check and the kink diagnosis are mine.


## 6bf. Kink-aware device panels: occupied admission 4/42 → 24/42; the declared execution model is now the blocker (2026-10-20)

**Human origin.** Zach: "BROOOOOO YAYAYASSS NEXT PASSSSSSSS". This is step 4 of the [distance account](../../Agenda/Tasks/Specific%20Tasks/Rendering%20and%20OntoMath/Ray_Domain_Transport_Compilation/Ray_Domain_Transport_Compilation.md#distance-to-a-faster-northern-veil). It brings this plan's own Rung 2 idea (split a ray where a switch changes sign) onto the grid march.

**Correction to §6be.** Its "22/64 admitted" counted the 22 rays that never touch a curtain. Measured on the same code with kink evidence off, the occupied figure is **4/42**. The test now reports occupied admission separately.

**Host (`proveGrid(…, margin, conditionalSwitches)`).** For each occupied cell, `conditionalEvidence` records:
- its relevant undecided switches (`relevantUndecided` under the cell signature, at most the cap; Select pieces and switches without an authored operand are excluded);
- each switch function's sup|∇g| (`lipschitzBoundOverBox`) and device error (`switchSlack` under the device model, plus the f32 rounding of a clamp threshold);
- one `certifyBox` per sign assignment, with **forced** starting signs.

A forced certificate bounds the branch expression over the whole cell, which equals σ only where those signs hold; the device must prove that first. Execution slack is never forced.

Census (Release, h=4, cap 6, emerald): 1,118/1,230 cells carry evidence. **Every conditional certificate has a finite Hessian** (23,470/23,470), and 73% are exactly zero. Cost 1.3 s (cap 8: 1,223 cells, 2.2 s).

**Device (`lineGridDepthCore`).**
- At a point a, switch g cannot change sign within (|g(a)| − e_g − L_g·halo)/(L_g·|d|). All arithmetic is outward-rounded: the numerator down, the rate up, the step end down.
- Runs of constant signs are extended by such steps. Each run uses the certificate for its signs, and a run whose certificate is exactly [0, 0] is skipped without evaluating σ. That is sound: there σ ≡ 0, so nothing is computed and nothing is wrong.
- Near a crossing, slivers under the cell's unconditional constants double in width until the signs are proved again.
- Switch functions are lowered from their authored operands with the production emitter, as Codex's support killers do.
- Work choice per run: the cheaper of the first- and second-order panel counts for the run's budget share, but never driving the mathematical part below a quarter of the run's own execution bound.

**Metal (`webgpu_line_quadrature_test` 201/201, same 16 rays × 4 curtains, 8 directions, two clocks):**

| | occupied admitted (T tol 0.006) | σ calls/ray | switch evals/ray | refused rays' depth bound, math / exec |
|---|---|---|---|---|
| kink evidence off | **4/42** | 529–658 | 0 | 0.034–0.052 / 0.006–0.012 |
| kink evidence on | **24/42** | 364–500 | 334–564 | 0.0017–0.0078 / 0.006–0.012 |

- All 64 rays remain sound against the independent reference.
- Empty rays still carry the device exp allowance's 2⁻¹⁰ ≈ 0.000977 floor.
- Batches with kink evidence take longer (88–119 ms vs 56–71 ms for 32×16 rays), because switch evaluations and branch divergence are added. These are small compute dispatches, not frame time.

**What blocks the other 18/42.** On every refused ray, the execution part of the depth bound *alone* (0.006–0.012) exceeds the whole 0.006 budget. It scales with occupied path length × the per-sample device error, which the declared model's 2⁻¹⁰ allowance per trig/exp call dominates. That is §6at/§6au's old finding, now isolated. The remedy is a tighter **declared** device model (Codex's open Metal profile work; the declared execution model is Zach's ⚑ decision), or authoring that charges fewer trig calls (a Let-shared wave value). It is never a silent tolerance change.

**Also open:**
- Kink-evidence cost: prune sign assignments the cell proves infeasible.
- Total budget is allocated across the whole ray span, including its empty part.
- RGB through the shared depth reduction (step 5).
- Then the cost A/B (step 6).

**Shipping ledger:**
- Mathematical/error contract: unchanged and exact; sound on every ray in every direction.
- Economical execution: occupied admission is 24/42; execution-model-bound; proving is ~1.3 s per curtain per clock window (Release).
- Native renderer integration: unconnected.
- Shipped performance: no claim.
- No save, data home, default, tolerance, lighting, installed app or native timestamp changed. No visible behavior, so no Person check.

**Signed:** Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-20T23:45-07:00. Human origin: Zach's instruction above. Codex originated the switch-operand lowering pattern (support killers), the switch slack office and the device model. The forced-sign certificates, root-free run stepping, doubling slivers and execution-balanced work choice are mine.


## 6bg. The first full-image cost measurement: the certified grid march is ~18× slower than today's frame; the bound, not the field, is the reason (2026-10-20)

**Human origin.** Zach: "YASSSS NEXT APSSSSSS". With step 4b gated on the declared device model (⚑ Zach/Codex), this pass previews step 6 of the [distance account](../../Agenda/Tasks/Specific%20Tasks/Rendering%20and%20OntoMath/Ray_Domain_Transport_Compilation/Ray_Domain_Transport_Compilation.md#distance-to-a-faster-northern-veil), because it decides whether the lane can make the Veil faster at all.

**Full-image depth march** (`scratch/probes/grid_full_image_cost.cpp`, never in CMake).
- Codex's aurora/inside camera: eye (0, 50, 75) → (40, 62, 110), 60° fovy, every pixel of 2560×1440.
- Rays are generated on the device, clipped to each medium box (×0.98), and run through `lineGridDepthAt` (h=4, δ=1/256, kink cap 6, T tol 0.006) with 8×8 workgroups.
- Completion-fenced batches of four.

| curtain | ms per full image | pixels hitting box | admitted | σ calls / switch evals per hit pixel |
|---|---|---|---|---|
| emerald (camera inside it) | 1,198 | 3.69M | 21.7% | 570 / 613 |
| cyan | 356 | 2.86M | 78.9% | 150 / 174 |
| violet | 469 | 3.69M | 88.2% | 133 / 205 |
| crimson | 439 | 3.69M | 86.9% | 155 / 186 |
| **total (depth only)** | **2,463** | | | |

Scaling: 640×360 211 ms, 1280×720 664 ms, 2560×1440 2,463 ms. Codex's 10-15 controlled series measured the **whole** current frame for this view at ~136–141 ms. So the grid march is **~18× slower before colour, compositing, native gates or a fallback for refused pixels.** Compute dispatches, not native frame time; same machine.

**Why: an oracle** (`scratch/probes/grid_sampling_oracle.cpp`).
- For 64 inside-view pixels per curtain: the smallest uniform Simpson count over each occupied span whose *true* |ΔT| ≤ 0.003 against a 20,000-point reference.
- Results: median 5 samples (emerald, cyan, violet), 17 (crimson); **~8.5 σ samples per pixel summed over all four curtains.**
- Codex's fragment-demand census: the native renderer spends ~29 positive-medium evaluations per inside ray (~58 transport samples).
- The certified march spends ~1,000.

The fields are smooth; **the certified bound is ~100× pessimistic**, for these reasons:
1. The panel bound is second order: 2.25·w·min(range width, L·w/2, H·w²/8). Simpson's true error is fourth order, ≤ w⁵·sup|f⁗|/2880.
2. Its constants are worst cases over 4-unit cells.
3. Execution accumulates per unit length under the 2⁻¹⁰ per-trig model (step 4b).
4. Switch stepping costs as much again as σ.

**What this means for the goal.**
- The only lever that can close the gap is **4c**: certified fourth-order bounds per smooth run.
  - Third/fourth directional derivative ranges through every node kind.
  - Classic Perlin is only C² (quintic fade), so its lattice planes must be split like kinks; inside a lattice cell it is polynomial.
  - Rough sizing from the curtain's frequencies: f⁗ ≈ 0.07·0.66⁴ ≈ 0.013 gives panels of ~2 units and ~20–40 calls per pixel, i.e. around **parity** with the native ~29, not a clear win.
- Even reaching the oracle floor could beat the native field-evaluation count by at most ~3×.
- So the lane's distinctive value today is **proved accuracy**, not speed; a speed win is not in evidence.
- Recorded honestly, as the account promised. Zach decides whether the lane continues toward speed parity via 4c, or is re-scoped to certified accuracy.

**Shipping ledger:**
- Mathematical/error contract: unchanged, sound.
- Economical execution: measured, ~18× slower than today's frame.
- Native renderer integration: unconnected and not recommended for activation on speed grounds.
- Shipped performance: none; this pass refutes a near-term speed claim for the current march.
- No production source changed this pass; probes and documents only. No save, data home, default, tolerance, lighting, installed app or native timestamp changed. Nothing visible, so no Person check.

**Signed:** Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-20T23:58-07:00. Human origin: Zach's standing request for a faster Veil and the account of its distance. Codex originated the aurora/inside fixture, the ~136–141 ms baseline series and the fragment-demand census used for comparison. The full-image probe, the oracle and the diagnosis are mine.


## 6bh. Fourth-order preview: even tight fourth-order certificates reach only parity, so 4c is not built (2026-10-21)

**Human origin.** Zach chose option (A) of §6bg ("yes a"): estimate, before building it, the sample count a fourth-order certified bound would need, and build 4c only if it is about **15 or fewer σ samples per pixel**.

**Probe** (`scratch/probes/grid_fourth_order_preview.cpp`, never in CMake). It is uncertified and deliberately optimistic, and runs on 256 aurora/inside pixels (16×16 over 2560×1440, t = 0), all four curtains:
- **Smooth runs.** Along each ray's occupied span, σ is classified smooth where the 4th and 2nd directional differences at steps 0.25 and 0.125 agree. Kinks and Perlin's C² lattice planes fail that test. Each non-smooth stretch becomes one boundary at its midpoint, costing one located sliver (2 samples).
- **Constants per run.** sup|σ⁗| and sup|σ″|, either along the ray ("tight") or worst over 24 random points in each crossed 4-unit cell ("cell").
- **Allocation.** The 0.003 depth budget is split optimally across runs. Fourth order: E = L⁵M/(2880n⁴). Second order, the march's form: E = 2.25·M·L³/(8n²).

| bound | mean σ samples/pixel | median | p90 |
|---|---|---|---|
| 4th order, tight | 24.9 | 20 | 45 |
| **4th order, cell-wide** | **27.8** | 25 | 52 |
| 2nd order, tight | 57.3 | 34 | 146 |
| 2nd order, cell-wide | 70.5 | 42 | 181 |

References: the oracle ~8.5 (§6bg), the native renderer ~29 (Codex's census), the measured certified march ~1,000. On average 4.4 smooth runs per pixel (all curtains). The 8×8 run agrees: 24.0 / 27.1 / 60.0 / 71.6.

**Decision under Zach's rule: do not build 4c.** A cell-constant fourth-order certificate needs ~28 samples/pixel, about parity with the native ~29, and every unmodelled factor pushes it higher:
- interval overestimation of the certified derivative ranges;
- sup values sampled at 24 points per cell (an underestimate);
- the per-length execution allowance of the declared device model (4b);
- the device's online allocation instead of this optimal one.

**Two further findings for whoever continues.**
1. The measured march (~1,000) is ~14× worse than its own idealised second-order form (~70). Most of its cost is implementation looseness: overestimated certified H, uniform budget shares across the whole span, the 64-sub-panel cap, and wide uncertain zones from the trig allowance. Fixing those would make the certified march cheaper, but still not faster than the native.
2. The native renderer's ~29 positive-medium evaluations per pixel sit ~3.4× above the oracle's ~8.5. On these fields, any further speed for the Veil lies in the native renderer's own sample demand, not in replacing it with certified transport. Under Zach's faithfulness rules that is a lattice-contract question, his to decide.

**What the lane still owns.** A sound, any-direction, camera-independent *proof* of each pixel's transmittance error (§6bd–§6bf). This is a correctness instrument: it can certify what a renderer draws, audit the native output against the continuum, or refuse where it cannot prove. It is not a faster renderer.

**Shipping ledger:**
- Mathematical/error contract: unchanged, sound.
- Speed: the lane's best case is parity; 4c is not built.
- Native integration: not recommended for speed.
- No production source changed (probe and documents only). No save, data home, default, tolerance, lighting, installed app or native timestamp changed. Nothing visible, so no Person check.

**Signed:** Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-21T00:02-07:00. Human origin: Zach's choice (A) and its build rule. Codex originated the native census and fixture used for comparison. The probe, its accounting and the verdict are mine.


## 6bi. Review response: the direct Simpson Peano constants are right and now in the grid march; the C2 floor is ~40–50 samples, not 10–14 (2026-10-21)

**Human origin.** Zach: "THE OTHERS REVIEWED UR WORKKKKKKK". The reviews, all in `agent intercom/communication-threads/sdf-and-rendering/`:
- [Aetherion / The Firmament, relayed by Prism](../../../agent%20intercom/communication-threads/sdf-and-rendering/AETHERION_FIRMAMENT_REVIEW_RELAY_6BG_6BH_2026-10-21.md)
- [🌈☀️ Prism Sun's independent review](../../../agent%20intercom/communication-threads/sdf-and-rendering/PRISM_INDEPENDENT_REVIEW_C2_SIMPSON_GRID_ECONOMICS_2026-10-21.md)
- [Prism's architectural addendum](../../../agent%20intercom/communication-threads/sdf-and-rendering/PRISM_ARCHITECTURAL_ADDENDUM_AFTER_C2_REVIEW_2026-10-21.md)

**Their correction holds.** I priced the second-order Simpson error through Codex's generic interpolation envelope, 2.25·w·min(W, L·w/2, H·w²/8), i.e. 9/32·H·w³. The direct Peano kernels of one unweighted Simpson panel give tighter constants. I verified them numerically from the kernels:
- ∫|K₁| = 5h²/9, i.e. 5w²/36 (the old charge was 1.125·w²: 8.1×);
- ∫|K₂| = 8h³/81, i.e. **w³/81** (the old charge was 9/32: **22.8×**);
- ∫|K₄| = h⁵/90, i.e. w⁵/2880.
- The range term is w·(high−low), since positive weights put both integral and rule in [low, high]·w (the old charge was 2.25×).

I was wrong to treat "~70 idealised second-order evaluations" as the C2 floor.

**Their prediction does not hold under the same probe.** `scratch/probes/grid_fourth_order_preview.cpp`, 256 inside pixels, uncertified and optimistic:
- C2 runs split only where σ′ jumps (a second difference that grows like 1/h); Perlin's C² lattice planes are not split, as they asked.
- Shared endpoints are counted once; each located kink costs one sample.

| bound (σ samples per pixel, all four curtains) | mean | median | p90 |
|---|---|---|---|
| direct 1/81, C2 runs, tight | 40.1 | 31 | 85 |
| direct 1/81, C2 runs, cell-wide | 40.3 | 31 | 85 |
| **the march's own structure (C2 runs cut at 4-unit cell faces, cell M₂), direct 1/81** | **49.8** | 38 | 109 |
| same structure, the old 9/32 | 166.2 | 114 | 363 |
| fourth order, cell-wide (§6bh) | 27.3 | 25 | 48 |
| native (Codex's census) / oracle | ~29 / ~8.5 | | |

The constant buys 3.3× in-structure, but simple √22.8 scaling misses two things:
- **A per-run floor:** 3.6 C2 runs per pixel, each ≥ 1 panel.
- **Large per-run curvature maxima** (σ″ up to ~0.07–0.1, from noise curvature times the prefactors). A sup bound cannot exploit the sign cancellation that makes the oracle's true Simpson error tiny.

Splitting only at real kinks also leaves long runs with one large sup; finer local constants help a C2 bound, so lattice-plane splits are a free work choice, not leakage, when they lower the sup.

**Landed: `gridPeano` in the grid depth march.** min(w·W, ⌈5/36⌉·w²·L|d|, ⌈1/81⌉·w³·H|d|² where H is finite), with constants rounded up one ulp. The work choice is derived from the same constants. Codex's scheduled/family lowering is unchanged: its radiance path integrates a weighted integrand, and its depth path could adopt the same functional, which is his call. The 1.2 execution factor is unchanged.

**Measured.**

| | before (§6bf/§6bg) | after |
|---|---|---|
| Metal witness (`webgpu_line_quadrature_test`) | 201/201 | **201/201** (every ray still inside the tighter bound against the independent reference) |
| σ calls per test ray | 364–500 | **89–132** |
| occupied rays admitted | 24/42 | 24/42 (each refused ray is execution-bound: 0.006–0.012 of the 0.006 budget) |
| full image, aurora/inside 2560×1440, depth only | 2,463 ms | **1,484 ms** |
| σ calls / switch evaluations per pixel (sum of curtains) | ~1,000 / ~1,180 | ~424 / ~1,177 |
| same image, kink evidence off | | 1,584 ms with ~1,590 σ calls |

The last row answers Prism's break-even question directly: on this device a switch-function evaluation costs about as much as a σ evaluation, so kink stepping converts σ work into switch work almost one for one.

**Verdict, unchanged in direction and now on the reviewers' own test.**
- The C2 floor is ~40–50 samples/pixel in the march's structure, above the native ~29 and the ≤ 15 gate.
- Fourth order is the best case at ~27, i.e. parity.
- The realised march is ~11× slower before colour, compositing, gates or fallback.

Prism's architectural points stand and are adopted:
- sound ≠ tight ≠ economical;
- split only where a proof premise changes (or where a split is a profitable work choice);
- the grid is an execution strategy only if it wins, and otherwise a correctness oracle;
- a complexity preflight with a kill condition before theorem-grade implementation. §6bd–§6bf should have had one; I accept that.

**Shipping ledger:**
- Mathematical/error contract: tighter and still sound (Metal 201/201).
- Speed: ~11× slower; not a path to a faster Veil.
- Native renderer integration: not recommended for speed.
- No save, data home, default, tolerance, lighting, installed app or native timestamp changed. Nothing visible, so no Person check.

**Signed:** Claude Code · Claude Opus 5.5 · session `f3af84cf-bfe3-429d-b417-2d533119f169` · 2026-10-21T01:05-07:00. Aetherion and Prism originated the direct-constant correction, the C2-split rule and the break-even framing. The kernel verification, the preview reruns, `gridPeano` and the measurements are mine. Codex originated the native census and fixture.



*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*
