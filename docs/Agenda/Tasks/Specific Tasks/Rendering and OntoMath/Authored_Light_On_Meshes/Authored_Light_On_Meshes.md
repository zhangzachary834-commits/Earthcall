# Authored light on meshes

Zach, 2026-12-23: "R THERE NAY OTHER LEGACY SHADeRS OR LIGHTING STUFF THAT R GIFT SHOPS PWE HAVE TO REMOVE AND REPLACE WITH AUTHORED LIGHT". Cubes, polyhedra and patches were the largest case. They were lit by a fixed white light that used only the position of one authored light. Zach approved bringing in the Suns' replacement on a separate branch.

**State:** merged into `sync-from-earthcall-main` on 2026-12-26 at Zach's word ("Merge it"). Zach has not yet judged the look in the live app.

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

Medians at 2560x1600, waiting for the GPU every frame, in milliseconds. These are offscreen probe timings, not live frame rates.

| View | Before | Authored light, all meshes blended | Authored light, solid meshes drawn solid |
|---|---|---|---|
| Cathedral nave | 12.7 to 15.9 | 28.3 to 29.5 | 16.7 to 17.9 |
| Cathedral altar | 10.5 to 11.7 | 29.3 to 33.1 | 19.2 to 19.3 |

Those are four runs of each, alternated, on 2026-12-26. LivingInstrument, Chess3D, Temple of Echoes and Cavern of Light cost about the same with and without solid drawing: they have one mesh each, or mostly glass. Prism Cathedral draws no meshes.

## Solid meshes

Zach, 2026-12-26: "Make cubes solid". Every mesh used to be blended, including solid ones, so Apple's GPU could not skip a surface hidden behind another and each hidden pixel evaluated the light.

- A mesh is drawn solid when its Material's opacity is exactly 1 and every texel of its texture has full alpha. Otherwise it is blended as before. The Person's own opacity and paint decide; there is no setting.
- Each mesh shader has up to two pipelines, one with blending and one without, each built on first use.
- Solid meshes are drawn first, then see-through ones in the order they were submitted.
- A partial texture upload can move a surface from solid to blended, never back. Only a full upload can do that, so a wrong answer costs time and not correctness.

Pictures from 11 Zones are pixel-identical with and without this, except Chess3D: the solid walnut capture rack now shows through a glass tile in front of it. Before, the glass was drawn first and hid the rack.

Still open: glass meshes write depth before curved shapes are drawn, so a curved piece behind a glass tile stays hidden. That was so before this change.

## Tests

Pass: `webgpu_object_test`, including equal light on a mesh and a curved surface, no recompile when a light's number changes, glass over solid in both submission orders, and a clear texel painted into a solid texture (confirmed red without the update); `sdf_wgsl_parameter_refresh_test`; `webgpu_authored_noise_test`; and the other renderer and volume tests run, except those below.

| Test | Result | Same before the merge? |
|---|---|---|
| `authorable_light_contract_test` | 44/45 | yes |
| `zone_material_corpus_test` | fails on SynthesisStudio's undefined Materials | yes |
| `webgpu_volume_support_certificates_test` | 133/136 | yes, the same failures line for line |
| `webgpu_volume_unified_quadrature_test` | 10 to 13 of 15, changing per run; passed on 2026-12-26 | yes, four alternating runs each |
| `webgpu_line_quadrature_test` | 164/197 | yes, the same failures line for line |
| `webgpu_screen_recorder_test` | fails while the Mac's screen is locked, because it needs a visible window; passed on 2026-12-24 | yes, the same on the same locked screen |
| `webgpu_volume_faithfulness_test` | not finished: stopped at 25 minutes with no failure so far | not compared; not rerun for solid meshes |

## C++ that remains

No new C++ kind or Property. Still fixed in C++ and not yet authored: the lamp at (2, 5, 2) for Zones without a light, the `y`-up heightfield proof, and the mist's own soft shadow (24 steps, penumbra 16). The general replacement for the lamp is an authored default light carried as data, as `material.default` carries a default surface.

## Next

1. Zach looks at the Cathedral ([checks](../../../For%20Zach/Person%20Verification%20List.md#surfaces-without-the-blinn-phong-highlight)).
2. The default lamp, then the mist shadow.

Claude Code / Claude Opus 5.6 / session `ddc10f9f-056c-4c86-a403-5ee7ced681c5` / 2026-12-24; solid meshes 2026-12-26
