# Authored light on meshes

Zach, 2026-12-23: "R THERE NAY OTHER LEGACY SHADeRS OR LIGHTING STUFF THAT R GIFT SHOPS PWE HAVE TO REMOVE AND REPLACE WITH AUTHORED LIGHT". Cubes, polyhedra and patches were the largest case. They were lit by a fixed white light that used only the position of one authored light. Zach approved bringing in the Suns' replacement on a separate branch.

**State:** on `claude/mesh-authored-light`. Not merged into `sync-from-earthcall-main`; that is Zach's decision after looking.

## What came in

The Suns' commits on [PR 845](https://github.com/zhangzachary834-commits/Earthcall/pull/845) after `b49161bc3` and through `ea2165c31`. Their later Gate B work was not taken.

- A mesh now receives every authored light in the Zone: its strength over space (`rho`), its colour (`chi`) and its direction (`alpha`). It uses the same compiled light as a curved surface.
- One light is handled as a set of one, on both paths.
- A Zone with no authored light still uses the old fixed lamp at (2, 5, 2). That lamp is not removed here.
- Flat 2D shapes are drawn unlit, before and after.

Changed during the merge:

- Light equations are compiled once for all meshes. Changing a light's numbers recollects its values and recompiles nothing.
- The Material's response is evaluated first, and the light's equation only where that response is not zero.
- The Suns' three-way visibility setting is a yes or no here, because nothing used the third choice. A mesh cannot yet ask what blocks a light. If visibility is requested it skips direct light rather than guess. Visibility is off in the app.

Fixed during the merge: a light whose equation uses noise ended the app when it reached a mesh. The Cathedral and the Temple of Echoes both have one. `webgpu_authored_noise_test` now covers it.

## What it looks like

Offscreen pictures from before and after, compared pixel by pixel:

| Zone | Result |
|---|---|
| Borealis Sanctuary, Chess3D, Prism Cathedral, Radiance Gallery, Sky-Island Sanctuary, Tetra-Craft | the same to within 1 level in 255 |
| Cathedral of the Living Logos | much brighter and warmer; marble near the altar and in the nave reaches full white and loses its veins |
| SynthesisStudio.LivingInstrument | darker and bluer, following its own light |
| Cavern of Light, Temple of Echoes, Sun | one block each takes the light around it |

The Cathedral's authored light passes strength 1 near the altar and in parts of the nave, and the renderer has no exposure step, so white stone clips. Its curved surfaces already received this light. Softening it means editing that light in the save, which is Zach's to decide.

## What it costs

Medians at 2560x1600, waiting for the GPU every frame, in milliseconds. These are offscreen probe timings, not live frame rates. Each range covers two runs in the order old, new, new, old.

| View | Before | After |
|---|---|---|
| Cathedral nave | 12.8 to 16.8 | 29.5 to 31.6 |
| Cathedral altar | 11.6 to 11.8 | 31.7 |
| LivingInstrument front | 16.7 | 18.0 |
| Sun near | 49.5 to 50.8 | 49.5 |
| Chess3D front | 3.7 | 3.8 |
| Prism Cathedral front | 2.8 | 2.8 to 4.1 |

Drawing only the Cathedral's meshes took 3.6 to 6.6 ms before and about 17.5 ms after at the nave, so meshes carry the increase.

**Why, and a tested way back.** `meshPipeline` blends every mesh, including solid ones. Apple's GPU therefore cannot skip a surface hidden behind another, and each hidden pixel now evaluates the light's equation. A trial with blending off gave an identical Cathedral picture at both views and was faster. In that series the nave took 33 to 43 ms with blending and 18 to 26 without, and the altar 36 to 39 with and 23 to 27 without; before the merge they took about 16 and 12 to 17. The machine was warm, so read these as proportions. A real version needs a second pipeline for draws whose colour and texture are fully opaque, keeping blending and submission order for the rest. It is not on the branch.

## Tests

Pass: `webgpu_object_test`, including equal light on a mesh and a curved surface and no recompile when a light's number changes; `sdf_wgsl_parameter_refresh_test`; `webgpu_authored_noise_test`; and the other renderer and volume tests run, except those below.

| Test | Result | Same before the merge? |
|---|---|---|
| `authorable_light_contract_test` | 44/45 | yes |
| `zone_material_corpus_test` | fails on SynthesisStudio's undefined Materials | yes |
| `webgpu_volume_support_certificates_test` | 133/136 | yes, the same failures line for line |
| `webgpu_volume_unified_quadrature_test` | 10 to 13 of 15, changing per run | yes, four alternating runs each |
| `webgpu_line_quadrature_test` | 164/197 | yes, the same failures line for line |
| `webgpu_volume_faithfulness_test` | not finished: stopped at 25 minutes with no failure so far | not compared |

## C++ that remains

No new C++ kind or Property. Still fixed in C++ and not yet authored: the lamp at (2, 5, 2) for Zones without a light, the `y`-up heightfield proof, and the mist's own soft shadow (24 steps, penumbra 16). The general replacement for the lamp is an authored default light carried as data, as `material.default` carries a default surface.

## Next

1. Zach looks at the Cathedral ([checks](../../../For%20Zach/Person%20Verification%20List.md#surfaces-without-the-blinn-phong-highlight)).
2. The opaque pipeline above, if Zach wants it.
3. The default lamp, then the mist shadow.

Claude Code / Claude Opus 5.6 / session `ddc10f9f-056c-4c86-a403-5ee7ced681c5` / 2026-12-24
