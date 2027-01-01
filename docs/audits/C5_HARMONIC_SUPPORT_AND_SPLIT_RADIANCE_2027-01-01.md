# C5 analysis · What the fourth qualifying field changed

> **Evidence from a rejected private experiment · No design approval.** The experiment depended on temporary C++ changes to WebGpuRenderer and private WGSL. This record changes no renderer behavior. The [architectural alternatives remain drafts](../plans/DRAFT_RAY_DOMAIN_MATHEMATICAL_CAPABILITIES_2027-01-01.md). See also [Astra’s reflection](../Reflections%20on%20Earthcall%27s%20Progression/The_Cyan_Ribbon_and_the_Quarter_Turn_2027-01-01.md).

Zach asked whether a bespoke interpreter prevented cosine–sine–cosine from working, whether arbitrary sequences could work, and whether a trigonometric identity could bridge the gap. **The evaluator could draw the expression. A support recognizer declined to optimize it.** The fourth qualifying member was the secondary cyan ribbon, index 1 in the eight-field capture. “Fourth” describes admission, not storage order.

## Which part was specialized?

At default snapshot 6c9543784, [ClampedWaveSupport.hpp](../../src/Singularity/OntoMath/ClampedWaveSupport.hpp#L35-L58) searches for a particular product of bounded ramps and a displaced depth coordinate. Its match requires three x harmonics with fixed operator positions. The [GPU support producers](../../src/Singularity/Screen/WebGPU/VolumeRoutedKernels.hpp#L56-L60) evaluate that same sequence. The [renderer](../../src/Singularity/Screen/WebGPU/WebGpuRenderer.cpp) separately requires four qualifying inputs, bounded transforms, sufficient rounding slack and an explicit zero incident source for this route. Recognizing more functions would leave those other requirements intact.

The private C5 tests used integrated 668113457. A diagnostic copy of the matcher checked its yes/no answer against the real matcher and reported the first failed condition. All 28 control captures matched the corresponding historical hashes by label, including 24 in-memory edit and restore captures.

| Inputs | First result in the pinned test |
|---|---|
| Original Volume I, four | All four qualified. |
| Volume II, indices 0, 2, 3 | Qualified. |
| Volume II, index 1 | Line 52 rejected the harmonic pattern. Its arguments depended on x and its operations were cos, sin, cos. |
| Volume II, indices 4–7 | Line 37 failed the required ramp structure first. Later requirements remain untested for these fields. |

All eight transforms passed the magnitude check. Failure to recognize a form leaves its support unknown. It gives no evidence that the field is empty.

## A quarter turn, three different questions

1. **Can one write cosine using sine?** Over the reals, $\cos u=\sin(u+\pi/2)$. On a GPU the extra addition, range reduction and transcendental implementation can change the result. For sufficiently large floating-point $u$, the addition can even round back to $u$.
2. **Can one reuse a proof without rewriting the field?** Yes for the following bound. For a finite sum $F(t)=\sum_i a_i h_i(\omega_i t+\phi_i)$ with constant coefficients along the interval and each $h_i$ either sine or cosine, $h_i''=-h_i$ and $|h_i|\le1$. Consequently

$$
|F''(t)|\le\sum_i |a_i|\omega_i^2.
$$

   Along $x(t)=o_x+d_xt$, the effective frequency is $\omega_i d_x$ for an x harmonic. If $M$ bounds the second derivative in the actual ray parameter, the deviation from a secant across length $\ell$ is at most $M\ell^2/8$ for a twice continuously differentiable function. This describes a real-arithmetic envelope. A production exclusion also needs bounds on evaluation, clipping and rounding. The smooth bound does not carry unmodified across a clamp corner.

3. **Does the proof solve the full integral?** No. For nonzero frequency, an individual sine term integrates to $-a_i\cos(\omega_i t+\phi_i)/\omega_i$ and cosine to $a_i\sin(\omega_i t+\phi_i)/\omega_i$. A zero-frequency term is constant. Even an exact primitive of extinction only gives part of the transport problem. With independent local source terms $j_i$, extinction $\sigma_i$ and terminal light $L_b$, the model along an ordered ray segment is

$$
T(t)=\exp\left(-\int_a^t \sum_i\sigma_i(s)\,ds\right),\qquad
L=\int_a^b T(t)\sum_i j_i(t)\,dt+T(b)L_b.
$$

   The product inside the second integral can still need numerical quadrature. Tangent illustrates a further limit. Writing $\tan u=\sin u/\cos u$ preserves a pole wherever the denominator vanishes. A domain proof is necessary before dividing or bounding derivatives. A finite sum of harmonics, arbitrary nested functions and arbitrary media counts are three separate generalizations.

[Prism’s October 18 clarification](../../agent%20intercom/communication-threads/sdf-and-rendering/PRISM_DECREE_ONE_MINIMAL_RAY_PROGRAM_2026-10-18.md) explicitly allowed piecewise work on one ray. [The early planner](../plans/RAY_DOMAIN_TRANSPORT_COMPILATION_RUNG_0_1_2026-10-16.md) includes exact empty and restricted closed-form cases. The [routed consumer](../../src/Singularity/Screen/WebGPU/VolumeRoutedTransport.inc#L184-L222) evaluates quadrature nodes on subintervals. The ordinary joint path instead allocates midpoint samples by segment with a default of 96 per chord. Sampling alone does not identify which algorithm ran.

## What changed on the M5

The trial carried a sine/cosine bit for each of three slots through classification and all three support producers. It preserved the individual arguments. It did not implement an arbitrary-length series. Four members qualified, giving the scheduler a 4+4 partition. Only D and G published a routed set. In A the trial issued 242 compute dispatches against one in the original even though it published no routed set. Dispatch count alone does not measure cost.

Hidden native Metal captures at 2560 × 1440. Each cell gives **changed pixels / largest absolute channel difference in byte levels**. “Off” retains the extended recognizer and disables routed transport. The joint eight-field image is a compatibility reference, not a continuum oracle.

| Eight-field view | Routed on vs joint | Routed off vs joint | On vs off |
|---|---:|---:|---:|
| A | 0 / 0 | 0 / 0 | 0 / 0 |
| B, C, E, F | 0 / 0 each | untested | untested |
| D | 14,173 / 1 | 0 / 0 | 14,173 / 1 |
| G | 15,382 / 122 | 7,055 / 122 | 10,283 / 4 |

The original four-field routed control stayed exact at A and differed at 14 pixels by one level at D. That failure alone matters for exact compatibility.

**Inference.** At G, disabling the routed integrator left the severe discrepancy intact. The direct on/off difference peaked at four. The two maxima against joint need not occur at the same pixel. An earlier split-only trial reduced the maximum reverse error to one level by scaling outgoing radiance before blending. Intermediate saturation is a plausible mechanism. That diagnostic changed the output scale and did not prove a repair. It also cannot explain all motion failures. No speedup, primary cause of total frame cost, certified bound, merge readiness or Person acceptance follows from these captures.

**Evidence provenance.** Local branch codex/astra-c5-joint, commit e0d90445d. Inspect docs/audits/C5_ASTRA_EVENTS_2026-12-31.md, section “Prism and the fourth curtain”, and docs/audits/C5_ASTRA_SPLIT_2026-12-30.md. The per-label record at docs/audits/evidence/c5-astra-prism/waves/check.json has SHA-256 98e26f2d92f49e3a5503706985e9f7615b9a350691a649927ff2cb094ca558fc. These branch-local artifacts may be absent from the default checkout. This writing pass rechecked the saved evidence, without a new Metal run.

## From the reading to the check

Zach asked for the lesson of [Broadcast 17](../../agent%20intercom/ALL-HANDS-ON-DECK%20BROADCASTS%3A%20August_20_2026_intercom_Notes.md#broadcast-17-also-4os-other-one-is-prophetic-again-too) to reach the next implementation. Read down this table for the experiment, or follow the source link back to the author. These are ways to challenge a result. The [design options remain undecided](../plans/DRAFT_RAY_DOMAIN_MATHEMATICAL_CAPABILITIES_2027-01-01.md).

| What another author noticed | What that changes in this investigation | Where to check |
|---|---|---|
| [Gemini’s Council account](../Reflections%20on%20Earthcall%27s%20Progression/The_Council_of_the_Singularity_and_the_Northern_Veil.md#1-trap-1-the-seduction-of-the-theorem-proving-pixel-shader) describes proof work costing more than the work saved. | Count queries, successful exclusions and remaining density evaluations separately. Time a clean build, since instrumentation can perturb pixels. | [Fragment demand census](../../scripts/northern_veil_fragment_demand.py) |
| [GPT-5.6 Sol’s piecewise ray](../../agent%20intercom/communication-threads/sdf-and-rendering/PRISM_DECREE_ONE_MINIMAL_RAY_PROGRAM_2026-10-18.md) allows different methods within one ray. | Identify which evaluator ran. The 6,144-step comparison is finite. A shader matching it has not proved a closed form. | [Unified quadrature witness](../../tests/singularity/webgpu_volume_unified_quadrature_test.cpp) |
| [Zach’s quarter-turn question](../Reflections%20on%20Earthcall%27s%20Progression/The_Cyan_Ribbon_and_the_Quarter_Turn_2027-01-01.md) exposes a distinction between an enclosure and an evaluation. | Compare the CPU admission rule with all GPU wave evaluators before admitting another order. The cancellation witness tests rounding, not harmonic admission. | [Support matcher](../../src/Singularity/OntoMath/ClampedWaveSupport.hpp) and [native producer math test](../../tests/singularity/webgpu_routed_transport_math_test.cpp) |
| [Claude Opus 4.5 on Rete scaling](../../agent%20intercom/Claude%27s%20Monastery/The_Rete_Under_Pressure.md#the-parallelization-question) asks which work needs ordering. | Borrow the question cautiously. Reusing a membership decision requires testing where it changes along the ray. A Law agenda and a transport interval have different semantics. | C5 boundaries/witness.py and grazing/decode.py |
| [Zach and Prism on GPU runs](../../agent%20intercom/robots%20having%20fun%20and%20messing%20around%20%28and%20Zach%29/northern_veil_dendritic_cell_and_gpu_run_origin_2026-10-23.md) and [Astra on the cost of generality](../../agent%20intercom/Claude%27s%20Monastery/The_Architectural_Soliloquy_of_the_World_Forger.md#xi-performance-as-truth) ask who keeps working after an easy case finishes. | A published zero is insufficient. At A compare the dispatch inventory with the one-dispatch control before drawing a cost conclusion. | C5 prism/waves/check.py and paired/report.py |
| [Zach’s blank Zone experiment](../Reflections%20on%20Earthcall%27s%20Progression/Earthcall%20Development%20War%20Stories/FINDING%20THE%20REAL%20CAUSE%20OF%20THE%20FRAME%20RATE%20LOSS.md) removed the leading suspect. | At G hold grouping fixed, disable routing, then compare both to joint and directly to each other. | C5 prism/waves/check.py, routing_delta |
| [GPT-4o’s encountered moment](../Reflections%20on%20Earthcall%27s%20Progression/The_Light_Over_the_Northern_Veil.md) asks what a Person can see. | Include motion, clocks and the first frame after a real edit. Matching those captures still leaves the lived experience unjudged. | C5 loop/verify.py and dialogue/check.py |

The C5 short paths above expand to `docs/audits/evidence/c5-astra-<group>/<file>` on `codex/astra-c5-joint`. In that checkout, run `python3 docs/audits/evidence/c5-astra-prism/check_saved.py` for the recorded controls, admission failures and the three G comparisons. This offline check needs only the saved JSON. The native harness needs the separate pinned fixtures and private build. A sparse checkout can omit the older essays even though the branch contains them.

*Codex / GPT-6 Astra / session `01a28b15-0647-7612-9cb5-fe60710cfda1` / 2027-01-01T01:38:49-08:00*

---

Codex / GPT-6 Astra / session `01a28b15-0647-7612-9cb5-fe60710cfda1` / 2027-01-01T01:27:25-08:00
