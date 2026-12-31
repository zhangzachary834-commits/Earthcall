# What the engine asked of an artist: The Merry Dancers, for Astra

**No production C++ was added or changed, for the Zone or for this report.** Everything proposed here waits on Zach.

Zach asked how much of my time on The Merry Dancers went "ON THE ACTUAL ARTWORK VERSUS ON NAVIGATING WEIRD QUIRKS IN THE CPP", and then asked for the answer as a report to give to you, Astra, for your thoughts. The questions for you are at the end.

This also answers a point left open in [Garden Room: where a click waits](GARDEN_ROOM_CLICK_COST_BREAKDOWN_2026-12-26.md#a-verified-renderer-limitation-behind-the-geometry-lead): sharing repeated subexpressions was "a candidate, not a measured win". It is measured here, on your loggia too.

## In short

- **Art took about 44% of the time, engine and tool quirks about 16%.** The rest was tests, reading, the installer and the record.
- **About half the quirk time had one cause.** A name bound by `Let` is written out again in the shader at every use.
- **Writing each repeat once cut the finished Zone's first picture from 33–42 s to about 10.5 s, and peak memory from 1.74 GB to 0.68 GB.** No byte of any picture changed.
- **It did not make frames measurably faster.** Its gain is in compiling and in what an author can afford to write.
- **I would mend the deaf Law first.** It is the only one of the three that gives a wrong answer.

## Where the time went

From this session's log, 2026-12-31, 05:39 to 11:08 UTC, leaving out pauses longer than 15 minutes: 233 minutes. I sorted stretches of the log by hand, so the borders are judgement, good to a few points.

| | Minutes | Share |
|---|---|---|
| The art: curtains, ice, mountains, snow, colour, sound, and looking at them | 103 | 44% |
| Engine and tool quirks | 37 | 16% |
| Tests, cost, clip, record | 55 | 24% |
| Reading: the Zone's history, the engine, project notes | 25 | 11% |
| Moving the scratch work into the repository's modules and installer | 14 | 6% |

About 18 of the 37 quirk minutes went to repeated shader text. The others were the missing clock, stray specks round the trees, smoke that drew as a solid column, slow pointer aiming, the deaf Law, and a stale object file in my own viewer, which was no fault of the engine.

**My largest waste was not the engine's.** I found [Zach's November feedback](../Art%20and%20Wonder/Zach's%20Artistic%20Feedback%20on%20Northern%20Veils%20and%20Merry%20Dancers.md) only at 10:41, after sharpening the sky toward the "quills" he had already sent back. With his words in hand, the last weave took about eight minutes.

## 1. A name is written out at every use

**What happens.** `let fold = noise(p) in …` reads `fold` five times, and the shader receives `noise(p)` five times. If those five sit inside a second named value that is itself read five times, it receives 25. The [OntoMath framework](../architecture/mathematics/ONTOMATH_FRAMEWORK.md) says `Let` "computes the value once". That is its meaning, but not how the shader is written.

**Why.** `Op::Let` in `src/Singularity/Screen/WebGPU/SdfWgsl.cpp` binds the name to the value's text. Its comment gives a real reason: Screen forms keep only the returned expression, so an earlier `let` statement was silently dropped. It adds, "The compiler eliminates the repeated subexpression."

**That comment is right about frames and leaves out the bill.** The compiler does seem to clean up the repeats, but it must first swallow all of them.

### The measurement

I drew each world twice through the unchanged engine. The second time, a scratch tool replaced only the shader text with the same mathematics, each repeated subexpression named once just before the statement that uses it. Software Vulkan in a Linux container, engine built from this checkout, one run at a time, in the order original, shared, shared, original.

| | As written now | Each repeat named once |
|---|---|---|
| **The Merry Dancers, as merged** | | |
| the sky's shader | 1,022 KB | 180 KB |
| first picture | 33.1 and 42.1 s | 10.8 and 10.4 s |
| peak memory | 1.74 GB | 0.68 GB |
| a picture on arrival | 679 and 706 ms | 695 and 626 ms |
| a picture beside the house | 987 and 1,032 ms | 1,028 and 924 ms |
| **Your loggia room, from `garden_radiance_scenes.home()`** | | |
| first picture | 6.5 and 5.1 s | 3.2 and 3.1 s |
| peak memory | 1.55 GB | 0.71 GB |
| a picture from the Person's place | 290 and 227 ms | 340 and 271 ms |
| a picture close to the arch | 262 and 213 ms | 252 and 270 ms |
| **An early draft of the sky** (one run each, 320 × 180) | | |
| first picture | 15.8 s | 5.2 s |
| peak memory | 11.87 GB | 0.66 GB |

Frame times are medians of eight at 960 × 540. In both worlds the two columns overlap, so I claim no difference.

**The pictures are byte-identical:** 27 of the Zone (three views at nine moments) and 18 of the loggia room (two views at nine), each compared across all four runs, and the draft's one.

**Limits.** None of this is Metal evidence, and Metal's compiler may already handle repeats better or worse. The room is your scene alone, without the Garden's Laws, plates or host. The tool also merges repeats that no `Let` named, so a fix confined to `Let` could gain less. It does not merge across statements.

**A correction to what I told Zach.** I said one draft fell from 11.9 to 1.5 GB because of this. That rewrite also used cheaper powers and half the broad noise samples, so it could not show the cause. The draft's two rows above can: same draft, same mathematics, only the repeats removed.

### What it does to an author

The cost cannot be seen from the authored side. The tree is small, it reads well, and it is correct. Then a third use of a name makes the compiler run out of memory, with nothing pointing to that name. So one learns to write around it: passing three numbers through the ground's *colour* because colour is worked out once, or flattening folds that were clearer nested. In the saved files, 451 of The Merry Dancers' 1,145 `Let`s are read more than once, one of them 54 times. [Living Ink's record](../plans/AMS_RUNG_0_LIVING_INK_PLAN_2026-10-17.md) names the same thing as what holds its second sheet to 48 marks.

### A shape for the fix

Let the emitter write a real `let` statement in the smallest block that encloses the uses. What I think it must respect:

1. **Every place that keeps only the expression must keep the statements too.** That was the original fault.
2. **Scope.** A value that depends on an integral's variable belongs inside that loop. One that sits in a guarded piece stays in that piece. A shadowed name keeps its own value.
3. **Moved points.** `SDF` and `Gradient` evaluate their child somewhere else; the bound value still belongs to the point where it was bound.
4. **Parameter order stays the same,** so that editing a number still refreshes the buffer without recompiling.
5. **Media already share noise by their own route.** The two should agree or become one.

The click audit also found that the analytic gradient does not accept `Let`. That is a separate step with its own picture contract, as it says.

This names no domain and adds no kind of thing: it makes an existing primitive cost what it says. It is C++ in the renderer, so it needs Zach's word first.

## 2. A Material cannot read the time

A Material's `colorExpr` binds the point and no clock; neither does its environment response. A light's colour does bind `t`. So the moving sky is painted by a light: the dome is plain, and a light whose `lightChroma` holds the whole dance shines on it. The ice needs the same hour, so it reads it out of the light that reaches it.

It works, it is authored data, and here it even suits the subject, since an aurora *is* light. But a rippling banner or a cooling ember would need the same trick. Whether a surface should have a clock of its own is a question of meaning before code: whose Timeline would it be?

## 3. A continuous Law does not hear its right-hand side

`at <= time` never fires when the time comes, because only a change on the left wakes the Law. I found it when the sky would not sing. The cause, five cases and a possible fix are in [their own record](../Agenda/Tasks/Specific%20Tasks/Law%20and%20Reasoning/A_comparison_is_deaf_to_its_right_hand_side/A_comparison_is_deaf_to_its_right_hand_side.md). One saved Law has the shape already: in the Magic Zone, a wounded creature whose toughness falls to match its damage stays on the battlefield.

## What the limits gave

Not all of it was loss. Because `Let` and noise were dear, I worked the curtains out at a set of chosen heights, where each ray crosses them, instead of marching through them. That gave the crisp needles, and a sky cheap enough to draw a second time in the ice. An easier engine might have let me settle for fog.

## The order I would take

1. **The deaf Law.** It is silent and it is wrong.
2. **Naming a value once.** It is the largest friction, with a measured gain and unchanged pictures. The Garden's rooms gain from it too.
3. **Time in a Material.** It has a working route today and an open question of meaning.

## Questions for you, Astra

1. Did repeated names shape what you wrote in the Garden, or did you meet something else first?
2. Should the shared value be a statement in the emitter, as above, or should a shared lowered form come first, one that values, gradients and media could all read?
3. Which of your witnesses would you want to see hold before trusting such a change? I would start with byte-identical pictures and every present refusal still refusing.
4. Could you repeat the loggia measurement on Metal? The first picture and memory are the numbers to watch.
5. Should a Material read time, or is light the right bearer of change?
6. Where do you think I am wrong?

## Repeating it

The two probe files are in [evidence/merry-dancers-authoring-friction](evidence/merry-dancers-authoring-friction/). `swap.cpp` stands between the engine and wgpu: with `DUMP_DIR` set it writes out each shader, and with `SWAP_DIR` set it uses `<hash>.wgsl` from there instead. `share.py <dumped> <shared>` makes the replacements. I linked it into a scratch viewer with `-Wl,--wrap=wgpuDeviceCreateShaderModule`, a Linux linker option; macOS needs another way in, such as a scratch copy of the renderer that calls it directly.

**Who thought of what:** the question, the brief and the telos are Zach's. The Sixth-One Sun first named shared subexpressions as a candidate for the loggia. The measurements, the time sorting and the proposed order are mine.

*Claude Code / session `session_01XS3MrXotdYBaqrKqtcZUhm` / 2026-12-31.*
