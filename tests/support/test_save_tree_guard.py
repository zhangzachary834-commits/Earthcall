"""Crash witnesses for the real C++ save guard and its supervising runner.

Only SaveSystem's two process-global root accessors are stubbed: the exact
production test guard performs all copies, mutations and restoration on disk.
"""
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest

REPO = Path(__file__).resolve().parents[2]
RUNNER = REPO / "tests/support/run_guarded_test.py"
HELPER = r'''
#include "support/save_tree_guard.hpp"
#include <csignal>
#include <iostream>
#include <thread>
#include <sys/stat.h>
namespace SaveSystem {
std::string testRoot;
void setSaveRoot(const std::string& value) { testRoot = value; }
std::string saveRoot() { return testRoot; }
}
int main(int argc, char** argv) {
    const std::string mode = argv[1];
    const std::filesystem::path root = argv[2];
    SaveSystem::setSaveRoot(root.string());
    try {
        if (mode == "copy-error") ::mkfifo((root / "pipe").c_str(), 0600);
        TestSupport::RealSaveTreeGuard guard(TestSupport::GuardCurrentRoot);
        std::filesystem::remove_all(root / "future");
        std::filesystem::remove(root / "dangling");
        std::ofstream(root / "state") << "mutated";
        std::ofstream(root / "new-entry") << "temporary";
        if (mode == "abort") std::abort();
        if (mode == "kill") std::raise(SIGKILL);
        if (mode == "exception") throw std::runtime_error("test exception");
        if (mode == "wait") std::this_thread::sleep_for(std::chrono::seconds(20));
        if (mode == "missing-snapshot") {
            std::filesystem::remove(guard.backup / "state");
            std::abort();
        }
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 2;
    }
}
'''


@unittest.skipUnless(os.name == "posix", "POSIX supervisor")
class SaveGuardTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.build = tempfile.TemporaryDirectory(prefix="earthcall-guard-witness-")
        source = Path(cls.build.name) / "helper.cpp"
        source.write_text(HELPER)
        cls.helper = Path(cls.build.name) / "helper"
        subprocess.run([os.environ.get("CXX", "c++"), "-std=c++17", "-pthread",
                        "-I" + str(REPO / "src"), "-I" + str(REPO / "tests"),
                        str(source), "-o", str(cls.helper)], check=True)

    @classmethod
    def tearDownClass(cls):
        cls.build.cleanup()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="earthcall-guard-fixture-")
        self.base = Path(self.tmp.name)
        self.root = self.base / "saves"
        (self.root / "future").mkdir(parents=True)
        (self.root / "future" / "data").write_bytes(b"future category bytes\x00")
        (self.root / "state").write_text("original")
        (self.root / "dangling").symlink_to("absent")
        self.state = self.base / "supervisor"
        self.env = dict(os.environ, EARTHCALL_SAVE_GUARD_STATE=str(self.state))
        self.env.pop("EARTHCALL_SAVE_GUARD_SESSION", None)

    def tearDown(self):
        self.tmp.cleanup()

    def command(self, mode, timeout=5):
        return [sys.executable, str(RUNNER), "--timeout", str(timeout),
                str(self.helper), mode, str(self.root)]

    def run_mode(self, mode, timeout=5):
        return subprocess.run(self.command(mode, timeout), env=self.env,
                              capture_output=True, text=True, timeout=15)

    def assert_restored(self):
        self.assertEqual((self.root / "state").read_text(), "original")
        self.assertEqual((self.root / "future" / "data").read_bytes(), b"future category bytes\x00")
        self.assertEqual(os.readlink(self.root / "dangling"), "absent")
        self.assertFalse((self.root / "new-entry").exists())
        self.assertEqual([p for p in self.state.iterdir() if p.is_dir()], [])

    def test_normal_exit(self):
        self.assertEqual(self.run_mode("normal").returncode, 0)
        self.assert_restored()

    def test_cpp_exception(self):
        self.assertEqual(self.run_mode("exception").returncode, 2)
        self.assert_restored()

    def test_assertion_abort(self):
        self.assertEqual(self.run_mode("abort").returncode, 128 + signal.SIGABRT)
        self.assert_restored()

    def test_child_sigkill(self):
        self.assertEqual(self.run_mode("kill").returncode, 128 + signal.SIGKILL)
        self.assert_restored()

    def test_timeout(self):
        self.assertEqual(self.run_mode("wait", timeout=0.25).returncode, 124)
        self.assert_restored()

    def test_supervisor_sigterm(self):
        process = subprocess.Popen(self.command("wait"), env=self.env,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            deadline = time.monotonic() + 5
            while not (self.root / "new-entry").exists():
                if time.monotonic() > deadline:
                    self.fail("child did not reach mutation")
                time.sleep(0.01)
            process.terminate()
            process.communicate(timeout=5)
            self.assertEqual(process.returncode, 130)
            self.assert_restored()
        finally:
            if process.poll() is None:
                process.kill()
                process.communicate()

    def test_partial_constructor_failure(self):
        result = self.run_mode("copy-error")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertTrue((self.root / "pipe").exists())
        self.assert_restored()

    def test_unsupervised_refuses_before_mutation(self):
        result = subprocess.run([str(self.helper), "normal", str(self.root)],
                                env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("requires CTest", result.stderr)
        self.assertEqual((self.root / "state").read_text(), "original")

    def test_old_binary_refuses_before_launch(self):
        result = subprocess.run([sys.executable, str(RUNNER), "/usr/bin/true"],
                                env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("rebuild its target first", result.stderr)
        self.assertFalse(self.state.exists())

    def test_incomplete_recovery_refuses_next_run(self):
        result = self.run_mode("missing-snapshot")
        self.assertEqual(result.returncode, 1)
        self.assertIn("incomplete snapshot", result.stderr)
        self.assertEqual((self.root / "state").read_text(), "mutated")
        result = self.run_mode("normal")
        self.assertEqual(result.returncode, 1)
        self.assertIn("unfinished save-guard recovery", result.stderr)
        self.assertEqual((self.root / "state").read_text(), "mutated")

    def test_repeated_aborts_leave_no_snapshots(self):
        for _ in range(4):
            self.assertEqual(self.run_mode("abort").returncode, 128 + signal.SIGABRT)
            self.assert_restored()

    def test_parallel_runners_wait_before_snapshotting(self):
        first = subprocess.Popen(self.command("wait", timeout=0.5), env=self.env,
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        second = None
        try:
            deadline = time.monotonic() + 5
            while not (self.root / "new-entry").exists():
                if time.monotonic() > deadline:
                    self.fail("first child did not reach mutation")
                time.sleep(0.01)
            second = subprocess.Popen(self.command("normal"), env=self.env,
                                      stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            time.sleep(0.05)
            self.assertIsNone(second.poll())
            self.assertEqual(len([p for p in self.state.iterdir() if p.is_dir()]), 1)
            first.communicate(timeout=5)
            second.communicate(timeout=5)
            self.assertEqual(first.returncode, 124)
            self.assertEqual(second.returncode, 0)
            self.assert_restored()
        finally:
            for process in (first, second):
                if process is not None and process.poll() is None:
                    process.terminate()
                    process.communicate(timeout=5)


if __name__ == "__main__":
    unittest.main()
