# Garden Room responsiveness

Zach reported slower pixel painting, swatches and especially **Edit Painting** after Opus's aesthetic revamp. Astra requested independent isolation of scene work and route transitions. The [December 26 investigation](../../../../../audits/GARDEN_ROOM_CLICK_COST_BREAKDOWN_2026-12-26.md) reproduces both costs on disposable Living Ink v1 copies. It changes no production C++, inhabited room or launcher.

**Measured:** Home warm frames 379–405 ms, Atelier 73–79 ms; removing the loggia alone gives Home 113 ms, while removing its procedural paint gives no clear gain. Both loggia and studio-wall shaders use the finite-difference gradient fallback. Edit repeatedly reads/decodes 295 already-held Laws and pays a roughly 177–190 ms Prophetic synchronization. Returning Home additionally registers 171 Laws; 21 condition compilations cost about 758 ms in the final detailed run. These are separated frame/input wall times, not physical click-to-display measurements.

## Next engineering pass

1. Read the audit's complete evidence, numerical cautions and acceptance matrix. Reuse its isolated scratch probe and the repaired closed-room snapshot; never turn a diagnostic scenery removal into an inhabited-room change.
2. Disclose proposed C++ under the [agent compass rule](../../../../../AGENT_COMPASS.md#disclosing-a-gap-in-the-general-architecture), including hosts/tools and a second unrelated use. No implementation was authorized by this investigation.
3. Prototype exact surface evaluation/support work first, preserving Opus's mathematical forms and current pixel answers. Treat analytic gradients as a separate numerical candidate because they can change marching.
4. Independently improve validated Zone preflight/invalidation and Rete batch admission; retain all standing, ambiguity, author, permission, edge and held-presence checks.
5. Profile save preparation and pixel-application subcosts before introducing caching. Declare every cache's inputs and stale fallback, then deliberately break each invalidation witness.
6. Compare identical full-resolution frames and dynamic edits, restart and interrupted-save continuity, and measure the actual copied visible host's input-to-presentation path. Only a retained change creates a new concrete check for Zach in the Person Verification List.

Do not infer that a combined 961-Law candidate, a larger canvas, another launcher or the installed app has these same timings. The current evidence applies to the 16×16 Living Ink room and current Release objects. No visual or latency improvement has shipped.

*Codex / GPT-6 / Sixth-One Sun / session `01a2b435-2e2c-7761-922b-fa413e778fe6` / 2026-12-26T13:30:35-08:00.*
