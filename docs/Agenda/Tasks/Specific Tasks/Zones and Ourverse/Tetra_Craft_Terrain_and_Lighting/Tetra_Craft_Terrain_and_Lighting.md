# Tetra-Craft terrain and lighting

Codex / GPT-6 / session `01a21bd2-89bc-7482-8ba3-59063b60bf19` / 2026-11-27T15:40:17-08:00.

Zach supplied two native-app screenshots and asked why Tetra-Craft looked like separated, nearly black triangles, explicitly excluding the blue cubes created by unrelated Laws. This continues the [EF5 Person verification entry](../../../For%20Zach/Person%20Verification%20List.md#3d-tetra-craft-zone-tetra-craft--ef5-horizon-redemption), including Zach's original commission quoted there. The geometric reconstruction and lighting estimates below are Codex's diagnosis, not claims previously established by EF5's native witness.

## Observed and computed

- Zach's screenshots show open terrain gaps and very dark surfaces; three stacked tetrahedral crowns resemble pine silhouettes. These are actual app observations, but not an automated interaction or image-parity witness.
- Read-only inspection of `~/Library/Application Support/Earthcall/zones/Tetra-Craft/zone.json` finds the same 131 EF5 Objects, including 108 terrain cells. All ten external Material payloads match the Zone's embedded Materials.
- Solving every combination of three half-space planes and retaining intersections inside all four planes reconstructs regular tetrahedra with 1.2 m edges for the sampled terrain. Applying the saved column-major transforms and comparing complete triangular faces at 0.0001 m precision finds **zero shared full faces among 108 terrain Objects (432 faces)**. This does not claim zero point/edge contacts or prove absence of intersections; it disproves the claimed face-connected terrain tiling for this snapshot.
- `scripts/author_tetra_craft.py:487` places upright and inverted tetrahedra on offset triangular-grid centroids. The terrain generation loop creates no octahedral filler cells; the surface layer is upright tetrahedra, with tips rather than a continuous level top. Equal-orientation prototypes placed at `y + H` likewise do not establish face-to-face stacking.
- Regular tetrahedra cannot tile Euclidean 3-space by themselves: their dihedral angle is approximately 70.528779 degrees. See the [researchers' explanation hosted at MIT](https://math.mit.edu/~poonen/papers/press_release.pdf). The script's phrase "Tetrahedral-Octahedral Honeycomb" does not supply the missing octahedral volume.
- `EngineRender.cpp:109` discovers authored light fields and uses their registered origins as source positions; `SdfWgsl.cpp:7460` computes each source's diffuse contribution from its incidence angle and authored radiance. The sun's ambient coefficient is 0.11; the beacon's is 0.03, in addition to the receiver Material's ambient coefficient. Light expressions existing and compiling do not establish readable illumination.
- A separate Python evaluation of the saved ASTs and the shader's ambient/diffuse equations at the four face centroids of `tetra.voxel.surface.3.3` predicts approximate ambient-only RGB byte equivalents `(4..5, 12..13, 6..7)`. Ignoring specular and assuming no shadowing, diffuse plus ambient ranges from about `(5,12,7)` on the underside to `(37,101,53)` on the sun-facing side; two other sides remain dark at about `(6,16,8)` and `(7,22,10)`. These are CPU estimates in the shader's numeric output domain, not new captured pixels or a complete diagnosis of the running binary's state.

## Why the 67 checks did not catch this

`tests/zones/tetra_craft_zone_native_test.cpp` validates hydration, individual geometry, Material resolution, source discovery, WGSL generation, simulated click events and persistence in an isolated save root. It does not test terrain coverage, shared faces, walkable surface continuity or rendered exposure. The assertion labelled "ZERO overlapping/duplicate Object positions" compares centroid distances; different centroids do not establish non-overlapping or correctly joined solids. Its "stacks cleanly" assertion checks position, not contact geometry. No native image is produced by that test.

The earlier sync/change checks established saved-data consistency and differences from the November 16 repair. Repeating "interlocking" as an established description exceeded those checks. The screenshots now supply the previously missing visual witness and demonstrate that the desired appearance remains unsatisfied.

## Remaining work and authorial boundary

- [ ] Settle the intended terrain cell complex: preserve regular tetrahedra with compatible filler polyhedra, or use nonregular space-filling tetrahedra if every cell must have four faces; do not silently choose this design tradeoff for Zach.
- [ ] After that decision, patch the existing authored save by stable identifiers, retaining the current inhabited contents, external blue-cube Laws and their Objects, Materials, Relations and authorship; rehearse in an isolated copy and retain backups before any authorized live patch.
- [ ] Verify face/contact and terrain-coverage properties appropriate to that chosen design, including newly built blocks; do not treat centroid separation as a geometric proof.
- [ ] Tune authored lighting against actual native captures from several ordinary viewing directions, while checking geometry and material identity independently.
- [ ] Recheck Mine/Build and save/reload after the geometric repair, then obtain Zach's visual and interaction acceptance through the Person list.

This pass changes documentation only. It does not modify the live data home, run the authoring generator, alter the blue cubes, rerun the 67-check suite, build the app or claim a fresh native capture.

## Commissioned archive continuation

At Zach's explicit request to continue Earthcall's Horizon-roasting tradition, Codex appended [67/67 Checks, Zero Neighbors, and Golden Hour in a Closed Drawer](../../../../../../agent%20intercom/robots%20having%20fun%20and%20messing%20around%20%28and%20Zach%29/the_firmament_reads_the_horizon_case_files.md#codex-ef5-horizon-the-missing-octahedra) to the existing Firmament case-files thread, preserving its earlier authors' bytes; the roast quotes Zach's culinary rule and links back to this diagnosis without claiming a repair. Codex / GPT-6 / session `01a21bd2-89bc-7482-8ba3-59063b60bf19` / 2026-11-27T15:43:47-08:00.
