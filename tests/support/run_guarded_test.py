#!/usr/bin/env python3
"""Supervise legacy save-mutating tests; keep recovery outside the tested process."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile


def remove_entry(path):
    if path.is_symlink() or not path.is_dir():
        path.unlink(missing_ok=True)
    else:
        shutil.rmtree(path)


def recover(session):
    # Reverse construction order supports nested guards without losing the
    # outer pre-test state. Never scan or delete unrelated temp directories.
    for record in sorted(session.glob("earthcall-save-backup-*.json"),
                         key=lambda p: int(p.stem.rsplit("-", 1)[1]), reverse=True):
        data = json.loads(record.read_text())
        backup = session / data["backup"]
        if backup.parent != session or backup.is_symlink():
            raise RuntimeError(f"invalid backup path in {record}")
        if not data["ready"]:
            continue  # Incomplete construction or already-restored source.
        source = Path(data["source"])
        entries = data["entries"]
        if not source.is_absolute() or source == source.parent or source.is_symlink():
            raise RuntimeError(f"invalid source path in {record}")
        for name in entries:
            if not name or Path(name).name != name or name in (".", ".."):
                raise RuntimeError(f"invalid snapshot entry in {record}")
            if not os.path.lexists(backup / name):
                raise RuntimeError(f"incomplete snapshot: {backup / name}")
        # Validate the complete snapshot before touching any original entry.
        source.mkdir(parents=True, exist_ok=True)
        for target in source.iterdir():
            remove_entry(target)
        for name in entries:
            src, dst = backup / name, source / name
            if src.is_symlink():
                dst.symlink_to(os.readlink(src))
            elif src.is_dir():
                shutil.copytree(src, dst, symlinks=True)
            else:
                shutil.copy2(src, dst)
        # Retain a usable snapshot until every entry has been restored. Any
        # I/O failure leaves this whole session for deliberate recovery.
        data["ready"] = False
        pending = record.with_suffix(".pending")
        pending.write_text(json.dumps(data))
        pending.replace(record)
        print(f"[save guard] restored {source} after test termination", flush=True)


def stop_child(child):
    if child is not None and child.poll() is None:
        os.killpg(child.pid, signal.SIGKILL)
        child.wait()


def run(command, timeout, state):
    executable = shutil.which(command[0])
    marker = b"EARTHCALL_SAVE_GUARD_SESSION"
    supported = False
    if executable:
        with open(executable, "rb") as binary:
            tail = b""
            for chunk in iter(lambda: binary.read(1024 * 1024), b""):
                block = tail + chunk
                if marker in block:
                    supported = True
                    break
                tail = block[-len(marker):]
    if not supported:
        raise RuntimeError("test executable lacks supervised save-guard support; rebuild its target first")
    state.mkdir(parents=True, exist_ok=True)
    # One mutating test at a time, including tests launched outside CTest.
    # Lock acquisition precedes creation of snapshots, so waiters cost no GB.
    with (state / "lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        stale = [p for p in state.iterdir() if p.is_dir()]
        if stale:
            raise RuntimeError(f"unfinished save-guard recovery at {stale[0]}; "
                               "inspect it before running more mutating tests")
        session = Path(tempfile.mkdtemp(prefix="session-", dir=state))
        env = dict(os.environ, EARTHCALL_SAVE_GUARD_SESSION=str(session))
        child = None
        result = 1
        previous = {}

        def interrupted(signum, _frame):
            raise InterruptedError(f"supervisor received signal {signum}")

        try:
            for sig in (signal.SIGTERM, signal.SIGINT):
                previous[sig] = signal.signal(sig, interrupted)
            child = subprocess.Popen(command, env=env, start_new_session=True)
            (session / "child.json").write_text(json.dumps({"pid": child.pid, "command": command}))
            try:
                code = child.wait(timeout=timeout)
                result = code if code >= 0 else 128 - code
            except subprocess.TimeoutExpired:
                print(f"[save guard] test exceeded {timeout}s", file=sys.stderr)
                result = 124
        except InterruptedError as exc:
            print(f"[save guard] {exc}", file=sys.stderr)
            result = 130
        finally:
            # A second SIGTERM must not interrupt restoration. SIGKILL/power
            # loss cannot be handled: keep records, and refuse the next run.
            for sig in previous:
                signal.signal(sig, signal.SIG_IGN)
            try:
                stop_child(child)
                recover(session)
                shutil.rmtree(session)
            except Exception:
                print(f"[save guard] recovery retained at {session}", file=sys.stderr)
                raise
            finally:
                for sig, handler in previous.items():
                    signal.signal(sig, handler)
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeout", type=float, default=285)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if not args.command or args.timeout <= 0:
        parser.error("provide a positive timeout and a test executable")
    state = Path(os.environ.get("EARTHCALL_SAVE_GUARD_STATE",
                                str(Path(tempfile.gettempdir()) / f"earthcall-save-guards-{os.getuid()}"))).resolve()
    try:
        return run(args.command, args.timeout, state)
    except Exception as exc:
        print(f"[save guard] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
