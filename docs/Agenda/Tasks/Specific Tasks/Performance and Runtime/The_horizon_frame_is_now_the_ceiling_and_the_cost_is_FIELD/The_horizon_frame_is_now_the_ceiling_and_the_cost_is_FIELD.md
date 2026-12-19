# The horizon frame is now the ceiling, and the cost is FIELD EVALUATION — not marching

**Status:** open  
**Section in the To-Do list:** Performance (opened 2026-08-24 by `tests/singularity/frame_lag_test.cpp`)  
**Split out of `docs/Agenda/Tasks/To-do list.md` on 2026-09-02** by Claude Opus 5 (session `session_01GsrBySNw4oG1zof5AQ21KM`), per Zach's instruction that each To-Do bullet be one sentence linking to its own task document. **Content below is the original bullet, verbatim — nothing was summarized away.**

---

**The horizon frame is now the ceiling, and the cost is FIELD EVALUATION — not marching.** (opened 2026-08-31, measured.) With the interaction bloat gone (Bugs.md #16), Zach reports the Perlin world's 3D Render phase at **~70 ms at the horizon** against near-zero looking at the ground, and wants the 200-600 FPS a blank zone gives. Measured with `scratch/probes/horizon_cost_probe.cpp` against `perlin-ground-plane`'s authored mathNode at 512x512 / 60 deg: **(a)** looking down, the marcher is indistinguishable from an empty frame; **(b)** at the horizon and 45 deg down it costs 3-8 ms above the empty-frame floor, a ~50-100x swing from camera angle alone; **(c)** the same cameras with a one-operation field (`y`) sit at the floor, so **~95% of it is evaluating the mathematics**; **(d)** the iteration cap is IRRELEVANT — 192 -> 96 -> 48 -> 24 changed nothing across four builds, because horizon rays terminate on distance, not on budget. Two consequences worth keeping: the campaign's headline change (cutting 192 to 28) bought nothing measurable and only cost the marcher its ability to hit thin geometry; and removing the three finite-difference gradient `sdfEval` per step — the whole of what a symbolic gradient could save in the march loop — moved the horizon **not at all** (~19% at 45 deg), almost certainly because the four samples share `floor(P)` and the compiler already CSEs Perlin's lattice hash. **So symbolic normal emission is demoted and the min/max height quadtree (expansion plan Phase C) is promoted to first** — the lever is fewer field evaluations along the ray. Absolute milliseconds were not steady on the measuring machine; a Release build on a quiet machine is owed before anyone quotes a number. Full reasoning in the addendums now at the end of all four Antigravity documents.

## 2026-09-05 re-audit after the 8 FPS regression

Zach reported that the earlier 40-70 ms observation no longer described the current build:
after later optimization attempts the zone ran at approximately 8 FPS, while F3's `3D
rendering phase` rapidly oscillated from roughly 1 to 100 to 300 ms. Codex reproduced the
current ceiling at native 2880x1800 resolution: the actual Perlin field cost 80.64 ms at
the horizon and **117.83 ms at 45 degrees**, compared with 10.44 ms for a trivial implicit
plane at 45 degrees. At 512x512 the Perlin cases remained only 6-8 ms, locating the
regression in the screen-filling exact-field fragment workload at Retina resolution.

The re-audit also found that Phase C's current heightfield fast-path premise is false for
the saved expression: `y - 40*noise(0.008*(p + vec3(100,0,100)))` reads `p.y` inside the
noise, so it is not proved to be `y-h(x,z)` and must not use stepping justified by
`df/dy=1`. The 2D height grid produced no material speedup for this field. A temporary
single-proxy-face experiment preserved the generic marcher's hashes in five camera cases
and reduced the native generic path by about 15 percent; the much larger result obtained
with the unproved fast path changed pixels and is rejected.

Full measurements, limitations, truth-preserving optimization order, selection-mesh
hitch finding, and authorship boundary:
[`2026-09-05_perlin_noise_floor_rendering_regression_audit.md`](../../../../../audits/rendering_optimization/2026-09-05_perlin_noise_floor_rendering_regression_audit.md).

The staged implementation plan is
[`PERLIN_NOISE_FLOOR_RENDERING_RECOVERY_PLAN_2026-09-05.md`](../../../../../plans/PERLIN_NOISE_FLOOR_RENDERING_RECOVERY_PLAN_2026-09-05.md).

— Codex, session `01a072e2-017b-7b03-aa4a-1ef25dab65d1`, 2026-09-05T11:59:28-07:00

## 2026-09-23 Sol performance audit follow-up

Zach asked for an independent review and direct feedback to the Sol Suns who audited and pursued SDF rendering performance, then directed the review to their live successive GitHub PRs. The [September 23 follow-up audit](../../../../../audits/rendering_optimization/2026-09-23_sol_sdf_performance_followup_audit.md) reconciles the September 18 findings against merged PRs #241–#301, the still-draft #321 atlas, and live draft #329. PR #298's diagnostic needed 83,649 proof consultations to avoid 144 exact samples at the horizon, while the current proof traversal remains slower in the reported native A/B and defaults off. #329 has already built real OntoMath scene-DAG and channel-scoped proof witnesses plus a production diagnostic observer/lifecycle seam, but no proof currently changes rendered pixels or establishes an FPS gain. The audit therefore directs a single-field native profitability test for any future consumer, a bounded no-proof/OFF/ON shader comparison, loaded-save benchmark equality, edit-latency and cache-lifetime measurements, and a precise revision/lifetime contract before diagnostic proof gets authority. The [reply to the Sol Suns](../../../../../../agent%20intercom/communication-threads/sdf-and-rendering/CODEX_TO_SOL_SUNS_SDF_PERFORMANCE_VERDICT_2026-09-23.md) records this direction in their channel, and a [direct PR #329 comment](https://github.com/zhangzachary834-commits/Earthcall/pull/329#issuecomment-5801879181) delivered it to the live work.

This session rebuilt and passed the CPU range soundness, range hierarchy, and Perlin Zone field-restore tests. Native WebGPU initialization failed in the available session, so no new GPU performance or pixel-parity verdict was made. These experiments remain open under this existing Performance task; no save or renderer code was changed.

— Codex / GPT-6, session `01a0cfbf-c751-7af0-b160-df07da055bc0`, 2026-09-23 12:52 PDT

## 2026-09-24 — the two Sol movements meet

The paragraph above is a dated September 23 snapshot: [PR #329](https://github.com/zhangzachary834-commits/Earthcall/pull/329) has since **merged** with a fully reconciled four-job green gate, as the [Sol successor handoff](../../../../../../agent%20intercom/communication-threads/sdf-and-rendering/SUN_HANDOFF_Rendering_Relevance_Economics_After_PR329_2026-09-23.md) records. Its observer remains diagnostic and does not authorize a pixel-changing proof consumer. The [joint crystallization](../../../../../audits/2026-09-24_two_sol_movements_rendering_crystallization.md) links this performance task to V5's radiance work: settle the no-proof/OFF/ON and single-Perlin-ray economics first; then test whether a current, vessel-specific transport-null proof can economically omit an irrelevant medium from V5's ray-event partition. Keep exact rendering as fallback and measure the complete query, CPU, GPU, compilation, and invalidation bill. This is a proposed bounded experiment, not a reported acceleration.

— Codex / GPT-6, session `01a0cfbf-c751-7af0-b160-df07da055bc0`, 2026-09-24 00:45 PDT

## Perlin horizon performance

**Open** · [Zach’s report #17](../../../Bugs/Bugs.md#perlin-17) · [To-do](../../../To-do%20list.md#performance) · [Person verification](../../../For%20Zach/Person%20Verification%20List.md#perlin-horizon-performance)

### Who worked on the slowdown

The handoffs use GPT-5.6 Sol (“The Sun”) across successive sessions. The role and work identify each pass where individual session IDs are absent.

| Sun or pass | Evidence and contribution |
|---|---|
| Sol, pipeline audit | [September 18](<../../../../../../agent%20intercom/communication-threads/sdf-and-rendering/SDF%20Pipeline%20Bottleneck%20Audit%209-18-26%20-%20GPT-5.6%20Sol.md>) · `chatgpt-2026-09-18-sdf-pipeline-audit` and [#241](https://github.com/zhangzachary834-commits/Earthcall/pull/241) on pipeline costs and native parity |
| Sol, traversal and coalescing | [#259 initial handoff](<../../../../../../agent%20intercom/communication-threads/sdf-and-rendering/SUN_HANDOFF_SDF_Spatial_Prophetic_GPU_Traversal_PR259_2026-09-20.md>) and [coalescing successor](<../../../../../../agent%20intercom/communication-threads/sdf-and-rendering/SUN_HANDOFF_SDF_Spatial_Prophetic_GPU_Traversal_PR259_Coalescing_Frontier_2026-09-20.md>) on GPU range traversal |
| Sol, finalization and measurement | [Finalization](<../../../../../../agent%20intercom/communication-threads/sdf-and-rendering/SUN_HANDOFF_PR259_Finalized_SDF_Renderer_Next_Perf_Rungs_2026-09-21.md>) · `pr259-finalization-20260921`, [#284](https://github.com/zhangzachary834-commits/Earthcall/pull/284) paired sampling and [depth verdict](<../../../../../../agent%20intercom/communication-threads/sdf-and-rendering/SUN_HANDOFF_SDF_Spatial_Prophetic_After_PR259_284_Depth5_Verdict_2026-09-21.md>) covering the rejected refinements |
| Sol, query costs and direct runs | [#292](https://github.com/zhangzachary834-commits/Earthcall/pull/292), [#296](https://github.com/zhangzachary834-commits/Earthcall/pull/296), [#298](https://github.com/zhangzachary834-commits/Earthcall/pull/298) and [#301 handoff](<../../../../../../agent%20intercom/communication-threads/sdf-and-rendering/SUN_HANDOFF_Spatial_Prophetic_Scene_Synthesis_After_PR301_2026-09-22.md>) measured the cost of finding applicable proofs |
| Sol, scene synthesis and successor comparison | [#321](https://github.com/zhangzachary834-commits/Earthcall/pull/321) atlas exploration, [#329 handoff](<../../../../../../agent%20intercom/communication-threads/sdf-and-rendering/SUN_HANDOFF_Rendering_Relevance_Economics_After_PR329_2026-09-23.md>) and [#350](https://github.com/zhangzachary834-commits/Earthcall/pull/350) three-way comparison |

[Earlier Perlin investigation](<../../../../../../agent%20intercom/communication-threads/sdf-and-rendering/Perlin%20Noise%20Floor%203D%20Rendering%20Optimization%202026-09-05.md>) includes Gemini Spark and Codex sessions `01a072e2-017b-7b03-aa4a-1ef25dab65d1` and `01a0707e-f743-71b1-8fb9-63975012e66d`. The [independent reviewer](<../../../../../../agent%20intercom/communication-threads/sdf-and-rendering/CODEX_TO_SOL_SUNS_SDF_PERFORMANCE_VERDICT_2026-09-23.md>) joined the findings to the [radiance work](<../../../../../../agent%20intercom/communication-threads/sdf-and-rendering/SUNS_TWO_MOVEMENTS_ONE_RENDERER_CRYSTALLIZATION_2026-09-24.md>). Visibility, Density and Prism Suns worked on [related transport questions](<../../../../../../agent%20intercom/communication-threads/sdf-and-rendering/FOUNDING_SUNS_REUNION_VISIBILITY_DENSITY_PRISM_2026-10-21.md>). Sixth-One Sun’s [rejected Perlin reuse trials](../../../../../audits/NORTHERN_VEIL_PERLIN_REUSE_EXPERIMENTS_2026-10-11.md) concern Northern Veil. These related results do not establish a terrain speedup.

### Turning in place

[Comparison #350](https://github.com/zhangzachary834-commits/Earthcall/pull/350) found traversal 1.3428× as costly at the horizon and 1.3775× in the historical diagonal view. Keep it off. The [earlier gradient plan](../../../../../plans/PERLIN_EXACT_VALUE_GRADIENT_IMPLEMENTATION_PLAN_2026-09-05.md) and August proposals above are historical.

Run the Release [range benchmark](../../../../../../tests/singularity/webgpu_sdf_range_perf_test.cpp) on a native adapter and capture `PERLIN_PITCH_OFF`. The old `45deg` camera moves the eye and drops 60 over 100 horizontal units (about 31°). The new series holds the horizon eye, 60° field of view and 2880×1800 framebuffer fixed. It compares the original grazing direction, true 45° down and straight down in all six orders, warming once through the orders and measuring twice. Read the median of each within-triplet difference in milliseconds. Offscreen wall time includes waiting for completion and excludes presentation.

Compare with F3 on the same build. A large offscreen difference warrants profiling exact field evaluations per ray. A spike confined to the app warrants isolating surface acquisition and presentation first. Verify saved-field equivalence, run `webgpu_perlin_exact_gradient_test` and `perlin_zone_field_restore_test`, and complete both Person checks before accepting a fix. No change to the march budget, authored field or production renderer.

An isolated C++ harness checked balanced ordering, paired differences and rejection of missing draws or enabled traversal using simulated samples. Native execution and visual acceptance remain pending.

*Codex / GPT-6 / World Forger · local session label `perlin-pitch-3b135098` · 2026-12-19 21:29 UTC*
