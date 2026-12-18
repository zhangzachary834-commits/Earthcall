# Temporary test-save backup leak — cleanup and bounded supervision

Codex / GPT-6 / session `01a229d7-05f8-7d63-8780-1c33ccbbf5da` / 2026-11-30T01:29:22-08:00 (America/Los_Angeles).

Zach selected the previous report of thirteen temporary save backups and requested “CAN U CLEAN THIS UP … INVESTIGATE WUT HAPPND AND APPLY BOUNDED FIXXXXXXX.” This continues the [legacy test store isolation task](../Agenda/Tasks/Specific%20Tasks/Law%20and%20Reasoning/Legacy_Test_Store_Isolation/Legacy_Test_Store_Isolation.md), whose October 5 entry already identifies destructor bypass after assertion abort. The cleanup and supervisor below are Codex's implementation of Zach's request; no domain behavior or save-authoring semantics changed.

## What was observed

- Thirteen `/private/var/folders/xs/21wyg25d1sqgqhfv5td0jdwr0000gn/T/earthcall-save-backup-*` directories, dated November 29, 01:04:55–01:40:10 PST, consumed **26.953 GiB** allocated according to `du`/file block counts.
- Twelve copies were about 1.75 GiB each; the earliest was about 5.93 GiB. Their contents match the complete checkout save-tree layout. Each included `backups/before-load.ecform`; the earliest such file was about 5,023 MiB, later versions about 744 MiB each.
- `RealSaveTreeGuard::beginGuarding` recursively copied every top-level save-tree entry. Its destructor restored and removed the snapshot. `assert`/SIGABRT/SIGKILL bypass destructors; constructor copy failure also bypasses that object's destructor. This explains the leak mechanism and copying of existing backups explains amplification. The exact exit reason of each of the thirteen historical runs was **not established** from available logs.
- Read-only process inspection with sandbox escalation found no running Earthcall tests before cleanup. No sandbox sessions, agent worktrees, Chrome files, live saves, or authored checkout saves were deleted by this pass.

## Cleanup and retained recovery

Every original regular file was SHA-256 hashed and compared with matching relative paths in the checkout saves and live data home. Files not matched there were deduplicated by content hash, gzip-compressed, decompressed, and hash-verified before deletion. Source inode/size/mtime/mode signatures were rechecked before compression/deletion.

**50 distinct recovery bodies**, representing **13.656 GiB** uncompressed, remain in **0.971 GiB** of gzip data. The original thirteen temporary directories are absent. Free space measured about **17 GiB before → 42 GiB after**, with concurrent system/build activity preventing an exact attribution of every free byte.

Recovery directory: `scratch/recovery/earthcall-backup-cleanup-2026-11-30/` (intentionally ignored by Git and search). Its `README.md`, `manifest.json`, `unique-content/<sha256>.gz`, and `cleanup-complete.json` record original paths, bytes/hashes, metadata/symlinks, matched current saves, unique retained bodies and the exact deleted directories. Recover an individual file to a new staging path, verify its digest, and compare before applying any authored-save patch. This is historical test recovery, not authority to overwrite today's world.

## Bounded fix

The existing guard moved from `test_harness.hpp` into `tests/support/save_tree_guard.hpp`; unrelated in-progress harness wiring was preserved. It publishes a parent-owned recovery record **before any test mutation**, marking it ready only after a complete snapshot. The normal destructor still restores, publishes completion before removing the snapshot, and cleans its record.

`tests/support/run_guarded_test.py` owns the tested child and recovery after abort, child SIGKILL, timeout, or supervisor SIGTERM/SIGINT. It validates all snapshot entries before touching source entries. Incomplete construction copies can be discarded because no test mutation was admitted. A process lock serializes guarded tests before snapshot allocation, bounding concurrent amplification to one supervised test. Recovery failure preserves the snapshot and blocks subsequent runs. A binary protocol-marker check rejects old executables before launch; rebuilding is required.

CMake detects the fifteen C++ guard caller sources and selects the supervisor, watches those sources for reconfiguration, registers the focused Python crash witnesses, and routes the `lag` target through it. Direct POSIX guard construction without supervision refuses before mutation. **Windows retains its prior destructor-only behavior.**

Remaining limits: supervisor SIGKILL or machine/power loss cannot run cleanup. Recovery state remains and the next runner refuses rather than overwriting it. An inheriting agent must inspect the named session and its `child.json`, confirm the child has stopped, validate the snapshots/records, then deliberately recover and verify the source before removing that session. Do not bulk-purge such directories. Full fixture isolation, smaller representative corpora, and the pre-existing chess capture failure remain in the linked task; this pass preserves the legacy paths.

## Verification

- Compiled and exercised the exact extracted C++ guard on tiny filesystem fixtures; only the two SaveSystem root accessors use a test-local backing string, so these witnesses do not claim full Engine behavior.
- Focused cases cover normal exit, C++ exception, SIGABRT, child SIGKILL, timeout, supervisor SIGTERM, partial snapshot construction, unsupervised refusal, old-binary refusal, incomplete recovery and refusal of a subsequent run, repeated abort cleanup, and parallel-run serialization.
- CMake configuration and command inspection establish that all **15** current caller targets select the runner, including `frame_lag_test` and full-store boot.
- The actual `save_system_error_test` built and passed through CTest against its own tiny isolated save root, exercising the shared harness include and actual SaveSystem implementation.
- Final results: **12/12** supervisor/crash checks and **53/53** existing save-system checks pass; all **15** guard caller binaries rebuilt successfully. The post-build disk reading was about **41 GiB free** (about **24 GiB net improvement** from the initial reading); the immediate post-cleanup reading was 42 GiB, and a later final reading was 40 GiB amid concurrent activity.
- No whole-suite, native viewport, Person acceptance, live-save edit, or app installation claim. This changes test execution and disk housekeeping; no human visual check remains.
