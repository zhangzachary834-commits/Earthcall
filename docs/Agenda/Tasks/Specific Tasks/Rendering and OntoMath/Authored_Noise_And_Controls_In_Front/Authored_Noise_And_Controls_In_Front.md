# Authored Noise in every shader, and controls in front of the world

*Claude Code / session `session_01XS3MrXotdYBaqrKqtcZUhm` / 2026-12-24 08:45 UTC. Commissioned by Zach: "FIX THOSE TWO RENDERER BUGS". Both were found while [dressing the Garden Room](../../Zones%20and%20Ourverse/Garden_Radiance/Garden_Radiance.md#engine-faults).*

**Status:** both fixed and tested on a software GPU (Linux, lavapipe). Not yet run on Metal. One further finding is [open](#open).

**C++:** changes stay inside the renderer channel (`src/Singularity/Screen/WebGPU/`). No new class, enum value, property or setting. The one behaviour still fixed in C++ is that 2D beings draw after 3D ones; Zach asked on 2026-09-02 for that to be [authorable](../Make_2D_3D_layering_authorable_in_the_DRAW_order_too_not/Make_2D_3D_layering_authorable_in_the_DRAW_order_too_not.md), and it still is not.

## 1. Noise aborted the app

OntoMath lowers `Noise` to a call to `cnoise3`. A shader that calls it without defining it is refused, and wgpu aborts Earthcall.

The definition used to sit in the prelude every shader builder shares. Commit `40ac9f5c3` (2026-11-06) moved it out so that plain SDFs would not carry it, and only the SDF and volume builders were taught to add it back. The SDF builder decided by walking a list of expressions, and that list left out region selectors and the environment response.

So the Screen picture was one of eight openings: Screen colour, opacity and region; mesh response, response region and environment response; SDF colour region and SDF environment response. The line-quadrature and line-transport programs, which only tests use, had lost it too.

**Fix.** The emitter remembers when it writes a call (`Emit::callsNoise`), and each builder finishes with `defineNoise`. A new builder that emits authored mathematics owes the same call. Programs that already worked keep the same text, and programs without noise still carry none.

## 2. Scenery covered the 2D controls

Solids are only queued by `drawObject`. A volume or a Screen picture makes the renderer record them on its way past. A Zone with neither reached `endFrame` with them still queued, so they were drawn over the finished controls, which still took the clicks.

**Fix.** `WebGpuRenderer::begin2D` records the queued solids first, as `drawScreenForm` already did. Their depth order among themselves is unchanged. `Renderer::begin2D` now states the rule for any backend that queues.

**What changes in the world:** in a Zone with no medium and no Screen picture, 2D controls, the main menu and the third-person nametag now stand in front of solids. In Zones that have either, nothing changes.

## Evidence

| Check | Before | After |
|---|---|---|
| `webgpu_authored_noise_test` | 8 of 9 programs undefined, then abort | passes; pixels within 1/255 of OntoMath's CPU evaluation |
| `webgpu_controls_over_solids_test` | controls over a mesh and a Field covered | passes; solids' pixels and draw count unchanged |
| Ink studio in the whole app, its glow removed | every control hidden | every control visible |
| Home in the whole app, pictures given `Noise` | aborts | draws |
| Home in the whole app, as it was | | same bytes as before the fix |
| 20 existing renderer tests | | same output, except the quadrature test below |

Of those, `sdf_wgsl_parameter_refresh_test`, `webgpu_volume_lexical_binding_test`, `webgpu_volume_shared_subexpression_test` and `webgpu_cathedral_open_hand_test` (no saves folder in that run) fail here in the same way on both engines.

<a id="open"></a>
## Open: CPU and GPU noise can disagree

`glm::perlin` multiplies by a rounded 1/7; `cnoise3` is written `x / 7.0`. Nineteen of Perlin's 289 corner gradients sit on an exact tie that this last bit decides. On a driver that divides as written, those corners flip and the noise differs from the CPU's in about 40% of lattice cells, by up to 0.87. Where it happens, the ground a Person sees is not quite the ground they stand on, and the quadrature's certified error bounds do not hold.

- **Seen** on Linux lavapipe. With noise defined again, `webgpu_line_quadrature_test` runs its noise programs and two checks fail on this.
- **Probably not on Zach's Mac.** The same test passed there 201/201 in October, noise included ([record](../../../../../plans/ray-domain-transport-rung-2/04-device-transport-and-certification.md)). Run it there to be sure.
- **Remedy tried in a scratch copy only:** writing `x * (1.0 / 7.0)` in the three noise definitions in `SdfWgsl.cpp` makes both checks pass. It could shift noise-bearing Zones on drivers that divide, so it waits for Zach's word.
