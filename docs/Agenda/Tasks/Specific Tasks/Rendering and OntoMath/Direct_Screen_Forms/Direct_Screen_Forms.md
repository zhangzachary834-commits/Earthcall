# Direct authored Screen forms

Codex / GPT-6.1 Sol / session `01a10a2b-a247-7c11-9d5f-7a8b89df6cfc` /
2026-10-04 21:10 PDT. Implementation and verification session; see evidence below.

Zach asked whether “make my screen's pixel here display ___” was directly authorable,
then explicitly requested the direct medium after identifying the Object/Material/
ShapeKind admission requirement under Refusals 1, 3, and 7. That direction is Zach's.
Codex implements the Screen act by extending the existing OntoMath GPU compiler,
rather than inventing a visual being, category, action opcode, or expression language.

The existing paint path remains meaningful for painting an Object's own surface.
This path supplies the previously missing direct framebuffer manifestation.

## Contract

`ScreenChannel::manifestOutput` is called by the production `EngineRender` loop after
world/volume composition and before compatibility HUD/tools. It reads ordinary authored
Properties and asks the Renderer to sample their mathematics. No Object geometry,
Material, FaceTexture, texture sampling, or ShapeKind participates in this act.
The existing GPU ring pool supplies aligned uniform/storage slices; this path adds no
per-frame driver buffer allocation, and its bytes contribute to the existing Screen metrics.
The backend's fullscreen triangle only dispatches fragment invocations; it is Kernel
machinery, never the author's form or bounds.

The channel admits one composed output expression. A Person authors its pieces and
region selectors. It does not invent a multi-source stacking/ownership model; compatibility
HUD/tools still render later. This pass addresses Earthcall's framebuffer, not other
applications, OS windows, or a physical monitor independently of the app.

| Authored Property on `@screen-channel` | Meaning |
| --- | --- |
| `output.colorPath` | Qualified PropertyPath to an AST `VectorField` on any addressable Singular |
| `output.opacityPath` | Optional qualified PropertyPath to an AST `ScalarField` |
| `output.timePath` | Optional qualified PropertyPath to a finite numeric temporal coordinate |
| `output.color`, `output.opacity`, `output.time` | Local typed values when the corresponding path binding is absent |

Use existing `AddProperty`, `Set`, and `RemoveProperty`. A supplied path takes precedence
and must resolve; a malformed binding refuses rather than falling back to a local value.
Missing color withdraws the act. Missing opacity means opaque where color is defined.
Missing time leaves `t` unbound; an expression reading it refuses. `enabled` governs
Screen as before. No new enum entries or class for a domain noun were added.

| Coordinate | Actual binding |
| --- | --- |
| `x`, `y` | Physical framebuffer pixel centres, origin top-left: `(column+.5, row+.5)` |
| `z` | Zero: this admitted domain is two-dimensional |
| `p` | `(x,y,0)` |
| `u`, `v` | `(x/width, y/height)` |
| `width`, `height` | Current physical framebuffer dimensions |
| `t` | Only the explicitly supplied temporal coordinate; no borrowed clock |

Window points and physical pixels are deliberately distinct on Retina. For one physical
pixel at column 7, row 9, author a piece whose `whereLEZero` is
`distance(p, (7.5,9.5,0)) - .1`, with the desired color as its value. A circle, union,
intersection, arbitrary expression, or interval is the same mathematical vocabulary;
there is no enum of pixel region kinds. The first applicable piece wins. Interval
endpoint inclusion flags are honored. Undefined color/opacity regions leave prior
scene pixels intact. Opacity uses ordinary source-over composition; the target's UNORM
format defines its representable range, and arithmetic/transport uses float32.

Derived observations `output.width`, `output.height`, `output.drawn`, and
`output.lastRefusal` are registered read-only. A refusal is reported there and on stderr
when it changes. No old compiled field is drawn after a failed binding or compilation.
`output.drawn` reports accepted GPU submission, not completion or Person acceptance.

## Authoring and persistence

These are typed `PropertyValue` fields, serialized with the existing `vector_field` /
`scalar_field` alternatives. The previous tag-only serializer dropped mathematical contents; this pass fixes that
shared serializer with the existing Field JSON payloads. Old tag-only records remain
undefined because they contain no recoverable mathematics. Ordinary sources can therefore retain the mathematics in
normal authored persistence. First Mover channels are engine-owned and excluded from
Zone Law-root storage: preserve an initialization Law that grants the bindings (or local
fields) when the Zone activates. Do not claim that setting ephemeral channel state alone
persists its authoring intent.

The probe emits `direct-screen-form-action.json`: a real serialized existing
`AddProperty` ActionModel that grants `output.color` as a typed gradient field. It is an
action recipe, not a world, an inhabited save, or an unauthored runnable Law. Use it in
an appropriately authored Law through existing Law loading/authoring. Law Line can
already carry a typed field via an authored value Lexeme; this pass does not add an
ad hoc mathematical-field literal grammar or claim a finished interactive field editor.

## Compiler and cache

The new compiler entrypoint in `SdfWgsl` shares the existing typed MathNode emitter and
pure mathematical WGSL library with the surface renderer. Screen has its own coordinate
context and preserves definedness independently of color. Numeric coefficients and
bounds become storage-buffer parameters. Generated WGSL is the exact pipeline cache
key: numeric edits reuse a pipeline, structural edits select a different one, and every
submission rereads parameters. Nothing relies on a mutable field pointer as an
invalidation proof. Driver objects and pooled buffer slices are named Kernel state.

AST traversal/lowering is currently performed each active frame; pipeline compilation
is cached, but CPU expression lowering and small GPU uploads still have optimization
work ahead. Cache resources are reclaimed on renderer shutdown, matching the existing
renderer cache lifecycle. Keep any future memoization content-sensitive and declare its
invalidation in the derived-state ledger.

Unsupported world-dependent guards, calls, folds, stochastic draws, unknown operations,
wrong result types, and unbound variables refuse. Pure `whereLEZero` region selectors
are supported. The OpenGL backend explicitly refuses direct fields; it does not fabricate
a texture or approximate the form. Do not change these refusals into silent substitutions.

## Verification

Run after building `earthcall_webgpu`:

```sh
python3 scratch/probes/direct_screen_form_probe.py
```

The script links the witness against the actual production app objects with the entrypoint
replaced, in an isolated temporary first-seed root. It exercises independent CPU and
native GPU paths, every gradient sample, a single physical pixel, interval endpoint
inclusion, opacity, field edits through real authored Laws, typed serialization, temporal
admission, source withdrawal, and explicit refusals. It separately boots the actual
Engine, applies a Law authored by its fixture Person, captures its viewport, and checks
that `Engine::tick` publishes direct-output observations. The fixture author is reported
in `engine-screen-witness.json`; no existing Person or inhabited save is modified.

Native execution passed on 2026-10-04: the 2560 × 1440 production capture matched all
3,686,400 pixels with zero byte error, and the existing shader parameter-refresh
regression passed. See [the audit and retained artifacts](../../../../../audits/DIRECT_SCREEN_FORMS_NATIVE_VERIFICATION_2026-10-04.md).
Full-suite and Person acceptance remain separate from this focused native witness.

## Remaining work

- Seven gaps met while painting with a 96-mark `VectorField`, among them `Let` lowered as
  repeated text and a shader error that aborts the process: [the list](../../../../../plans/AMS_RUNG_0_LIVING_INK_PLAN_2026-10-17.md#gaps-in-the-general-architecture-found-and-not-patched).
- Authored correspondences among substrate references, process results and independent
  pixel/region identity; general locator, remapping and continuity policies remain to
  be specified under [Zach's pixel doctrine](../../../../../architecture/ontology/PIXEL_SUBSTRATE_PROCESS_AND_AUTHORED_IDENTITY.md).
- CLI field/selector construction is implemented below; interactive editing and Person acceptance remain open.
- Authored composition, placement relative to other manifestations, and multi-Person
  visibility/authority semantics before introducing additional direct output sources.
- Person acceptance of the named-region observation/source-editing rung below, plus
  interactive elevation and live projected addressing beyond explicit snapshots.
- Content-sensitive CPU lowering and unchanged-parameter upload elimination.
- Shared generic GPU lowering of world-dependent calls/folds, when their semantics are
  explicitly admitted, and further non-WebGPU backend support.

Person checks: [Person Verification List](../../../For%20Zach/Person%20Verification%20List.md).

## CLI field and selector authoring — 2026-10-06

Zach requested the missing Metalaw-driven sentence layer and “super cool 2D wizardry.” Nested value Lexemes now use the existing compiler seam with `slot = value`. Compiler output is a single `value`, `literal`, or `math` envelope, with ordinary authored template substitution. `$(…)` is structural quotation of existing OntoMath mathematics; coordinate words carry authored `sentence.math` data. No Screen-specific parser branch, visual class, action kind, or region enum was added.

`VectorField`, `ScalarField`, and `Piece`, fifteen general mathematical operations, Component, four transcendental-factor constructors, and nine coordinate Lexemes are seeded with their corresponding meanings. Parameterized value lowering lives in 23 enabled compiler Metalaws; constructor meanings and coordinate meanings are disabled value Laws. Two further resolver Metalaws preserve the existing `y`/yes shorthand while reading `y` as the vertical coordinate in quoted mathematics. Preview supplies structural placeholders without executing any compiler; missing/conflicting compilers, unused arguments, and statically wrong result types refuse. Quoted live property captures refuse; explicitly admitted coordinate names remain the channel's contract.

The [CLI guide](../../../../../architecture/law/LAW_AUTHORING_CLI_GUIDE.md#5a-direct-2d-screen-forms--fields-written-in-the-cli) documents the surface. [Gold Pixel](../../../../../../examples/law_line_screen_pixel.txt) selects one physical pixel. [Luminous Lens](../../../../../../examples/law_line_screen_lens.txt) composes a blue disc, gradient, cyan/gold rings, diamond, and four stars with an explicitly authored time/Flow Law. [Clear Direct Screen](../../../../../../examples/law_line_screen_clear.txt) withdraws channel output. Stop Lens Time separately; saving initialization Laws preserves the intended restart behavior.

The shared seed appends **32 Lexemes, 32 denotes Relations, and 57 Law refs** to `saves/zones/LawLine/zone.ecform`, creates only missing Law files under `saves/laws/`, and preserves existing root bytes. Zach's existing keyed identity is the recorded human author; Codex is the injector. Backup: `scratch/backups/law-line/LawLine-zone-before-law-line-patch-20261006-181244.ecform`. A second seed run leaves the native Zone bytes identical. This is an authorized vocabulary/Metalaw bootstrap; it does not install the Lens or overwrite Person-authored programs.

Verification and native capture are recorded in [the audit](../../../../../audits/LAW_LINE_DIRECT_SCREEN_AUTHORING_2026-10-06.md). Remaining: actual Person unlock/typing, appearance, resize, stopping, and save/restart acceptance; multi-source composition/authority and other backends remain outside this rung.

## Named regions and completed viewport observations — 2026-10-07

Zach selected the earlier explanation's unfinished direct projection/addressing layer and asked to implement it through the Law Line Metalaw architecture. This rung supplies authored named region records (`color` VectorField, `selector` ScalarField), explicit output binding, checked granular canonical field paths, bounded actual framebuffer sensing, and ordinary Laws carrying observations onto their bearer. No new visual class, category enum, action opcode or parser verb is introduced.

`ScreenRegion`, `ScreenSample`, and `ScreenSampleAtTime` are three authored value constructors and three compiler Metalaws. The maintained one-line programs are [creation and observation](../../../../../../examples/law_line_screen_region.txt) and [cyan recolouring and resampling](../../../../../../examples/law_line_screen_region_edit.txt). The [CLI guide](../../../../../architecture/law/LAW_AUTHORING_CLI_GUIDE.md#5b-a-named-displayed-region-its-source-and-its-sensed-pixels) gives the request contract, coordinate/definedness rules and exact field path.

`ScreenChannel::senseOutput` runs after the completed viewport pass and before the Dear ImGui overlay. It resolves a qualified region selector afresh, recomputes membership, and reads the renderer's actual RGBA8 bytes. A request token is one capture attempt; success/refusal replaces the read-only observation and announces `sample.result`. Source/selector edits require a new token for a new observation. Sample membership has no retained cache; recorded selector/frame/dimensions prevent an old result masquerading as a current projection.

The edit destination is explicitly the region's authored source. Final composited pixels are observed, but do not identify which source to mutate. Region selector and colour support remain separately authored mathematics. This is an explicit snapshot/source-binding rung, not a universal automatic pixel l-value or inverse compositor. The old Object texture projection/cache remains a separate existing modality surface; this work does not declare its invalidation debt resolved. Multi-source/Person composition, authorial arbitration, interactive selection and live projected addressing remain open.

Seed patch: `saves/zones/LawLine/zone.ecform` received three Lexemes, three denotes Relations and six Law references; the six new Law roots are under `saves/laws/law-line-{value-constructor,compile-value}-{screenregion,screensample,screensampleattime}/law.json`. Existing native Zone bytes are preserved by the targeted append patch; backup is `scratch/backups/law-line/LawLine-zone-before-law-line-patch-20261007-183800.ecform`. New Laws record Zach's existing keyed DID as author, with Codex / GPT-6.1 Sol / session `01a10992-828e-7e80-890c-c64b09141e18` as injector. No demonstration regions or Persons were injected into an inhabited world.

Verification: eight focused suites passed; the final Law Line regression passed **231/231** checks. Native 2560×1440 Engine/Terminal/WebGPU captures verify **481** gold and cyan samples with **zero** same-frame RGBA byte error, Person-owned direct output, detached observation copies, budget refusal and repeated clearing. Reseeding is byte-identical; backup comparison verifies insertion-only preservation of the old authored graph.

Verification and remaining acceptance: [region audit](../../../../../audits/LAW_LINE_SCREEN_REGIONS_2026-10-07.md), [Person checks](../../../For%20Zach/Person%20Verification%20List.md). The runtime probe uses an isolated first seed and public identity/presence test seam; it is not a human key-unlock witness.

*Codex / GPT-6.1 Sol / session `01a10992-828e-7e80-890c-c64b09141e18` / 2026-10-07 18:54 PDT.*

*Codex / GPT-6.1 Sol / session `01a10992-828e-7e80-890c-c64b09141e18` / 2026-10-06 18:22 PDT.*

## Singular bearers and agent authoring route — 2026-10-17

**Human direction.** Zach asked whether this is merely the raw ability to author pixels
or whether Singulars can carry OntoMath pixel-region/pixel/color Properties, and asked
that the robot-facing documents stop leading agents into 2D ShapeKind primitives.
The answer is the existing Singular-borne field/record route, with explicit limits.
This pass changes guidance, not renderer semantics or authored saves.

| Question | Implemented route and boundary |
| --- | --- |
| Can a Singular carry the form? | Yes: ordinary authored typed fields/records on an addressable bearer; `output.colorPath` resolves its VectorField afresh. The bearer need not supply Object geometry. |
| Can the region have mathematical bounds? | Yes: drawn support is the color Piece's scalar `where` expression ≤ 0 plus any interval; named `region.selector` separately selects observed samples by ScalarField value ≤ 0. Matching sets require matching authored mathematics. This is not universal Property-constraint machinery. |
| Can one physical pixel have color? | Yes: a mathematical region can isolate one pixel centre, and the VectorField supplies its RGB. A sample is not automatically allocated as a being or a writable framebuffer cell. |
| Can Laws edit and derive Properties? | Yes: existing AddProperty/Set/Map and checked canonical field paths edit source values; a new-token ScreenSample senses completed viewport pixels, which Laws can carry/derive onto a bearer. Old observations retain their original frame/selector. |
| Does ScreenRegion create a Singular? | No: it is an authored constructor for a PropertyDict. A region with independent identity uses an appropriately authored existing concrete kind plus Properties and Relations through the common creation route. |
| Do all region-bearing Singulars render automatically? | No: bind the source explicitly; current Screen admits one composed color field with optional opacity/time. Multi-source ordering, visibility and authority are unfinished. |

**Agent route:** begin at [app guide §5.1](../../../../../architecture/Design/Building%202D%20and%203D%20Apps%20with%20Earthcall%20Guide.md#51-start-with-a-singular-and-its-mathematical-form)
and [CLI §5b](../../../../../architecture/law/LAW_AUTHORING_CLI_GUIDE.md#5b-a-named-displayed-region-its-source-and-its-sensed-pixels).
Reuse [region creation/read](../../../../../../examples/law_line_screen_region.txt) and
[source editing](../../../../../../examples/law_line_screen_region_edit.txt); the public
example uses Screen as bearer, and the CLI explains a Person-borne source. Do not
invent a Pixel/Region class or enum, create a private renderer callback, or require a
ShapeKind rectangle simply to manifest a field. Existing surface texture paint and
legacy Object hit-testing/text remain separate supported consumers. Direct controls
use authored pointer-region mathematics; they do not acquire `object-clicked` merely
by bearing a field. The specific [pixel-art atelier](../Law_Line_Pixel_Art_Editor/Law_Line_Pixel_Art_Editor.md)
already demonstrates authored interaction, without completing every selection/editing workflow.

**Evidence classification.** Current source inspection follows
`scripts/seed_law_line.py`'s dictionary constructor, Screen's qualified field and
selector resolution, the LawLine region/edit assertions, and the native fixture's
Person-borne source. The [October 7 native audit](../../../../../audits/LAW_LINE_SCREEN_REGIONS_2026-10-07.md)
records decoded gold/cyan region captures, Person-borne color and a single physical
pixel; those remain dated witnesses, not a fresh October 17 GPU or whole-suite result.
Documentation checks passed for 24 added local links/anchors and Markdown code fences;
AGENTS.md remains 199 lines, and `git diff --check` passes. Existing Person checks
remain open; no new controls, beings or live-save edits are introduced.

*Codex / GPT-6.1 Sol / session `01a10a2b-a247-7c11-9d5f-7a8b89df6cfc` /
2026-10-17T16:18:23-07:00; Zach originated the question and agent-guidance commission.*

### Follow-up: property-only bearer pipeline verified natively

Zach explicitly required proof with a base Singular/Object, adding only Properties
without any ShapeKind specification. The production CLI/Engine witness now has
`--property-bearers`: an existing non-Object concrete Singular and a plain Object use
the Singular interface, with only one added color/selector region record each.
Neither is admitted as a geometric render carrier. Six native 2560×1440 captures
cover disconnected bounds, per-pixel color, canonical color edits and single-pixel
replacement; all 22,118,400 RGB pixels match with zero byte error, also verified by an
independent image decoder. Output withdrawal passes. The existing renderer required
no changes. [Audit and reproducible commands](../../../../../audits/SINGULAR_SCREEN_PROPERTY_PIPELINE_2026-10-17.md).

`Singular` itself is abstract; the non-Object fixture uses the existing Lexeme kind,
and the plain Object's unused constructor geometry remains legacy state. The proof is
that **no shape/material authoring or geometry rendering is needed by this path**,
not that every historical Object field has been removed. Source identity is fixture
setup, with fields authored by real Terminal→Metalaw→Law execution. It does not prove
the birth/restart of every possible concrete Singular or automatic composition.

*Codex / GPT-6.1 Sol / session `01a10a2b-a247-7c11-9d5f-7a8b89df6cfc` /
2026-10-17T16:27:11-07:00; extends Zach's required property-only pipeline check.*

## Canonization of coexisting pixel perspectives — 2026-10-17

After the property-only pipeline proof, Zach distinguished three ways to conceive the
same pixel/region: raw substrate with Properties; the process-oriented result of an
act by authored Laws or external First Movers; and an authored identity vessel carrying
its machine-addressable substrate reference and other pixel characteristics as
Properties. His governing point is freedom to move between these representations and
“hold them all together,” rather than binding Earthcall to one exclusive view. Zach
then explicitly requested canonization in the docs.

The architectural doctrine is [Pixels: substrate, process, and authored identity](../../../../../architecture/ontology/PIXEL_SUBSTRATE_PROCESS_AND_AUTHORED_IDENTITY.md).
Zach originates the three perspectives and their fluid coexistence; Codex formalizes
their distinctions and correspondence obligations. Agent entrypoints, the compass,
app guide and OntoMath route to it. The app guide's granularity ladder now explicitly
denotes neither mandatory stages nor exclusive ontologies.

This is a documentation-only doctrine pass, not implementation of universal substrate
locators, remapping, action-to-sample provenance or automatic representation conversion.
Those open correspondences are tracked above. Existing native witnesses and Person
checks retain their scopes; no new control, save or visible runtime behavior is added.

Structural checks passed: 19 added local links/anchors, Markdown fences, append-only
Intercom preservation and `git diff --check`; AGENTS.md remains 199 lines. Runtime
tests were not rerun for this doctrine-only change.

*Codex / GPT-6.1 Sol / session `01a10a2b-a247-7c11-9d5f-7a8b89df6cfc` /
2026-10-17T16:41:45-07:00; canonized at Zach's explicit request.*

## A Vector clamped between Scalar limits — 2026-12-31

Zach reported (observed 2026-12-24) that a Screen colour using `Clamp(Vector, Scalar, Scalar)`,
which OntoMath admits, aborted the process: WGSL's `clamp` needs three arguments of one type.
`SdfWgsl.cpp` now splats a scalar limit whenever the clamped value is a vector, in both emitters:
`emitMathNode` (every expression channel) and `emitMathNodeGrad` (the analytic SDF gradient, which
had treated every Clamp as scalar). Operand kinds come from `emitsVector`, which asks `MathNode::typeOf`
with the emitter's own names, Let bindings and Bind values; `Pow` now shares it. There is no GLSL
lowering of MathNode to repair, and CPU evaluation already splatted. Op numbers are unchanged.

`webgpu_vector_clamp_test` judges the text and compares pixels with CPU evaluation; the previous
emitter aborts in it. Executed on lavapipe, not yet on Metal.

Open: `typeOf` admits a Scalar value with a Vector limit. The CPU evaluator answers nothing for it,
and the expression emitter still writes the mismatched call, so it should be refused at type admission.

*Claude Code / Claude Opus 5.6 / session `session_01XS3MrX9pQkQ4KDoXeLt4r5` / 2026-12-31T02:32:53Z.*
