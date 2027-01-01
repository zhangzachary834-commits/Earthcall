"""The one Garden Room is tended without losing anything. No engine, no window, and no room a Person uses.

    python3 -B tests/zones/garden_one_room_test.py

Claude Code / Claude Opus 5.6 / session 6c2bd01e-f5ce-44bb-8cec-0d52f456ffc2 / 2026-12-26.
"""
import os
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO/"scripts"))
import garden_continuity as room                        # noqa: E402
import garden_one_room as one                           # noqa: E402

STEP = "field-z1:" + "a"*64


def text(v):
    return dict(t="string", v=v)


def write_law(name, more=lambda root: None):
    def give(root):
        room.store(root/"laws"/name/"law.json", {"identifier": name})
        more(root)
    return one.Upgrade(name, "a test", lambda root: (root/"laws"/name/"law.json").is_file(), give)


def alter(change):
    def more(root):
        doc = room.load(root/"zones/Atelier/zone.json")
        change(doc["world"]["objects"])
        room.store(root/"zones/Atelier/zone.json", doc)
    return more


class OneRoom(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.top = Path(self.temp.name).resolve()
        self.old, self.new = self.top/"old/data", self.top/"new/data"
        self.new.parent.mkdir()
        for folder in ("zones/Atelier", "homes/House", "laws/first", "field-archive"):
            (self.old/folder).mkdir(parents=True)
        painting = dict(objectID="painting", authoredProperties=dict(revision=dict(t="int", v=7), undo=text(STEP), undo2=text(""), redo=text("")),
                        propertyCellBindings=[dict(property="undo", value=text(STEP))])
        room.store(self.old/"zones/Atelier/zone.json", dict(world=dict(objects=[painting, dict(objectID="easel")])))
        room.store(self.old/"homes/House/home.json", dict(world=dict(objects=[])))
        room.store(self.old/"laws/first/law.json", dict(identifier="first"))
        (self.old/"field-archive"/("a"*64)).write_bytes(b"a picture")
        self.before = room.inventory(self.old)

    def refuses(self, upgrade, why):
        with self.assertRaisesRegex(ValueError, why):
            one.renew(self.old, self.new, [upgrade])
        self.assertFalse(self.new.exists())
        self.assertEqual(room.inventory(self.old), self.before)
        self.assertEqual(sorted(p.name for p in self.new.parent.iterdir()), [])

    def test_a_room_is_given_only_what_it_lacks(self):
        self.assertEqual(one.renew(self.old, self.new, [write_law("a")]), ["a"])
        self.assertEqual(room.inventory(self.old), self.before)
        made = room.inventory(self.new)
        self.assertEqual(one.renew(self.new, self.new, [write_law("a")]), [])
        self.assertEqual(room.inventory(self.new), made)
        self.assertEqual([p.name for p in self.new.parent.iterdir()], ["data"])     # nothing to give, so no copy is kept
        self.assertEqual(one.renew(self.new, self.new, [write_law("a"), write_law("b")]), ["b"])
        kept, = self.new.parent.glob("before-upgrade-*")
        self.assertEqual(room.inventory(kept), made)
        record = room.load(self.new/one.RECORD)
        self.assertEqual([(u["name"], u["injected_by"], u["lawsAdded"]) for u in record["upgrades"]], [("a", "a test", 1), ("b", "a test", 1)])
        self.assertEqual((record["came_from"], record["author"]), ("old", one.sw.AUTHOR))

    def test_an_undo_step_is_not_given_up(self):
        def forget(objects):
            objects[0]["authoredProperties"]["undo"] = text("")
        self.refuses(write_law("a", alter(forget)), "Undo and redo steps would be lost in 1 saved places")
        one.renew(self.old, self.new, [write_law("a", alter(forget))], may_forget=True)

    def test_a_step_forgotten_only_where_it_is_bound(self):
        def forget(objects):
            objects[0]["propertyCellBindings"][0]["value"] = text("")
        self.refuses(write_law("a", alter(forget)), "bound/undo")

    def test_a_step_that_leads_nowhere(self):
        def turn(objects):
            objects[0]["authoredProperties"]["undo"] = text("field-z1:" + "b"*64)
        self.refuses(write_law("a", alter(turn)), "kept picture is missing")

    def test_nothing_else_is_lost(self):
        def older(objects):
            objects[0]["authoredProperties"]["revision"]["v"] = 6
        self.refuses(write_law("a", alter(older)), "painting.revision")
        self.refuses(write_law("a", alter(lambda objects: objects.pop())), "easel")
        self.refuses(write_law("a", lambda root: (root/"laws/first/law.json").unlink()), "laws/first")
        self.refuses(write_law("a", lambda root: (root/"field-archive"/("a"*64)).write_bytes(b"another")), "field-archive")

    def test_an_upgrade_that_does_not_take(self):
        self.refuses(one.Upgrade("a", "a test", lambda root: False, lambda root: None), "does not have it")

    def test_each_older_launcher_still_opens_its_own_room(self):
        repo, tools = self.top/"repo with spaces", self.top/"tools"
        repo.mkdir(), tools.mkdir()
        real = REPO/one.OLDER if (REPO/one.OLDER).is_dir() else None
        if real:
            shutil.copytree(real, repo/one.OLDER)
        for file in REPO.glob("Run Garden Room*.command"):
            (repo/file.name).write_text(file.read_text())
            (repo/file.name).chmod(0o755)
        (tools/"python3").write_text('#!/bin/sh\necho "$PWD :: $*"\n')
        (tools/"python3").chmod(0o755)
        says = lambda file: subprocess.run([str(file)], cwd="/", env=dict(os.environ, PATH=f"{tools}:{os.environ['PATH']}"), stdin=subprocess.DEVNULL,
                                           capture_output=True, text=True, check=True).stdout.splitlines()[-1]
        first = "Run Garden Room.command"
        said = {f.name: says(f) for f in repo.glob("*.command")}
        if real:
            self.assertEqual(len(list(real.glob("*.command"))), 28)
            self.assertEqual(list(said), [first])
            self.assertEqual(said[first], f"{repo} :: -B scripts/garden_one_room.py")
            for f in (repo/one.OLDER).glob("*.command"):
                self.assertTrue(says(f).startswith(f"{repo} :: "), f.name)
            self.assertEqual(says(repo/one.OLDER/"Run Garden Room Reflow.command"),
                             f"{repo} :: -B scripts/garden_radiance.py --palette --palette-layout scripts/garden_live_layout.json")
            return
        moved = one.route(repo)
        self.assertEqual(len(moved), len(said))
        for name, was in said.items():
            self.assertEqual(says(repo/one.OLDER/("Run Garden Room First.command" if name == first else name)), was)
        self.assertEqual(says(repo/first), f"{repo} :: -B scripts/garden_one_room.py")
        self.assertEqual([f.name for f in repo.glob("*.command")], [first])


if __name__ == "__main__":
    unittest.main()
