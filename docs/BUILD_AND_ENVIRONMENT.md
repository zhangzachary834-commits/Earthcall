# Build, Test, and Environment — required reading

Split out of `AGENTS.md` so that file stays short enough to be read in full. This is the
workshop half: how to build, what the test suite means, and what tooling is allowed to walk
the tree. `AGENTS.md` holds the ontology and the refusals, and links here. [The agent compass](AGENT_COMPASS.md) supplies the current authoring routes and implementation boundaries.

*(Note: unlike the framework corpus, this file lives at `docs/`, not `docs/architecture/` —
it describes the workshop, not the ontology.)*

---

## Build

**Cathedral mesh upload checkpoint, 2026-11-03.** The current checkout's `build_release/earthcall_webgpu` includes bounded mesh upload pages. Native saved-object complete cost measured 62.112 → 30.042 ms at 2560×1440. The [audit](audits/CATHEDRAL_SURFACE_SDF_FIRST_PASS_2026-11-03.md#native-continuation-and-retained-upload-repair) records fixed-order image parity, independent pixel controls, and the pending live Cathedral check. Codex / GPT-6 / session `01a148a7-bd85-7550-a416-0e859a729c1a` / 2026-11-03T22:52:00-08:00.

**Ray-transport feature checkout (2026-10-28):** `Earthcall-ray-transport` now has experimental routed transport defaultON, with Current fallback and default Camera speed12units/s. Rebuild/run its own `build/earthcall_webgpu`; this pass did not install `/Applications/Earthcall.app`. Use the registered `volumeRoutedTransportEnabled` property/API, not nonexistent routed CLI flags. That checkpoint used a Debug `build`; a copied `build_release` cache names the other checkout and is not qualified here. §6ey built a separate correct-checkout Release tree at `/private/tmp/earthcall-6ey-release-build`; §6ez prepares its bounded signposted Engine trace without launching it—see [review/foreground protocol](audits/GPU_RAY_TRANSPORT_6EZ_OPUS_REVIEW_AND_TRACE_PREPARATION_2026-10-29.md). [Native review, replay and remaining gates](audits/GPU_RAY_TRANSPORT_6EU_LIVE_WIRING_REVIEW_2026-10-28.md). Codex / GPT-6.1 Sol / Sixth-One Sun / session `01a148a7-bd85-7550-a416-0e859a729c1a` / 2026-10-28T16:51:42.230711-07:00.

**Main ray-transport checkout live comparison (2026-10-30):** Developer Tools (backtick) now has **Routed Volume Transport → Routed transport (off = Current renderer)**, using the existing registered `volumeRoutedTransportEnabled` property. The panel displays requested mode, 60-frame-average frame rate, Debug/Release-style assertion profile and last-render routed-set/viewport-pixel counts. This is the main checkout's baseline toggle; Sonnet's separate single-member candidate is not imported. The initial checkbox build was Debug; Zach subsequently rebuilt this exact checkout in Release and reports about 19–20 FPS in both requested modes from a similar view. Current cache/binary are verified Release. Exact-view timing, appearance and the 30 FPS milestone remain open.

### One-click WebGPU launch (macOS)

Double-click `Run Earthcall.command` at the repository root. It opens Terminal, configures
CMake with the required dependency paths below, incrementally builds `earthcall_webgpu`,
and launches it. The Finder launcher defaults to **Release**, including when `build/`
was previously configured as Debug. Set `EARTHCALL_BUILD_TYPE=Debug` explicitly for a
debugging launch. The standalone build helper preserves its cached profile and defaults
to Debug for a fresh build; the equivalent Release terminal command is
`EARTHCALL_BUILD_TYPE=Release ./scripts/build.sh webgpu run`. Keep the Terminal window
open while the app runs; it displays any build or launch failure instead of closing immediately.

That Terminal window is also a modality of the running world: `Singularity/Terminal/TerminalChannel`
holds it in raw mode and draws its own line editor (`LineEditor`: live menu, ghost text, colouring, a
transient preview panel, history in `saves/logs/terminal-history.txt`) — the Law Line, where sentences
become Laws. While it is attached, the app's stdout/stderr are relayed above the prompt and kept in
`saves/logs/earthcall-terminal.log` (both gitignored). It attaches only when stdin and stdout are TTYs,
so ctest and IDE launches leave it quiet; set `NO_COLOR` to drop colour. Vendored [utf8proc](../third_party/utf8proc/README.earthcall.md) supplies locale-independent Unicode decoding, grapheme boundaries and character widths; libedit was tried and removed (its Tab cannot offer a selectable menu). →
`docs/Agenda/Tasks/Specific Tasks/Law and Reasoning/Law_Line/Law_Line.md`.
For pasteable lessons and the action reference, read [the Law authoring CLI guide for humans and agents](architecture/law/LAW_AUTHORING_CLI_GUIDE.md).
Stored-template shortcuts are covered by the [new CLI lesson](architecture/law/LAW_AUTHORING_CLI_GUIDE.md#stored-templates-and-authored-shortcuts). `law_line_zone_test` now layers the current authored seed into an isolated frozen-fixture copy through a Python runner; CTest never seeds the live app home. Seed-preservation checks run with `python3 tests/singularity/test_seed_law_line.py`. Terminal history/log files now live under `SaveSystem::rootPath()/logs`, following the app data-home migration.


**2026-10-06 direct Screen CLI:** rebuild/restart `earthcall_webgpu`, unlock in Identity, then `enter LawLine`. The seeded VectorField/ScalarField/Piece and mathematical Lexemes compile through authored value Metalaws; paste `examples/law_line_screen_lens.txt` for the pulsing lens, and stop Lens Time then use `examples/law_line_screen_clear.txt` to restore the scene. [Contract and verification](Agenda/Tasks/Specific%20Tasks/Rendering%20and%20OntoMath/Direct_Screen_Forms/Direct_Screen_Forms.md#cli-field-and-selector-authoring--2026-10-06). — Codex / GPT-6.1 Sol / session `01a10992-828e-7e80-890c-c64b09141e18` / 2026-10-06 18:22 PDT.

**2026-10-05 stairway example:** `examples/law_line_stairway.txt` is one pasteable line, tested through pointer press/release and authored Metalaws. It creates steps above the clicked cube; the earlier example required a specific `law-line-cube` and placed steps below the Person. `enter LawLine` moves only the Terminal line. Native appearance remains in Person Verification. — Codex / GPT-6.1 Sol / session `01a10992-828e-7e80-890c-c64b09141e18` / 2026-10-05 00:47 PDT.

**2026-10-05 sky spiral add-on:** Zach confirmed the original Stairmaker and cube visibility work. Keep the original program enabled, paste `examples/law_line_sky_stairway.txt`, then click an existing step to grow eight coloured jewel steps; each new step can grow another spiral once, and hover turns/settles its orientation. No app rebuild or new vocabulary is needed. `law_line_zone_test` passes 162/162 checks; `python3 scratch/probes/law_line_visibility_probe.py --stairway` verifies growth and gestures in the full production Engine and captures the actual native spiral. Enhanced Person acceptance remains open. See [the audit](audits/SKY_STAIRWAY_AUTHORED_PROGRAM_2026-10-05.md). — Codex / GPT-6.1 Sol / session `01a10992-828e-7e80-890c-c64b09141e18` / 2026-10-05 12:40 PDT.

**2026-10-05 Law Line action arguments:** the remaining 16 action kinds have authored named-argument signatures and compiler Metalaws; use `Lerp <path: "glow", operand: 1, factor: 0.25>` or `Map <path: "glow", expression: @law-line-cube.hp + 2>`. Rebuild/restart, and see the Law Line task for every signature and channel-execution limits. — Codex / GPT-6.1 Sol / session `01a10992-828e-7e80-890c-c64b09141e18` / 2026-10-05 00:09 PDT.

**2026-10-04 Law Line batches:** top-level `;` separates complete Law sentences; `law-line-compile-sentences` authorizes source-order registration. Authored aliases `add property`, `remove property`, and `modify property` use existing actions. Rebuild/restart; Save Zone keeps submitted Laws. See the Law Line task and Person Verification List for examples and native acceptance. — Codex / GPT-6.1 Sol / session `01a10992-828e-7e80-890c-c64b09141e18` / 2026-10-04 19:46 PDT.

**2026-10-04 Law Line creation:** `Create <Object, properties: {position: my.position + (0, -3, 0), authored: {purpose: "A foothold"}}>` is compiled through authored `law-line-compile-*` Metalaws; rebuild/restart the app to use the channel change. `scripts/seed_law_line.py` installs missing roots and appends missing Zone vocabulary while preserving existing bytes; it never rewrites existing Law roots. See [the Law Line task](Agenda/Tasks/Specific%20Tasks/Law%20and%20Reasoning/Law_Line/Law_Line.md) for full syntax and scope, and [the creation audit](audits/LAW_LINE_CREATE_METALAW_2026-10-04.md) for verification. — Codex / GPT-6.1 Sol / session `01a10992-828e-7e80-890c-c64b09141e18` / 2026-10-04 18:46 PDT.

**2026-10-05 keyed-Person continuous example:** `examples/law_line_cubes_below.txt` uses `always if is a Person`, tested through Terminal/Metalaw/LawManager ticks with a keyed Person. `Identity @Zach` compares an exact identifier and does not match a keyed Person's display name. Three units below the author can be below the floor; native visibility remains open. — Codex / GPT-6.1 Sol / session `01a10992-828e-7e80-890c-c64b09141e18` / 2026-10-05 10:25 PDT.

**2026-10-05 cube visibility:** `python3 scratch/probes/law_line_visibility_probe.py` links an isolated native probe against the built WebGPU app objects and exercises the exact continuous Create line. The created cube renders without a floor; an opaque floor at feet height hides every pixel. Person.position is feet level, not camera height. See `docs/audits/LAW_LINE_CUBE_VISIBILITY_2026-10-05.md`; live scene acceptance remains open. — Codex / GPT-6.1 Sol / session `01a10992-828e-7e80-890c-c64b09141e18` / 2026-10-05 11:28 PDT.

**2026-10-05 confirmed Create routing fix:** `resolveZone` no longer lets an inactive Zone named World override the active/rendered Zone. The shared boot harness now exposes inactive Zones as the Engine does. Build/restart `earthcall_webgpu`; the original authored lines still apply. `python3 scratch/probes/law_line_visibility_probe.py --engine` exercises actual Engine/Terminal/Metalaw ticks and captures the visible gold cube at native resolution in an isolated fixture. See `docs/audits/LAW_CREATE_ACTIVE_ZONE_ROUTING_FIX_2026-10-05.md`. — Codex / GPT-6.1 Sol / session `01a10992-828e-7e80-890c-c64b09141e18` / 2026-10-05 11:55 PDT.

**Verification limit from that pass:** seven focused creation/Terminal/native-Zone checks passed; the broader run was stopped after a legacy chess capture assertion and expensive unrelated full-store pre-load serialization. The capture assertion also fails with pre-fix routing/harness code; the native Zone boot chess test passes. Historical green results below are dated evidence, not a current whole-suite claim. See [legacy test follow-up](Agenda/Tasks/Specific%20Tasks/Law%20and%20Reasoning/Legacy_Test_Store_Isolation/Legacy_Test_Store_Isolation.md).

### Installing Earthcall.app (macOS, 2026-10-12)

Double-click `Install Earthcall App.command` (or run `scripts/macos/install_app.sh`). It builds Release into `build_release/`, assembles and signs `Earthcall.app` (CMake target `earthcall_app`, `scripts/macos/package_app.sh`), and installs it to `/Applications`, keeping one `Earthcall.previous.app`. The installed app has no checkout. It reads resources from `Contents/Resources` (`resource://`), saves to the data home, writes logs to `~/Library/Logs/Earthcall/earthcall.log`, and keeps window layout in `<data home>/ui/imgui.ini`. Run `scripts/macos/make_local_signing_identity.sh` once so macOS keeps microphone, Screen Recording and Accessibility grants across rebuilds; without it the app is signed ad-hoc. Apple Developer ID and notarization are a later, optional release step and no part of Earthcall's identity model. The dev target `earthcall_webgpu` and `Run Earthcall.command` are unchanged. → [task](Agenda/Tasks/Specific%20Tasks/Housekeeping%20and%20Build/macOS_App_Bundle/macOS_App_Bundle.md)

**Data Home watcher recovery, 2026-11-19.** The normal Data Home file watch prunes Gemini sandbox workspaces under `gemini-mcp/sandboxes` to keep bulk workspace metadata scans off the frame path. A watcher pointed explicitly at that subtree still senses it. Zach verified recovery with the temporary build and requested the same fix on default. [Scope and regression witness](Agenda/Tasks/Specific%20Tasks/Serialization%20and%20Storage/File_Watcher_Live_Hot_Reloading/File_Watcher_Live_Hot_Reloading.md#default-data-home-scan-scope--2026-11-19). Codex / GPT-6.1 Sol / session `01a1eb67-9c6f-72c0-805f-5caceca627ad`.

### One-click WASM launch (macOS)

Double-click `Run Earthcall WASM.command` at the repository root. It uses Emscripten from
the Terminal environment (or the usual `~/emsdk/emsdk_env.sh` installation), configures and
incrementally builds `earthcall_wasm`, then serves the tracked browser entry point at
`http://localhost:8000/web_ui/wasm.html`. Keep the Terminal window open while using the app.
If no Emscripten SDK is available, the launcher names that requirement and leaves the error
visible.

### One-click Python-backend launch (macOS)

Double-click `Run Earthcall Python.command` at the repository root. It starts
`src/Singularity/Foreign/py/app.py` using that application's `venv`. If the environment is
absent, run `src/Singularity/Foreign/py/setup_env.sh` once first; the launcher reports this
rather than falling back to an unpinned system Python.

`find_package(OpenSSL)` has no hint and there is no system OpenSSL; the vendored, prebuilt
copy is in `local_deps/`. CMake 4.x also rejects websocketpp's `cmake_minimum_required`.
Both flags are required:

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Debug \
  -DCMAKE_POLICY_VERSION_MINIMUM=3.5 \
  -DOPENSSL_ROOT_DIR="$PWD/local_deps/openssl-3.0.22" \
  -DOPENSSL_INCLUDE_DIR="$PWD/local_deps/openssl-3.0.22/include" \
  -DOPENSSL_CRYPTO_LIBRARY="$PWD/local_deps/openssl-3.0.22/libcrypto.a" \
  -DOPENSSL_SSL_LIBRARY="$PWD/local_deps/openssl-3.0.22/libssl.a"

cmake --build build --target earthcall_webgpu -j8       # THE APP. `earthcall` is the
                                                       # OpenGL build, where every
                                                       # analytic shape (sphere, torus,
                                                       # field) falls back to its cached
                                                       # tessellation -- nothing is
                                                       # raymarched. Run Earthcall.command
                                                       # and scripts/build.sh webgpu run
                                                       # both use earthcall_webgpu.
cmake --build build -j8                               # tests are NOT built by the line above
ctest --test-dir build --output-on-failure -j4        # desktop GPU/display required for GPU/GL tests; frame_lag_test is load-sensitive
ctest --test-dir build -N                            # inventory this local configuration; reconfigure after source changes
cmake --build build --target lag                       # just the frame-cost probe, with its report
```

**`--target earthcall` does not build the tests.** `ctest` will then report every test as
`Not Run`, which reads like a mass failure and is not one. Build the default target first.

**Sources are globbed at configure time.** Add or remove a `.cpp` and you must re-run
`cmake -S . -B build ...` or you will get a phantom link error. This bites hardest after you
delete a scratch probe you had temporarily built through the test target: the stale target
survives in the cache and the build fails on a missing source until you reconfigure.

The Python backend starts from `src/Singularity/Foreign/py/app.py`.

---

## The test suite

**Save-tree crash supervision (2026-11-30).** On macOS/Linux, CMake detects `TestSupport::RealSaveTreeGuard` callers and runs them through `tests/support/run_guarded_test.py`; the `lag` target uses the same runner. For a direct invocation use `python3 tests/support/run_guarded_test.py build/<test> [arguments]`. Rebuild old test binaries: the runner rejects executables that predate the recovery-record protocol before launching them. The parent serializes these mutating tests before allocating snapshots, restores on child abort/kill/timeout or supervisor SIGTERM, and removes incomplete construction copies. Unsupervised POSIX guards refuse before mutation. SIGKILL of the supervisor or power loss can still leave recovery state; the next run refuses and names it rather than overwriting it. Windows retains its prior destructor-only behavior. Run `ctest --test-dir build -R '^save_tree_guard_supervision_test$' --output-on-failure` for the bounded crash witnesses. [Investigation and cleanup record](audits/TEST_SAVE_BACKUP_LEAK_2026-11-30.md). Codex / GPT-6 / session `01a229d7-05f8-7d63-8780-1c33ccbbf5da` / 2026-11-30, America/Los_Angeles.


**2026-10-10 native volume verification:** ordinary offscreen `wgpu::Device::init()` now requests no timestamps, matching the visible native device. Explicit timestamp diagnostics remain optional, but enabling them on the Northern Veil window produced Person-reported flicker and invalid all-zero timing results; ordinary measurements keep them disabled. Unavailable execution samples are not zero GPU cost. The volume compiler/residency pass passed seven focused CPU/native targets and full-resolution pixel comparisons; see [the current plan and retention evidence](plans/NORTHERN_VEIL_MINIMUM_WORK_IMPLEMENTATION_2026-10-10.md). Readback-free performance batches remain separate from pixel/GPU correctness witnesses. Codex / GPT-6.1 Sol / `01a122d7` / 2026-10-10T23:15:58.738143-07:00.

**Inventory is local and dated.** Use `ctest --test-dir build -N` after configuration; compare its registered names with the current test sources when auditing drift. Old counts/results below preserve their original witness dates. Registration, executable availability, environment acquisition, and passing assertions are separate facts. This documentation refresh enumerated 284 local registrations on 2026-10-09 without executing the suite; see [the refresh audit](audits/AGENT_GUIDANCE_REFRESH_2026-10-09.md).

**2026-10-02 creation addition:** `universal_singular_creation_test` exercises
the real authored prototype Create action, concrete-kind preservation,
authorship and transfer refusals, canonical typed references on Zone reload,
and preservation of enduring Relation history. Configure after adding its
source, then build the named target before selecting it with CTest. The
2026-10-02 configuration registered 262 tests; this dated inventory is not a suite verdict or a current count.
*Codex / GPT-6.1 Sol / session `01a0e64f-5853-7d30-8196-995b4fd16b89` /
2026-10-02 17:02 PDT; Zach's universal Singular creation request.*

**As of 2026-09-07, 109 tests are registered and the default build is clean.** (`smooth_tessellation_cache_test` fixed and verified by Jules (Gemini model unexposed), session jules-6175025450238978931-25cb60c8, 2026-09-07).
WebGPU tests and `zone_facetexture_test` require a desktop GPU/display session; failure to
acquire a device or GLFW context in a headless/sandboxed runner is an environment failure,
not a test verdict. `zone_facetexture_test` guards Home/Zone identity materials
(FaceTextures persist across session loads). `chess_app_test` guards the authored chess
world (`saves/worlds/chess_app.json`) and is green again — see below. The thirteen
that were broken were stale against three refactors, not against each other:
`Rendering/` → `Singularity/Screen/` and `Util/` → `Singularity/Storage/`;
`Object::GeometryType` → `ShapeKind`; the placement and tool fields off `Person` and onto
`Singularity::Core::CreationChannel` (refusal #1 being enforced); `Zone` off `Object` and
onto `Singular`, losing the tint and brush a canvas has and a space does not.

**`chess_app_test` was a real, open regression (Bugs.md #7, 2026-08-24) and is now fixed and
guarded.** The Zone identity store lost the relation graph — every `saves/zones/*/zone.json`
carried `formationRelations: []` while `saves/worlds/chess.json` carried 38 — so
`law-chess-click` and `law-chess-select` reported `conditions-failed`. Three defects fixed in
series in `Serialization.cpp` / `ZoneManager.cpp`; full trace in
`docs/audits/ZONE_RELATION_GRAPH_LOSS_AUDIT_2026-08-24.md`, resolution recorded in
`docs/Agenda/Tasks/Specific Tasks/Zones and Ourverse/Zone_Relation_Graph_Loss/Zone_Relation_Graph_Loss.md`. Guarded independently by
`tests/zones/zone_relation_roundtrip_test.cpp` so `chess_app_test` is not the only witness. If
this test goes red again, it is a real regression — read the audit before touching either
file.

**`webgpu_particle_test` landed 2026-08-24.** It called `WebGpuRenderer::drawParticles(FieldNode&, int)`,
which had never existed in any commit — the test was written against an unbuilt feature and
had never compiled, and was excluded from the default target via `PENDING_FEATURE_TESTS` in
`CMakeLists.txt` so the build was not red for work nobody had started. `drawParticles` now
exists (`src/Singularity/Screen/WebGPU/WebGpuRenderer.cpp`): it visualizes a `FieldNode`'s
`VectorField` as GPU points, reusing the existing flat-colour pipeline machinery
(`flatPipeline`/`drawFlat`) with `WGPUPrimitiveTopology_PointList` rather than building a
parallel one. Particle positions are procedural — an index-seeded xorshift hash places each
particle inside the field's origin/scale box, then carries it along `baseFlow` by a random
phase — so the call is stateless (no simulation buffer to step forward, no `dt` the caller
would need to supply) and deterministic for a given `(field, count)`. `PENDING_FEATURE_TESTS`
is now empty; add a name back to it if a future test lands ahead of its feature, and take it
off the moment that feature lands. Do not read a red suite as evidence that your change broke
something until you have checked it here.

**`frame_lag_test` landed 2026-08-24 and is the one test in the suite that measures
durations.** It is also the slow one — ~18 s, most of the suite's 33 s — and it carries
`RUN_SERIAL TRUE`, so `ctest -j4` gives it the machine to itself rather than measuring it
while three other tests fight it for cores. Run it alone with `cmake --build build --target
lag`, or `ctest --test-dir build -L lag`.

It asks four questions, ordered by how much each leans on the clock: does per-frame cost
grow faster than the world does (a *ratio* of times, so a slow machine and a fast one
agree); on an idle world, is the frame still finding work (no clock at all); does the
authored chess world hold a 60 Hz frame without a hitch or drift; how long does opening
that world take.

Its output has **four** verdicts, not two, and the distinction is load-bearing:

| | means |
|---|---|
| `ok` | meets the aspiration — what a frame *ought* to cost |
| `STANDING` | misses the aspiration, matches `tests/singularity/frame_lag_baseline.txt`. A known cost, already on the to-do list under **Performance**, reprinted every run. **Not a failure.** |
| `LAG` | worse than the baseline. *This* is the failure: something you just did made Earthcall slower |
| `IMPROVED` | comfortably better than the baseline — re-record it or the tripwire stays slack |

So the suite is green while today's real lag is read aloud on every run. Do not silence a
`STANDING` line by widening the baseline; fix the item or leave it standing.

**It knows when it cannot trust the clock.** A fixed reference workload is timed before and
after the measurements. If the machine's speed moved by more than 1.4x in between — a build,
a browser, another agent — every timing verdict is still printed but **none of them may fail
the run**, and `--rebaseline` is refused outright. The idle-world invariants never touch a
clock and are enforced either way. Every wall-clock budget is also divided by that
calibration factor, so the baseline file means roughly the same thing on another machine.

Re-record with `./build/frame_lag_test --rebaseline`, on a quiet machine, only downward, and
say so in the commit message. `./build/frame_lag_test --calibrate` prints this machine's
speed against the reference and stops; if that number will not hold still, nothing else the
test measures will either. Pass a save path as the first argument to measure a different
world (the baseline is only ever written from the default one).

What it found on its first run is written up in `docs/audits/rendering_optimization/2026-08-24_frame_lag_probe.md`
and tracked in the to-do list's **Performance** section: `Physics::updateBodies` is all-pairs
with no broadphase, so `Zone::update` costs 1.1 / 3.3 / 11.1 / 40.7 ms at 64 / 128 / 256 / 512
objects — a fitted `n^1.75`. The chess world itself is fine at 35 objects (6-7 ms simulation
half, no hitch, 1.4-2.1 s to load). `-O0` is a real caveat on every absolute number and is
named in both. The audit's §2 also records a draft of itself that had to be withdrawn because
it was written from a laptop at load average 90 — read it before you report a frame rate.

### Tests that exist because of what got past the suite, not to pad it

Each guards a class of silent failure this repository has actually shipped, so keep them
honest rather than convenient:

| Test | Guards against |
|---|---|
| `synthesis_studio_app_test` | the actual Studio save's controls losing their actions: repeated input, press/release, voice selection, selected ink reaching new strokes, note-reactive geometry, bounded musical play, and real Object/Law round-trips; click targets follow authored rectangles. Live visual/audio acceptance remains in `docs/Agenda/Tasks/For Zach/Person Verification List.md`. Updated by Codex, session `synthesis-studio-20260904`, 2026-09-04 22:53 PDT. |
| `paint_test` | paint written through a *shared* material (repaints the world), and a `color` property that does not read back what was written — `propSetColor` was an empty function for a month |
| `object_roundtrip_test` | a field `to_json` writes and `from_json` drops. `faceColors` was write-only for a month with the write side making it look covered; `serialization_compat_test` covers the msgpack/Frontier *plumbing* and cannot see this |
| `channel_paths_test` | the law-authoring picker offering a property path no registry answers. `CreationChannel::activeShapeKind` was advertised and unregistered, so every law reading it silently fell back |
| `no_black_box_test` | refusal #6 — a being that registers nothing, a registry built twice, a setter that accepts a write and drops it, and a registered property the picker never offers |
| `property_memory_access_test` | nested list/dictionary paths losing getter-returned memory, bypassing a read-only container, accepting a partial list index, widening an exact integer binding, losing equal-content rebinding, or overflowing the comparison stack; the second path runs serialized authored Laws for typed passthrough and existing container alias/rebinding behavior. General cells and persistent alias topology remain open in the Property storage task. |
| `screen_recorder_test` / `webgpu_screen_recorder_test` | failed capture saved as a fabricated gradient, same-second recording overwrite, raw-session mixing, dead encoder pipes terminating the engine, and successful-looking screenshots with wrong native GPU pixels; the WebGPU witness requires a desktop surface and decodes recorded PNGs for full-pixel equality. |
| `ground_plane_test` *(retired 2026-11-29 with `ZonesOfEarth/Physics`)* | a subsystem deciding, by list index, which being is the floor. `Zone::update` (formerly `World::update`) fell back to `_objects[1]` when nothing carried `baseline=ground` — and a Zone starts empty, so the **second being a Person spawned** silently became the ground. `Physics::integrate` then clamped its *centre* to its own *top*, lifting it half a height per substep, raising the floor, lifting it again: the whole world climbed at 30 m/s and every later spawn was teleported up to it |
| `test_observation_load_test` | loading a test dump so a Person can see it. The Developer window called `loadState`, which erases Home, and never wrote `Person.position`, so `LocomotionChannel` snapped the camera back onto wherever the Person was standing. The live office is `ZoneManager::loadTestObservation` |
| `world_switch_test` | two saved sessions mixing. json/.ecsave twins and a 0-byte file listed as separate worlds; a refused load retitled the live world; same-named Zones share identity (loading the other session does not rewind the Zone) |
| `save_roundtrip_test` | Person Save As / Load. `saveStateWithLog` used to skip the first two Zone objects; `loadState` used to move the camera and not `Person.position`. json+.ecsave of one stem must list as one world; objects in a non-active Zone must survive |
| `unsaved_preserve_test` | load used to erase unsaved work. Identity-stable Zones are kept across session load; `loadState` also writes `saves/backups/before-load.json` so Restore unsaved can rewind, and loading that slot does not re-stash over itself |
| `zone_identity_test` | Home was copied into every "world" file, so loading another session showed an empty Home. Zones now have `saves/zones/<id>/zone.json`; sessions reference them; fork/diff are first-class |
| `prophetic_rete_test` | **Section F is the point.** It guards the direction the Prophetic Rete analysis is allowed to be wrong in: a possibility-space filter that answers too NARROWLY makes a law go deaf — still registered, still enabled, still compiled, alpha memory simply empty — and nothing reports it. F fires real laws through a real `LawManager` and asserts they still hear, then checks all three fail-open paths (stale index, incomplete index, foreign alpha node). It also guards the change-feed fix: before 2026-09-01, `PropertyRef::set` was the ONLY caller of `notifyPropertyChanged` in the engine, so every `ComputedProperty`, every hand-written `Property` bridge, and every authored property was invisible to the Rete's dirty tracking. See `docs/architecture/law/PROPHETIC_RETE.md` §4 |
| `frame_lag_test` | the frame quietly getting dearer. Guards three things nothing else could see: that per-frame cost stays sub-quadratic in the population, that an *idle* world fires no laws and grows no objects (CLAUDE.md's edge-not-level rule, measured rather than asserted), and that no being registers a property path twice (the `buildProperties()`-in-a-constructor bug, which doubles the cost of every law evaluation and shows up nowhere else) |
| `zone_home_ontology_test` | manifesto Home/Zone: primary Home kernel-locked per Person (not "any owned Zone"); owner is Person/Relationship/Community; community-home / community-zone authored kinds; AuthorZone mints extras; the primary dwelling is a constitutive `Home` with dwelling state, not merely a Zone kind label |

*Property-memory test entry and configured count: Codex · GPT-6.1 Sol · session `01a0e64f-5853-7d30-8196-995b4fd16b89` · 2026-10-01 12:29 PDT. The count comes from `ctest -N`; it is not a full-suite verdict.*

*Native screen-capture entry and refreshed configured count: Codex · GPT-6 · session `01a0fe15-4fe2-7dc0-a2d0-7d823e4ad26c` · 2026-10-02 12:40 PDT. Run the real engine witness with `python3 scratch/probes/screen_recorder_engine_probe.py` after building `earthcall_webgpu`; it links production objects and uses an isolated save root. See [the capture audit](audits/SCREEN_CAPTURE_NATIVE_VERIFICATION_2026-10-02.md).*

If you add a field to `Object` that `to_json` writes, add it to `object_roundtrip_test`.

`channel_paths_test` and `no_black_box_test` are **inverses, and neither implies the
other**: the first walks advertised → registered (nothing is offered that cannot answer),
the second walks registered → advertised (nothing governable goes unoffered). A path can
fail either direction independently. See `docs/architecture/ontology/NO_BLACK_BOX.md` §7.

`no_black_box_test`'s first run found two live bugs, which is the argument for it existing:
`CreationChannel` registered all 21 of its properties **twice**, and 15 of those 21 were
governable but unreachable from the authoring picker. Both are fixed — the channel is now
*probed* into `knownPathOptions()` rather than hand-listed, so that drift cannot recur.

**Authored Cathedral witness:** `webgpu_cathedral_open_hand_test` copies the native Cathedral identity and its Law roots into a temporary SaveRoot, checks the pearl gesture and real Person authors, renders the SDF/color/radiance path on a desktop GPU, and verifies geometry, Material identity, commission Relations, and light-field persistence. Optional arguments are `<source-save-root> <capture-directory>`; the source is never saved over. See [Court of the Open Hand](Agenda/Tasks/Specific%20Tasks/Architecture%20and%20Ontology/Cathedral_Open_Hand/Cathedral_Open_Hand.md). — Codex / GPT-6 Astra, session `01a07eb3-8ee7-7aa3-8b34-65fea2f4cd44`, 2026-09-20T20:04:21-07:00.

### Two traps the suite now holds you to

**Do not call `buildProperties()` from a constructor.** `Singular` builds the registry
lazily behind `_propertiesBuilt`, which a constructor call does not set, so everything is
registered a second time on first access — the authoring picker then offers every path
twice. `ForeignChannel.cpp` carries the standing note; `PhysicsLawBridge` and
`PhysicalChannel` follow it; `CreationChannel` was the one channel that ignored it.

**Scratch probes belong in `scratch/probes/`, not `tests/`.** If you build one through the test
target for convenience, remove the copy from `tests/` *and reconfigure* when finished — an
outside `git add -A` will otherwise commit it, and the stale CMake target will break the
next full build.

**`tests/` is grouped by ontological region** (`constructed-being/`, `person/`, `zones/`,
`law/`, `singularity/`, `identity/`, plus `support/` for shared headers). CMake still
globs `tests/**/*.cpp`; the ctest name is the file stem. See `tests/README.md`.

---

## Two live-system notes

### Direct Screen developer witness (2026-10-04)

After building `earthcall_webgpu`, run `python3 scratch/probes/direct_screen_form_probe.py`
in a desktop GPU/display session. It links actual production app objects and uses an
isolated first-seed save root, checks independent CPU/native samples, then boots the
Engine and decodes its viewport capture. The verified 2560 × 1440 frame matched all
3,686,400 pixels with zero byte error. The existing shader parameter-refresh regression
also passed; this is not a full-suite claim. Direct fields need no Object/Material/
ShapeKind carrier. See [contract and authoring scope](Agenda/Tasks/Specific%20Tasks/Rendering%20and%20OntoMath/Direct_Screen_Forms/Direct_Screen_Forms.md)
and [native evidence](audits/DIRECT_SCREEN_FORMS_NATIVE_VERIFICATION_2026-10-04.md).
— Codex / GPT-6.1 Sol / session `01a10a2b-a247-7c11-9d5f-7a8b89df6cfc` /
2026-10-04 21:20 PDT; Zach's direct-medium request.

### Reverse-image developer witness (2026-10-02)

`scripts/reconstruct_flat_image.py` needs Python with Pillow and emits only new authored seeds. `scripts/test_image_reconstruction.py` supplies independent raster and preservation checks; `scripts/verify_image_reconstruction.py` links the built production WebGPU app objects and needs a desktop GPU with the documented Retina fixture. This argument-driven probe is under `scripts/`, outside the registered test glob. See [scope, evidence, commands and unfinished work](Agenda/Tasks/Specific%20Tasks/Rendering%20and%20OntoMath/Image_Reconstruction/Image_Reconstruction.md).


**`Core::Engine`'s core subsystems are now actually constructed (fixed 2026-08-13).**
`_lawManager`, `_player`, `_camera`, `_mouseHandler`, `_keyboardHandler` were declared as
`unique_ptr` members but never allocated anywhere post-"Game" refactor — `Engine::initLogic()`'s
first line (`_lawManager->connectToEventBus()`) was a null-pointer deref waiting for the first
caller. Nothing had called it, so nothing had noticed: `Tool::Pottery3D`/`Rotate3D`/etc. (the
already-"reconnected" 3D tools) were never actually invoked from `Engine::tick()` either, and
`getPerson()`/`getLawManager()` weren't even *defined*, only declared — so nothing exercised the
null. They're allocated now, in `EngineInit.cpp::initLogic()`, before anything touches them; the
live `earthcall` binary runs to its main loop as of this fix (verified by running it). If you
hit a null `_camera`/`_player`/etc. deref elsewhere, that subsystem is now real — look for a
missing accessor definition (`Engine.cpp`, next to `getMouseHandler()`/`getCamera()`) before
assuming the pointer itself is the problem.

**A restored, working example of a Law actually firing end-to-end lives at
`saves/tests/shape_generator_3d_law.json`** — the "Tool: Shape Generator 3D" law from
`basic_cube_law_test.cpp`, seeded through the real `ZoneManager::saveState` and round-trip
verified through `ZoneManager::loadState`. Load it from the "Developer: Test World Saves" panel
(`DeveloperToolsWindow.cpp`) to see a Person-authored law spawn a cube on click. The same file's
sibling panel, "Developer: 3D Create Tool", is `Tool::ShapeGenerator3D` restored as a direct-spawn
developer bypass (see its doc comment in `Tool.cpp` for how the two paths stay distinct — L key
arms the law path, the panel's own controls drive the direct-spawn path).

---

## Keeping the tree searchable

Three files decide what tooling — ripgrep, fuzzy finders, agents — is allowed to walk.
They exist because the repository was walking 17,134 tracked files to reach roughly 330
`.cpp`/`.hpp` files of Earthcall source; it now walks 686.

| File | Read by | Holds |
|---|---|---|
| `.gitignore` | git **and** ripgrep | build trees, `saves/games/`, and `local_deps/` (ignored but still tracked — the build needs it, searches do not) |
| `.ignore` | ripgrep/fd only, never git | the `third_party/glm` submodule, and single vendored headers big enough to swamp a hit list (`miniaudio.h`, `json.hpp`) |
| `.claude/settings.json` | agent tooling | `permissions.deny` on the same paths, so a direct `Read` of a 90 MB save is refused rather than merely un-searched |

A path that must stay in git but out of searches goes in `.gitignore` while staying
tracked. A **submodule** goes in `.ignore` instead — gitignoring a submodule path
suppresses its status reporting. Saves older than the most recent 30 live outside the
repository in `~/Earthcall-saves-archive/`; nothing was deleted.

Note the deny rules name `build/CMakeFiles/**` and `build/_deps/**` rather than `build/**`
wholesale: `build/compile_commands.json` has to stay readable. That file is the other half
of the same problem — see below.

---

## clangd

`CMAKE_EXPORT_COMPILE_COMMANDS` is ON, so configuring writes `build/compile_commands.json`
(410 translation units). The `clangd-lsp` plugin, and any editor's clangd, reads it to
recover each file's real include paths — `local_deps/openssl-3.0.22/include`, `imgui/`,
`build/_deps/{asio,websocketpp,flatbuffers,vhacd,glfw}-src/`, `third_party/wgpu/include`.

Without it clangd cannot resolve a single vendored header, every file reports as one large
error, and symbol lookup degrades to text search — which is the expensive path this whole
section exists to avoid. The database is generated, so it is gitignored along with the rest
of `build/`; it reappears on the next `cmake -S . -B build ...`. Verify with
`clangd --check=<some .cpp>`: a working setup prints "Built preamble" and indexes the AST.
Trailing `tweak: ExtractFunction ==> FAIL` lines are refactor-availability probes, not
compile errors — `--check` reports them in its error tally regardless.

clangd also writes its own index — `.cache/clangd/index/*.idx`, one per translation
unit — separate from `compile_commands.json` and rewritten on nearly every reindex. As of
2026-08-13 it is gitignored (`.cache/`); it was tracked for some prior stretch (582 files),
which meant routine reindexing showed up as unrelated modified files in every `git status`.
Untracking does not affect clangd — the index regenerates locally regardless.

---

## Where data lives — the data home (2026-10-12)

Gemini MCP now opens one persistent shared workspace per canonical checkout (2026-12-08); chat labels reuse its ID, edits and original baseline, while earlier private sessions remain available for recovery. The broker must load the updated code; the live gate was reloaded without replacing its tunnel. See [shared-workspace behavior and evidence](audits/GEMINI_SHARED_SANDBOX_2026-12-08.md). These app-support workspaces are checkout copies. To preview and
bring their edits back into their originating checkout, see the
[local sandbox import](../README_GEMINI_MCP.md#bring-geminis-changes-into-your-checkout).

The Person's saves live outside the checkout, in `~/Library/Application Support/Earthcall` on macOS (Linux `$XDG_DATA_HOME/earthcall`, Windows `%APPDATA%\Earthcall`; `$EARTHCALL_DATA` overrides). That directory is **its own git repository**: commit save changes there, not in this repo. The engine trusts a home only when it carries `data-home.json`. Otherwise it falls back to the checkout's `saves/` and prints `⚠️ data home not migrated`. Tests keep an empty root (`./saves` under cwd). The checkout's `saves/` is now a frozen snapshot plus fixtures. Startup seeds identities the home lacks and never touches an entry it holds; a checkout edit to an existing Zone, material, Law or world does not reach the running app until it is patched into the home (`FIRST_MOVER_AUTHORING.md` §7 rule 8), and the `[Engine]` boot note lists entries with later checkout file dates and different bytes so you can compare them. Authored `"saves/..."` strings resolve under the data home through `VirtualFileSystem::resolve`. Scripts use `scripts/earthcall_data_home.py`'s `data_root()`. Signing keys stay in `~/.earthcall/identity`. → [task](Agenda/Tasks/Specific%20Tasks/Serialization%20and%20Storage/Data_Home_Outside_Checkout/Data_Home_Outside_Checkout.md)

## The tree, in detail

**Language is a leaf, never a branch.** Python lives in `py/` subfolders *inside* the
ontological region it belongs to — `Singularity/Network/py/` holds the backend half of the
same channel whose C++ half is `WebSocketClient.cpp`. There is no `backend-python/`.

**A framework name is not a directory name.** `docs/architecture/Integration/` and
`src/Singularity/Foreign/` are the same effort at two different scopes, and neither is a
misnaming of the other. *Integration* is the tentative name of the whole conceptual system
— sensing an external app, projecting it into Zones, reconstructing its behavior, syncing
back — and it names a **docs** directory, which is the workshop, not the ontology.
*Foreign* is the Singularity-level modality layer holding the hardwired connectors to
external software. So there is no `src/Integration/` (that would be refusal #2) and no
`Singularity/Integration` either. Do not "fix" the mismatch by renaming one to the other;
this has been attempted. See `docs/architecture/Integration/INTEGRATION_FRAMEWORK.md` §0.

**`ConstructedBeing/`** was named `Form/` until 2a11f94; the docs corpus still says Form in
places. `Object`, `Lexeme`, and the non-Singular Property bridge live under `ConstructedBeing/Singular/`;
`ObjectConcept` is the Object-facing set-to-set mechanism (`Singular/Object/Creation`);
`Singular/Creation/SingularSetToSetCreation` supplies the common prototype algebra across
admitted concrete Singular kinds. Keep these existing seams coherent rather than adding
a second creation system. See §7 of `LAW_AND_CREATION_SYSTEM.md`; a `Concept`/`SynthesisSystem` pair
lived beside it until 2026-08-11 and was deleted. Formation is `Relation/Formation`
(all includes point directly to `Relation/Formation/Formation.hpp`). Lexeme is a Singular, not a Language-channel type.

**Test harnesses (`TestLabInterfaces/`, `TestLabAI/`)** sit at the repository root as external harness interfaces (renamed from `TestLab/` in commit e813b6b6 to distinguish interface tools from the ontology).

## Named Screen-region witness — 2026-10-07

**Property-only source regression (2026-10-17):** after building, run
`python3 scratch/probes/law_line_screen_probe.py --property-bearers` with desktop GPU
access. It exercises a non-Object Singular and plain Object through real Terminal /
Metalaws, adding only region Properties and making no shape/material specification.
Six complete native captures match with zero RGB byte error. An independent decoder is
`scratch/probes/check_singular_screen_captures.py` (bundled workspace Python with
Pillow/NumPy). [Fixture, results and limits](audits/SINGULAR_SCREEN_PROPERTY_PIPELINE_2026-10-17.md).
Codex / GPT-6.1 Sol / `01a10a2b-a247-7c11-9d5f-7a8b89df6cfc` / 2026-10-17T16:27:11-07:00.

Build `earthcall_webgpu` before running `python3 scratch/probes/law_line_screen_probe.py`. The probe links the production Engine with an isolated first-seed fixture, enters real Terminal sentences, and retains decoded native captures under `scratch/verification/law-line-screen-regions-2026-10-07/`. It needs desktop GPU/display access; a sandbox acquisition failure is not a rendering verdict. The fixture uses only a public author DID and the sanctioned presence test seam, disables its physical keyboard/mouse polling, and never unlocks a human identity or modifies inhabited saves. See [the region audit](audits/LAW_LINE_SCREEN_REGIONS_2026-10-07.md) for exact proof and remaining Person checks.

*Codex / GPT-6.1 Sol / session `01a10992-828e-7e80-890c-c64b09141e18` / 2026-10-07 19:16 PDT; Zach requested named Screen regions through Metalaws.*

## One-paste pixel-art atelier

`examples/law_line_pixel_art_editor.txt` is one physical line containing 276 authored Laws for a 16×16 direct Screen editor. Rebuild/restart, unlock, `enter LawLine`, close pointer-capturing panels and release the cursor with Escape before pasting once and pressing Enter. The line is substantial; wait for compilation acknowledgement. Run `python3 scratch/probes/law_line_screen_probe.py --art-editor` with desktop GPU access for the real Engine/Terminal/Metalaw/viewport witness. It retains a separate art report, preserving the earlier region proof. [Controls and scope](Agenda/Tasks/Specific%20Tasks/Rendering%20and%20OntoMath/Law_Line_Pixel_Art_Editor/Law_Line_Pixel_Art_Editor.md), [verification](audits/LAW_LINE_PIXEL_ART_EDITOR_2026-10-07.md).

*Codex / GPT-6.1 Sol / session `01a10992-828e-7e80-890c-c64b09141e18`; Zach requested the whole editor; native final execution `2026-10-08T07:19:33Z`.*

*Guidance refresh: Codex · GPT-6.1 Sol · session `01a122ec-b377-7391-ad6f-86d11b501d1b` · 2026-10-09 16:10 PDT; Zach commissioned the repository routing review; historical witnesses above retain their original scope.*


## Intercom navigation checks

Repository conversation tooling uses Python 3.10+ and the standard library. Run `python3 "agent intercom/conversation_history_injection.py" self-test` and `python3 -m unittest discover -s "agent intercom" -p "test_conversation_navigation.py" -v` from the repo root when changing it. Search, trace, register replies, and export a local browser through its `nav` subcommand; [workflow and preservation record](Agenda/Tasks/Specific%20Tasks/Housekeeping%20and%20Build/Linked_Conversations_and_Document_Navigation/Linked_Conversations_and_Document_Navigation.md). The engine suite does not exercise this developer tool.


**2026-10-10 cutoff continuation:** `earthcall_webgpu` and eight focused targets rebuild/pass for the added volume uniform: `channel_paths_test`, `sdf_wgsl_parameter_refresh_test`, `volume_shared_subexpression_test`, `volume_zero_proof_test`, `webgpu_volume_shared_subexpression_test`, `webgpu_volume_zero_proof_test`, `webgpu_volume_unified_quadrature_test`, `webgpu_object_test`. Property paths also need desktop access because that witness creates a hidden GLFW window. Positive `volumeOutputErrorBudget` now bypasses the opacity stop and uses the accepted full lattice; no certified tail exit exists yet. Eight default native captures remain byte-identical. See [reference contract and evidence](plans/NORTHERN_VEIL_MINIMUM_WORK_IMPLEMENTATION_2026-10-10.md#cutoff-reference-decision-implemented). Rebuild all renderer consumers after layout changes; never relink old probe constructor objects against the new Renderer layout.

**Signed:** Codex / GPT-6.1 Sol / session `01a122d7-0a5e-7c00-ac5b-fcd4f7c332ca` / 2026-10-10T23:49:10-07:00


**2026-10-11 GPU clock preparation:** rebuild `earthcall_webgpu` and the named native volume consumers together after changing the compiler Program/renderer layouts. CPU sharing and parameter-refresh tests pass; final native sharing 65/65, proof 42/42, quadrature 15/15 and object consumer pass. Preparation pipelines count as shader compilation at admission; warm frames remain zero. Its GPU commands execute before volume rendering without ordinary-frame CPU waits; native timestamps stay disabled. Eight default captures match exactly. [Dated protocol, retention and limits](plans/NORTHERN_VEIL_MINIMUM_WORK_IMPLEMENTATION_2026-10-10.md#independent-high-value-step-retained-gpu-time-only-preparation).

**Signed:** Codex / GPT-6.1 Sol / session `01a122d7-0a5e-7c00-ac5b-fcd4f7c332ca` / 2026-10-11T00:15:29-07:00


**2026-10-11 support traversal:** rebuild the app and native volume consumers together after changing proof payload layout. Both camera lanes now store six support-bound floats after each packed zero proof. Final six focused targets pass (native proof 54/54), eight full-resolution captures match bytes, and two sequential ABBA series per view pass retention. GPU correctness/readback and performance runs are separate; ordinary timestamps stay disabled. [Final benchmark and runtime limits](audits/NORTHERN_VEIL_SUPPORT_TRAVERSAL_2026-10-11.md). **Signed:** Codex / GPT-6.1 Sol / session `01a122d7-0a5e-7c00-ac5b-fcd4f7c332ca` / 2026-10-11T02:25:43-07:00


**Northern Veil fragment census (2026-10-11):** `scripts/northern_veil_fragment_demand.py --output /private/tmp/<new-directory>` links configured app objects into read-only fixture binaries, requires a desktop GPU, and writes only outside the repository. Build `earthcall_webgpu` first. It is diagnostic, not a timing probe: native pixel comparisons expose a one-level instrumentation observer effect. [Contract and rejected transport experiment](audits/NORTHERN_VEIL_FRAGMENT_DEMAND_2026-10-11.md). Codex / GPT-6.1 Sol / session `01a122d7-0a5e-7c00-ac5b-fcd4f7c332ca` / 2026-10-11T20:53:25-07:00 (PDT).


**Volume support numerical research (2026-10-12):** `scripts/volume_support_certificate_research.py --fixture <existing-decoded-json> --output <new-report.json>` runs CPU-only, reads its fixture and refuses report overwrites; no build or GPU session is needed. Eighteen named witness groups pass, but production skips stay zero because the complete backend/coordinate contract is unresolved. Conditional table coverage is not native performance or production proof. [Model, reproduction and refusal boundaries](audits/VOLUME_SUPPORT_NUMERICAL_CONTRACT_2026-10-12.md).

**Signed:** Codex / GPT-6.1 Sol / session `01a122d7-0a5e-7c00-ac5b-fcd4f7c332ca` / 2026-10-12T00:43:07-07:00 (PDT).


**Native volume compiler observer (2026-10-12):** after building `earthcall_webgpu`, run `python3 scripts/volume_backend_contract_probe.py --output /private/tmp/<new-directory>`. It links app objects with a scratch-only Metal compilation observer; options/source are forwarded unchanged and no hooks enter the app. Requires desktop GPU, defaults to 320×180 diagnostic images, uses no timestamps, and writes a fresh external directory. Eight paired images match; 104 native libraries compile, with 16 volume-containing module records at Fast arithmetic/Fast functions. The rational support tool now passes 24 witness groups but admits zero production skips; the former 18-group report is dated evidence. [Scope and reproduction](audits/VOLUME_SUPPORT_NATIVE_PROFILE_2026-10-12.md).

**Signed:** Codex / GPT-6.1 Sol / session `01a122d7-0a5e-7c00-ac5b-fcd4f7c332ca` / 2026-10-12T11:27:35-07:00 (PDT).


**Scratch volume arithmetic-profile experiment (2026-10-12):** `python3 -B scripts/volume_arithmetic_profile_experiment.py --output /private/tmp/<new-directory>` builds separate process-local volume option overrides after the app build. The original compiler observer remains read-only. `--full-lattice --width 2560 --height 1440 --camera side --time 0` sets the copied fixture’s positive budget for the stress-reference check. Safe/Fast and Safe/Precise are rejected for pixel differences up to 12 levels; no option-changing hook is installed in the app or timed for performance. Frozen checkout fixture, not current live data; desktop GPU and a fresh external output directory required. [Failure gates and provenance](audits/VOLUME_ARITHMETIC_PROFILE_FIDELITY_2026-10-12.md).

**Signed:** Codex / GPT-6.1 Sol / session `01a122d7-0a5e-7c00-ac5b-fcd4f7c332ca` / 2026-10-12T17:13:57.815427-07:00 (PDT).


## Standalone performance analysis — October 14

Zach commissioned a separate executable, outside the app. `./scripts/earthcall-analyze doctor` checks capture-tool availability; `demo --output /private/tmp/<new-directory>` creates labeled synthetic inputs and a searchable offline report. `package --output /private/tmp/earthcall-analyze.pyz` creates a portable executable requiring Python 3.9+ only. Import existing frame samples, standard trace JSON, demand census, emitted WGSL and explicit models with `analyze`; no app rebuild, CMake dependency, live exporter or GPU hook is added. Run the focused checks with `python3 -B tests/singularity/test_performance_analysis.py` (20 pass). Trace spans, counts, models and historical image artifacts retain distinct evidence labels. Raw native trace bundles/protobufs need external tools/export; no fresh frame/GPU timing or FPS claim. [Contracts and commands](Agenda/Tasks/Specific%20Tasks/Performance%20and%20Runtime/Standalone_Performance_Analysis/Standalone_Performance_Analysis.md); [execution evidence](audits/STANDALONE_PERFORMANCE_ANALYSIS_2026-10-14.md).

**Signed:** Codex / GPT-6.1 Sol / session `01a122d7-0a5e-7c00-ac5b-fcd4f7c332ca` / 2026-10-14T22:37:18.690115-07:00 (PDT).

**October 15 volume experiments:** `python3 -B scripts/volume_traversal_experiment.py --help` describes a separate frozen-fixture build/image/cost harness using configured app objects and explicit compatible control sources. It requires a new external output directory, separates native correctness readback from sequential completion-fenced ABBA batches and refuses cost without matching passing images. Build `earthcall_webgpu` first; run native witnesses in a desktop GPU session. No ordinary timestamp feature or app hook is added. The [retained power correction and three rejected candidates](audits/VOLUME_POWER_AND_OPTIMIZATION_TRIALS_2026-10-15.md) give focused test results and the native subnormal limit; no live FPS gain is inferred.

**Signed:** Codex / GPT-6.1 Sol / session `01a122d7-0a5e-7c00-ac5b-fcd4f7c332ca` / 2026-10-15T05:56:25.134858-07:00 (PDT).


**Scoped Euclidean range witness (October 15):** build `volume_zero_proof_test sdf_range_soundness_test ontomath_test prophetic_rete_test webgpu_volume_zero_proof_test webgpu_ontomath_native_resolution_parity_test`. The first target includes explicit host Length/Distance tests; production callers retain the legacy range entrypoint. `prophetic_rete_test` uses GLFW's timer and its macOS sandbox invocation may stall on XPC setup; a desktop rerun passed. A device skip or interrupted setup is not a pass. [Executed scope and separate read-only census](audits/VOLUME_EUCLIDEAN_RANGE_2026-10-15.md).

**Signed:** Codex / GPT-6.1 Sol / session `01a122d7-0a5e-7c00-ac5b-fcd4f7c332ca` / 2026-10-15T10:45:48.355899-07:00 (PDT).


**Support-allocation diagnostics (October 15):** `volume_traversal_experiment.py` now substitutes matching `VolumeZeroProof.cpp` control objects as well as compiler/renderer sources; an old shader cannot consume a candidate grid interpreted differently. `--mode proof --proof-metadata-floats CONTROL CANDIDATE` measures direct host construction without a GPU and accounts for bitmap, optional hierarchy, metadata and bands. Optional strict image/control-regression stop gates preserve counterexamples. Native proof tests add four translated/parallel/support-edge cases and structural-edit preparation/upload diagnostics; these are correctness/diagnostic observations, not live FPS. [Three rejected variants and restored witnesses](audits/VOLUME_SUPPORT_ALLOCATION_TRIAL_2026-10-15.md).

**Signed:** Codex / GPT-6.1 Sol / session `01a122d7-0a5e-7c00-ac5b-fcd4f7c332ca` / 2026-10-15T12:14:29.656582-07:00 (PDT).


## Headless Linux CPU witnesses (2026-10-16)

A Linux cloud container without X11 headers can configure and build CPU-only targets by switching the fetched GLFW 3.3.8 to its OSMesa (headless) platform:

```sh
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Debug -DGLFW_USE_OSMESA=ON
ninja -C build ontomath_line_restriction_test volume_ray_segment_transport_test
```

System OpenSSL/zlib/libuuid were found without the macOS `local_deps` flags. `webgpu_*` targets remain Apple-only (`EXCLUDE_FROM_ALL`), so a Linux run is never native GPU evidence. Codegen-only witnesses that link `SdfWgsl.cpp` (the named list in `CMakeLists.txt`) do build and run here. Claude Code · Claude Opus 5.5 · session `session_01HvZSR64QghrdyCpq2M7qvX` · 2026-10-16.

**Disk budget (2026-10-17).** A full *Debug* default build (~840 targets, each test linking `earthcall_core` with debug info) exceeds a cloud session's disk allowance: it hit "No space left on device" at 26 GB with ~600 links still to go. For the full suite in the cloud, use a `Release` tree (`-DCMAKE_BUILD_TYPE=Release`), and keep Debug for focused targets. `earthcall_webgpu` (the app) cannot link on Linux, because it uses the vendored macOS `libwgpu_native.a` and Apple window surfaces. Pass `-k 0` so ninja continues past it, and do not count it as a regression.

## Survival Witness (2026-12-21)

`survival_witness_test` walks `Object::listProperties()` and writes one fixture being per path through every live save writer (Save Zone, Assets session, `saveState`, the ECFM codec property). It reads each back through the matching live reader and prints Survived/Lost/Altered/Missing per path, plus a JSON ledger (`EARTHCALL_SURVIVAL_LEDGER`; `EARTHCALL_SURVIVAL_KEEP=1` keeps the files). It is **report-only** until Zach answers ⚑0b. Red rows are findings, so never add exemptions to quiet them. It builds and runs on the headless Linux lane; it uses temporary save roots, not `RealSaveTreeGuard`. [Plan and first results](plans/SAVE_SUBSTRATE_SURVIVAL_WITNESS_RUNG_1_2026-12-18.md#8-rung-1-built--what-the-witness-found-2026-12-21). Claude Code · Claude Opus 5.5 · session `session_01XS3MrXc5yDHAXN8Uyvk8VU` · 2026-12-21.

## Software WebGPU lane (lavapipe) — 2026-10-17

Offscreen `webgpu_*` witnesses can execute Earthcall's **real WGSL pipelines** in a Linux container with no GPU, on Mesa's software Vulkan device:

```sh
apt-get update && apt-get install -y --no-install-recommends mesa-vulkan-drivers vulkan-tools
vulkaninfo --summary | grep deviceName          # expect: llvmpipe (LLVM …)
TAG=$(cat third_party/wgpu/wgpu-native-meta/wgpu-native-git-tag)      # v29.0.1.1 at writing
git clone --depth 1 --branch "$TAG" --recurse-submodules --shallow-submodules \
    https://github.com/gfx-rs/wgpu-native <scratch>/wgpu-native
(cd <scratch>/wgpu-native && cargo build --release)                    # ~1 min; crates.io is reachable
cmake -S . -B build -G Ninja -DGLFW_USE_OSMESA=ON \
    -DEARTHCALL_WGPU_NATIVE_LIBRARY=<scratch>/wgpu-native/target/release/libwgpu_native.a
ninja -C build webgpu_volume_zero_proof_test && (cd build && ./webgpu_volume_zero_proof_test)
```

Build wgpu-native from the **same tag** as the vendored headers (ABI). The GitHub *releases* download was refused by this environment's proxy (403, policy), so build from source. Targets stay `EXCLUDE_FROM_ALL`: build them by name.

**What this lane proves:** functional behaviour and same-backend A/B pixel parity of the actual WGSL, on llvmpipe's arithmetic. **What it does not prove:** Metal precision or fast-math behaviour, native driver bugs, or any frame time. llvmpipe timings are CPU rasterizer timings. Label every result "lavapipe" and keep Metal verdicts for a Mac. Results observed on this lane are recorded in the [Rung 2 plan §6d](plans/RAY_DOMAIN_TRANSPORT_RUNG_2_RADIAL_PIECEWISE_SEGMENTATION_2026-10-17.md#6d-rung-2f-native-groundwork--authored-tier-certificates-and-a-cloud-webgpu-lane-2026-10-17-fifth-pass). `webgpu_volume_support_certificates_test` (56/56, ~4 min on llvmpipe; `EARTHCALL_CERTIFICATE_TIMING=1` adds report-only ABBA timing) is the certificate lane's witness ([§6e](plans/RAY_DOMAIN_TRANSPORT_RUNG_2_RADIAL_PIECEWISE_SEGMENTATION_2026-10-17.md#6e-rung-2f-native--the-gpu-certificate-tracer-opt-in-2026-10-17-sixth-pass)). Claude Code · Claude Opus 5.5 · session `session_01HvZSR64QghrdyCpq2M7qvX`.


**Native ray-domain verification (2026-10-17):** [Mac record](audits/RAY_DOMAIN_TRANSPORT_METAL_VERIFICATION_2026-10-17.md) distinguishes 56/56 certificate pixels (twice), 73/73 zero-proof, 76/76 sharing, the Perlin residency abort and the overlap tribunal's black null samples. GPU witnesses require desktop access; sandbox device skips are not passes. Native surface acquisition can return `WGPUSurfaceGetCurrentTextureStatus_Occluded`; keep capture windows visible and use the Engine's synchronized recorder. Floating the isolated verification window solved this session's acquisition; screenshots are actual viewport outputs, never fabricated fallback pixels. Certificates and ordinary timestamps remain default off. **Signed:** Codex / GPT-6.1 Sol / session `01a148a7-bd85-7550-a416-0e859a729c1a` / 2026-10-17T00:18:36-07:00 (PDT).


**§6fa profiling continuation:** [The bounded foreground native process succeeds; Instruments save times out, and documented raw `.atrc` import recovers the recording](audits/GPU_RAY_TRANSPORT_6FA_NATIVE_METAL_TRACE_2026-10-29.md). Do not require a particular console string as recording-start acknowledgment; the executed Darwin notification handshake is verified. Future runner fixes POI category and save wait, compiles/links but has not run. Raw system traces stay local; app-only normalized records and failure receipts are archived. Instrumented times are not clean economics. Codex / GPT-6.1 Sol / Sixth-One Sun / session `01a148a7-bd85-7550-a416-0e859a729c1a` / 2026-10-29T10:23:43.755139-07:00.


**§6fc witness routing:** New packaging experiments use `scratch/probes/ray_transport_6fb_engine.py`; original§6eytoolsare restored for their hash-bound historical evidence. Exact executed Sonnet tools and source-provenance limitation are archived in [the review](audits/GPU_RAY_TRANSPORT_6FC_SONNET_REVIEW_AND_ROUTING_BOUNDARIES_2026-10-29.md). Current Release app builds after dispatch tracing becomes opt-in. No fresh native Engine execution after that host-only cleanup; no install/foreground/save change. Codex / GPT-6.1 Sol / Sixth-One Sun / session `01a148a7-bd85-7550-a416-0e859a729c1a` / 2026-10-29T11:19:46.729976-07:00.


Prepared §6ez/§6fa trace bundles predate the coalescing/source cleanup and are historical: their identity guards must refuse the changed source tree. Prepare a fresh source-bound harness for any new run; do not force an old bundle through those guards.
