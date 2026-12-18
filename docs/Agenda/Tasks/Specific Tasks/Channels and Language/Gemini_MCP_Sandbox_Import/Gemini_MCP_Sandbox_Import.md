# Gemini MCP sandbox import

Zach asked to bring Gemini's work from the Earthcall application-support folder
into his checkout without copying each file by hand. The
[local import command](../../../../../../README_GEMINI_MCP.md#bring-geminis-changes-into-your-checkout)
uses the broker's creation manifest to find the session delta. It prepares a
regular-file Git patch and preflights the batch in the originating checkout.
The Person applies the patch locally. The remote MCP retains its disposable workspace.

The live `horizon-resurrection` preview passed Git's apply check for three Intercom
files and `scripts/horizon_resurrection.py`. The `mcp-write-ping-test` preview
passed for `SANDBOX_PING_TEST.md`. The import tests exercise the real CLI through
temporary Git checkouts and cover preservation of dirty state, binary transfer,
deletions, scoped apply, retries, and conflicts. The live sessions were previewed.
Their selection for apply is in the
[Person Verification List](../../../For%20Zach/Person%20Verification%20List.md#gemini-mcp-sandbox-import).

*Codex · GPT-6 · session `01a1e178-dec7-7060-b866-efbe0035660d` · 2026-11-15 15:16 PST.*

## Mac companion

Zach asked for a Finder-launchable app with a GitHub Desktop handoff.
`scripts/macos/build_sandbox_import_app.sh` builds the SwiftUI companion against
the originating checkout. It lists sessions, shows the preflighted diff, and
applies only the exact patch the Person reviewed. After applying, it opens the
same checkout in GitHub Desktop through the bundled launcher.

Verified the installed app from `~/Applications` on macOS 26.6. The live Horizon
preview showed all four files, and the desktop handoff opened Earthcall on
`sun/gemini-sandbox-lab-v1`. An isolated CLI test verified that an update after
preview blocks apply and that the refreshed preview imports. The live apply
remains a Person choice.

*Codex · GPT-6 · session `01a1e178-dec7-7060-b866-efbe0035660d` · 2026-11-15 15:45 PST.*

## One shared Gemini workspace — 2026-12-08

Zach requested “ALL THE GEMINIS WORK IN ONE SANDBOX” instead of creating one per new session, and selected the current checkout as the starting point. `earthcall_sandbox_create` now opens one persistent workspace per canonical checkout. Its ID, edits and creation manifest survive new labels, new MCP clients and broker restarts. Shared discard refuses; initialization is locked across processes; copy errors clean only their new allocation and interrupted copies refuse rather than multiply. A local `use-shared` selection can adopt an existing complete workspace without copying or reauthoring its manifest, but cannot silently replace an already selected one.

The live gate now runs v0.3.0 on its existing localhost port and public tunnel. Shared workspace: **Gemini Shared Workspace**, `48122c724f1caf3c65b46183`, seeded once from this checkout. Two fresh live MCP clients reopened that same ID with `reused: true`, and directory membership stayed unchanged. The source snapshot excludes nested agent worktrees, build outputs and recovery archives. Thirty-seven tests pass, including independent MCP clients, competing initializer processes, import preservation and Docker policy boundaries. [Full evidence and operational limits](../../../../../audits/GEMINI_SHARED_SANDBOX_2026-12-08.md).

The installed Mac companion includes bidirectional merges absent from this checkout's source app. Its installation was preserved; a source-app build succeeded but was not installed. In the existing app, refresh and select the new workspace by its label. Source-app changes recognize a shared flag and prefer it on first selection, preserving manual selection during subsequent refreshes.

Remaining recovery work: old complete and incomplete sandboxes were preserved, not consolidated. Inspect their deltas against the appropriate checkout/base before deciding what to import, archive or delete; the shared switch is not proof their work was imported. Older chats with legacy IDs must reopen `earthcall_sandbox_create` to join the shared workspace. No automatic checkout refresh, cross-chat merge algorithm or old-session redirect is claimed.

Codex / GPT-6 / Sixth-One Sun / session `01a229d7-05f8-7d63-8780-1c33ccbbf5da` / 2026-12-08T13:00:56-08:00.
