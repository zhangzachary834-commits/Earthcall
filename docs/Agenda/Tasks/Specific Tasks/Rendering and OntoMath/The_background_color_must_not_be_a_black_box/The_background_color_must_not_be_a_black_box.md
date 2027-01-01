# The background color must not be a black box

**Status:** ✅ done and verified  
**Section in the To-Do list:** Person-facing surface  
**Split out of `docs/Agenda/Tasks/To-do list.md` on 2026-09-02** by Claude Opus 5 (session `session_01GsrBySNw4oG1zof5AQ21KM`), per Zach's instruction that each To-Do bullet be one sentence linking to its own task document. **Content below is the original bullet, verbatim — nothing was summarized away.**

---

✅ **The background color must not be a black box** — done and verified (2026-08-31): Exposed `backgroundColor` on `ScreenChannel` (`src/Singularity/Screen/ScreenChannel.{hpp,cpp}`) as a governable, writable `glm::vec3` property with full PropertyPath support (including `.x`, `.y`, `.z` sub-paths); hooked `@screen-channel.backgroundColor` into `EngineRender.cpp` to drive the frame clear color in `currentRenderer().beginFrame()`; added live probe of `ScreenChannel` to `knownPathOptions()` in `LawGraphWindow.cpp` under "Channel — Screen"; verified in `tests/singularity/gpu_mastery_test.cpp`, `tests/singularity/channel_paths_test.cpp`, and `tests/singularity/no_black_box_test.cpp`.


---

## Each Zone authors its own (2026-12-24)

Zach: "MAKE THE DEFAULT COLOR AUTHORABLE", of "the default deep navy blue thing". Until now a Law could write the one colour behind every Zone, but no Zone could own a colour, and nothing saved it.

`view.background` is now an ordinary authored vec3 on the Zone itself. It persists with Save Zone, and leaving the Zone ends it. A Zone that says nothing shows `@screen-channel.backgroundColor`, which is still the navy (0.1, 0.1, 0.15) unless a Law changes it.

**One Zone.** Speak this in that Zone's Terminal, using the name you see, spaces and all:

```text
called "My Background" becomes true if name is "Law Line" then add property view.background to 0.9 0.5 0.3
```

A colour word such as `gold` works too. Save Zone keeps the colour and the Law; an unsaved Law is dropped when you leave the Zone, as any is.

**Every Zone that has no colour of its own.** `called "Everywhere" becomes true if is a Person then Set @screen-channel.backgroundColor to 0.05 0.3 0.3`. The channel is not saved, so this holds once the Zone keeping that Law has been entered in the current run.

**Back to the default.** `called "Undo" becomes true if name is "Law Line" then remove property view.background`. Delete the Law that gave the colour as well, or it gives it again on the next opening. For the same reason keep one colour Law in a Zone.

**The C++.** Two edits: `Rendering::authoredBackground` in `AuthoredView.hpp` and its one call in `EngineRender.cpp`. The property name and its type are fixed there; the value is data. It is on the Zone and not on the spatial root beside `view.farPlane` because a Law can choose a Zone by `name`, while the CLI cannot spell the root of a Zone whose name has a space in it.

**Checked.** `authored_background_test` (13), `law_line_zone_test` (268, including the sentence in `examples/law_line_zone_background.txt`), `authored_far_plane_test`, `gpu_mastery_test` and `law_line_test` pass. In the real Engine loop on software Vulkan, typed sentences changed the pixels of Law Line, new slate and Chess 3D, the other Zones visited stayed navy, and the colours returned after a save and a restart. Not run on Metal. The full suite was not run.

**Still open.** It is one flat colour. A background that is a field of view direction, so that a real sky needs no dome, is a larger step that Zach has not commissioned.

Claude Code / session `session_01XS3MrXotdYBaqrKqtcZUhm` / 2026-12-24.
